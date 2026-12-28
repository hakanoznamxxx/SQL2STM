"""Independent expected fixture evaluation, real AI optional; run as python -m evaluation.run."""
import argparse,json,re
from pathlib import Path
from sqlglot import parse_one,exp
from app.agents import generate,load_env
from app.analyzer import HEADERS
from app.exporter import make_xlsx
from io import BytesIO
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parent.parent
FIX=ROOT/"tests"/"fixtures"

def sources(row):
    schema=row["SOURCE SCHEMA"];tables=row["SOURCE TABLE"];cols=row["SOURCE COLUMN"]
    if tables=="-":return set()
    if any(x=="UNRESOLVED" for x in (schema,tables,cols)):return {("UNRESOLVED","UNRESOLVED","UNRESOLVED")}
    names=tables.split("; ")
    if len(names)==1:
        t=names[0].split(".")[-1]
        sc=names[0].rsplit(".",1)[0] if "." in names[0] else schema
        return {(sc,t,c.strip()) for c in cols.split(",") if c.strip()}
    out=set()
    for segment in cols.split(";"):
        prefix,raw=segment.strip().rsplit(".",1)
        sc,t=prefix.rsplit(".",1) if "." in prefix else (schema,prefix)
        out|={(sc,t,c.strip()) for c in raw.split(",") if c.strip()}
    return out

def compact(s):
    return re.sub(r"\s+","",s.upper()).replace("AS","AS") # joins compared to independent expected SQL
def canonical(s):
    try:
        p=parse_one(s,read="oracle")
        for c in p.find_all(exp.Column):c.set("table",None);c.set("db",None)
        return p.sql(dialect="oracle",comments=False)
    except Exception:return None

def customer_rule(actual,expected):
    a=actual.split("\nRANKED_")[0]
    e=expected.split("\nRANKED_")[0].split("\nC = ODS.CUSTOMER")[0]
    if e.startswith("Direct Mapping"):
        equivalent=a.startswith("Direct Mapping")
    else:
        ca,ce=canonical(a),canonical(e)
        equivalent=ca is not None and ca==ce
    if "RANKED_ADDRESS:" in expected:
        equivalent=equivalent and all(k in compact(actual).replace("A.","") for k in
            ["RANKED_ADDRESS:ROW_NUMBER()OVER(PARTITIONBYCUSTOMER_IDORDERBYLAST_UPDATE_DATEDESCNULLSLAST,ADDRESS_IDDESC)ASRN","RANKED_ADDRESS:WHEREACTIVE_FLAG=1"])
    if "RANKED_RISK:" in expected:
        equivalent=equivalent and all(k in compact(actual).replace("R.","") for k in
            ["RANKED_RISK:ROW_NUMBER()OVER(PARTITIONBYCUSTOMER_IDORDERBYASSESSMENT_DATEDESCNULLSLAST,RISK_ASSESSMENT_IDDESC)ASRN","RANKED_RISK:WHEREACTIVE_FLAG=1"])
    return equivalent

def evaluate(name,mode):
    sql=(FIX/f"{name}.sql").read_text()
    expected=json.loads((FIX/f"{name}_gold.json").read_text())
    target="EDW.CUSTOMER" if name=="customer" else "EDW.CUSTOMER_MONTHLY_ACTIVITY"
    r=generate(sql,target,mode=mode,consent=mode=="ai")
    scores={k:0 for k in ("target","source","join","transformation")}
    failures=[]; rows=r["rows"]
    for i,gold in enumerate(expected):
        if i>=len(rows):failures.append({"index":i,"checks":["missing"]});continue
        row=rows[i]
        if name=="customer":
            checks={"target":row["TARGET COLUMN"]==gold["TARGET COLUMN"],
                    "source":sources(row)==sources(gold),
                    "join":compact(row["JOIN CONDITION"])==compact(gold["JOIN CONDITION"]),
                    "transformation":customer_rule(row["TRANSFORMATION RULE"],gold["TRANSFORMATION RULE"])}
        else:
            expected_joins=[]
            if "CUSTOMER" in gold["joins"]: expected_joins.append("JOIN ODS.CUSTOMER C ON T.CUSTOMER_ID = C.CUSTOMER_ID")
            if "EXCHANGE_RATE" in gold["joins"]: expected_joins.append("LEFT JOIN ODS.EXCHANGE_RATE X ON T.CURRENCY_CODE = X.CURRENCY_CODE AND T.TRANSACTION_DATE = X.RATE_DATE")
            checks={"target":row["TARGET COLUMN"]==gold["target"],
                    "source":sources(row)=={tuple(s) for s in gold["sources"]},
                    "join":compact(row["JOIN CONDITION"])==compact("\n".join(expected_joins) or "-"),
                    "transformation":all(compact(k) in compact(row["TRANSFORMATION RULE"]) for k in gold["rules"])}
        for k,v in checks.items():scores[k]+=int(v)
        bad=[k for k,v in checks.items() if not v]
        if bad:failures.append({"target":row["TARGET COLUMN"],"checks":bad})
    workbook=load_workbook(BytesIO(make_xlsx(r)));ws=workbook["STM"]
    format_ok=(list(c.value for c in ws[5])==list(HEADERS) and ws["B1"].value==target and ws["B2"].value=="NOT SPECIFIED" and ws["B3"].value==sql
        and ws.max_row==len(expected)+5 and all(c.data_type!="f" for row in ws for c in row) and len(rows)==len(expected))
    return {"scenario":name,"mode":mode,"llm_used":r["llm_used"],"expected_rows":len(expected),"actual_rows":len(rows),
            "scores":{k:{"correct":v,"total":len(expected),"percent":round(v*100/len(expected),2)} for k,v in scores.items()},
            "format_ok":format_ok,"failures":failures,"trace":r["trace"],"agreement":r["agreement"]}

def main():
    load_env()
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=["offline","ai"],default="offline");p.add_argument("--out",type=Path);a=p.parse_args()
    out={"evaluation_mode":a.mode,"cases":[evaluate(n,a.mode) for n in ("customer","fact")],
         "method":"Target position, physical source sets, exact normalized joins, customer AST + CTE invariants, fact rule checks. Coverage is fixture-specific, not general correctness."}
    data=json.dumps(out,indent=2,ensure_ascii=False);print(data)
    if a.out:a.out.write_text(data+"\n")
    if any(x["failures"] or not x["format_ok"] for x in out["cases"]):raise SystemExit(1)
if __name__=="__main__":main()
