import unittest
from io import BytesIO
from pathlib import Path
from openpyxl import load_workbook
from app.agents import generate,check_candidate,llm_call
from unittest.mock import patch
from urllib.error import HTTPError
import os
from app.exporter import make_xlsx
from app.analyzer import HEADERS
from evaluation.run import evaluate

class TestMapGen(unittest.TestCase):
    def test_customer(self):
        r=evaluate("customer","offline")
        self.assertTrue(r["format_ok"]);self.assertEqual(r["failures"],[])
    def test_fact(self):
        r=evaluate("fact","offline")
        self.assertTrue(r["format_ok"]);self.assertEqual(r["failures"],[])
    def test_combined_ui_sample(self):
        sql=(Path(__file__).resolve().parents[1]/"app"/"samples"/"example.sql").read_text(encoding="utf-8")
        r=generate(sql,"EDW.CUSTOMER_ACCOUNT_SUMMARY","MERGE")
        rows={row["TARGET COLUMN"]:row for row in r["rows"]}
        self.assertEqual(len(rows),19)
        self.assertEqual(len({(s[0],s[1]) for f in r["facts"] for s in f["sources"]}),5)
        self.assertEqual(r["warnings"],[])
        self.assertEqual(rows["TOTAL_BALANCE"]["SOURCE TABLE"],"ACCOUNT")
        self.assertIn("SUM(NVL(A.BALANCE_LOCAL_CCY, 0))",rows["TOTAL_BALANCE"]["TRANSFORMATION RULE"])
        self.assertIn("GROUP BY",rows["TOTAL_BALANCE"]["TRANSFORMATION RULE"])
        self.assertIn("HAVING",rows["TOTAL_BALANCE"]["TRANSFORMATION RULE"])
        self.assertIn("COUNT(DISTINCT A.CURRENCY_CODE)",rows["CURRENCY_COUNT"]["TRANSFORMATION RULE"])
        self.assertIn("ODS.BRANCH",rows["REGION_NAME"]["JOIN CONDITION"])
        self.assertIn("ODS.REGION",rows["REGION_NAME"]["JOIN CONDITION"])
        self.assertEqual(rows["EDW_INSERT_DATE"]["SOURCE TABLE"],"-")
        w=load_workbook(BytesIO(make_xlsx(r)))["STM"]
        self.assertEqual(w.max_row,24)
        self.assertEqual(w["B2"].value,"MERGE")
    def test_ambiguous(self):
        r=generate("SELECT ID AS ID FROM ODS.A A JOIN ODS.B B ON A.ID = B.ID","EDW.T")
        self.assertEqual(r["rows"][0]["SOURCE COLUMN"],"UNRESOLVED");self.assertTrue(r["warnings"])
    def test_cte_aggregate(self):
        r=generate("WITH Q AS (SELECT T.CUSTOMER_ID, SUM(T.AMOUNT) AS TOTAL FROM ODS.TXN T GROUP BY T.CUSTOMER_ID) SELECT Q.TOTAL AS TOTAL FROM Q","EDW.T")
        self.assertEqual(r["rows"][0]["SOURCE TABLE"],"TXN");self.assertIn("SUM(T.AMOUNT)",r["rows"][0]["TRANSFORMATION RULE"]);self.assertIn("GROUP BY",r["rows"][0]["TRANSFORMATION RULE"])
    def test_multiple_schema(self):
        r=generate("SELECT A.X + B.Y AS RESULT FROM ODS_A.A A JOIN ODS_B.B B ON A.ID=B.ID","EDW.T")
        self.assertEqual(r["rows"][0]["SOURCE TABLE"],"ODS_A.A; ODS_B.B")
    def test_single_table_unqualified(self):
        r=generate("SELECT ID FROM ODS.T","EDW.T");self.assertEqual(r["rows"][0]["SOURCE COLUMN"],"ID")
    def test_rejections(self):
        for sql in ["SELECT * FROM ODS.T","DELETE FROM ODS.T","SELECT A FROM ODS.T; SELECT B FROM ODS.T","SELECT FROM","SELECT A AS Z, B AS Z FROM ODS.T","SELECT A FROM ODS.T UNION SELECT A FROM ODS.U"]:
            with self.subTest(sql=sql),self.assertRaises(ValueError):generate(sql,"EDW.T")
    def test_no_schema_guess(self):
        r=generate("SELECT T.ID FROM T","EDW.A");self.assertEqual(r["rows"][0]["SOURCE SCHEMA"],"UNSPECIFIED");self.assertTrue(r["warnings"])
    def test_literal_export(self):
        r=generate("SELECT '=1+1' AS TEXT_VALUE FROM DUAL","EDW.T","MERGE")
        w=load_workbook(BytesIO(make_xlsx(r)))["STM"]
        self.assertEqual(w["B2"].value,"MERGE");self.assertEqual(w["G6"].data_type,"s");self.assertEqual(w["G6"].value,"'=1+1'")
    def test_ai_gate_mock(self):
        def fake(system,payload):
            if "proposal" not in payload:
                rows=[dict(x) for x in payload["deterministic_draft"]];rows[0]["SOURCE TABLE"]="INVENTED";return {"rows":rows},{}
            return {"issues":[{"target":"ID","problem":"invented source"}],"rows":payload["proposal"]},{}
        r=generate("SELECT A.ID FROM ODS.A A","EDW.T",mode="ai",consent=True,call=fake)
        self.assertEqual(r["rows"][0]["SOURCE TABLE"],"A");self.assertLess(r["agreement"]["before"]["agreement"],100);self.assertTrue(r["warnings"])
    def test_turkish_diagnostics(self):
        with self.assertRaisesRegex(ValueError,"sözdizimi hatası"):
            generate("SELECT A. FROM ODS.A A","EDW.T")
        with self.assertRaisesRegex(ValueError,"Hedef tablo adı"):
            generate("SELECT A.ID FROM ODS.A A","T")
        r=generate("SELECT ID FROM ODS.A A JOIN ODS.B B ON A.ID=B.ID","EDW.T")
        self.assertIn("belirsiz kolon",r["warnings"][0])
        self.assertIn("İNCELEME GEREKLİ",r["rows"][0]["TRANSFORMATION RULE"])
    def test_turkish_agent_findings(self):
        def fake(system,payload):
            rows=[dict(x) for x in payload["deterministic_draft"]]
            if "proposal" not in payload:
                rows[0]["SOURCE TABLE"]="INVENTED"
                return {"rows":rows},{}
            return {"rows":rows,"issues":[{"target":"ID","field":"SOURCE TABLE","issue_code":"FABRICATED","problem":"Invented source"}]},{}
        r=generate("SELECT A.ID FROM ODS.A A","EDW.T",mode="ai",consent=True,call=fake)
        warnings=" ".join(r["warnings"])
        self.assertIn("SQL kanıtında bulunmayan",warnings)
        self.assertIn("SQL analiz kanıtıyla uyuşmuyor",warnings)
        self.assertNotIn("Invented source",warnings)
        self.assertEqual(r["rows"][0]["SOURCE TABLE"],"A")
        self.assertEqual(r["filters"],[])
    def test_turkish_provider_error(self):
        err=HTTPError("https://example.invalid",503,"Unavailable",{},None)
        with patch.dict(os.environ,{"LLM_MODEL":"synthetic-test","LLM_API_KEY":"dummy-test-only","LLM_BASE_URL":"https://example.invalid/v1"}),patch("app.agents.urlopen",side_effect=err):
            with self.assertRaisesRegex(RuntimeError,"HTTP 503.*geçici olarak kullanılamıyor"):
                llm_call("test",{})
    def test_turkish_stage_error(self):
        def fail(*args):raise RuntimeError("LLM hizmeti geçici olarak kullanılamıyor.")
        with self.assertRaisesRegex(RuntimeError,"Mapping Agent: LLM hizmeti"):
            generate("SELECT A.ID FROM ODS.A A","EDW.T",mode="ai",consent=True,call=fail)
    def test_cloud_consent(self):
        with self.assertRaises(ValueError):generate("SELECT T.ID FROM ODS.T T","EDW.T",mode="ai")
    def test_count_constant(self):
        r=generate("SELECT COUNT(1) AS CNT FROM ODS.T","EDW.T")
        self.assertEqual(r["rows"][0]["SOURCE COLUMN"],"*")
    def test_correlated_exists(self):
        r=generate("SELECT CASE WHEN EXISTS (SELECT 1 FROM ODS.B B WHERE B.ID=A.ID AND B.FLAG=1) THEN 1 ELSE 0 END AS F FROM ODS.A A","EDW.T")
        self.assertIn("B.",r["rows"][0]["SOURCE COLUMN"]);self.assertEqual(r["rows"][0]["JOIN CONDITION"],"-")

if __name__=="__main__":unittest.main()
