"""Loopback-only local web application. No SQL execution, storage or telemetry."""
import argparse, json, base64, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .agents import generate, configured, load_env
from .exporter import make_xlsx

ROOT=Path(__file__).resolve().parent.parent
STATIC=ROOT/"app"/"static"
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass # never record SQL or keys
    def send_body(self,status,body,mime):
        self.send_response(status);self.send_header("Content-Type",mime)
        self.send_header("Content-Length",str(len(body)));self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Security-Policy","default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers();self.wfile.write(body)
    def json(self,status,value):
        self.send_body(status,json.dumps(value,ensure_ascii=False).encode(),"application/json; charset=utf-8")
    def do_GET(self):
        if self.path=="/api/config": self.json(200,{"ai_available":configured()});return
        if self.path=="/api/sample":
            self.json(200,{"sql":(ROOT/"app"/"samples"/"example.sql").read_text(encoding="utf-8"),"target":"EDW.CUSTOMER_ACCOUNT_SUMMARY"});return
        names={"/":("index.html","text/html"),"/style.css":("style.css","text/css"),"/app.js":("app.js","text/javascript")}
        if self.path in names:
            fn,mime=names[self.path];self.send_body(200,(STATIC/fn).read_bytes(),mime+"; charset=utf-8")
        else: self.json(404,{"error":"Adres bulunamadı."})
    def do_POST(self):
        if self.path!="/api/generate":self.json(404,{"error":"Adres bulunamadı."});return
        # Reject non-JSON and cross-site browser requests; server is loopback-only.
        if not self.headers.get("Content-Type","").startswith("application/json") or self.headers.get("Sec-Fetch-Site","")=="cross-site":
            self.json(403,{"error":"Yalnızca bu uygulamadan gelen JSON isteklerine izin verilir."});return
        try:
            started=time.perf_counter()
            try:length=int(self.headers.get("Content-Length","0"))
            except ValueError:raise ValueError("İstek boyutu geçersiz.") from None
            if not 0<length<=150000:raise ValueError("İstek boyutu geçersiz.")
            p=json.loads(self.rfile.read(length))
            r=generate(p["sql"],p["target"],p.get("method","NOT SPECIFIED"),p.get("mode","offline"),p.get("consent") is True)
            export_started=time.perf_counter()
            r["xlsx"]=base64.b64encode(make_xlsx(r)).decode()
            r["trace"].append({"stage":"Excel export","status":"ok","ms":round((time.perf_counter()-export_started)*1000)})
            r["elapsed_ms"]=round((time.perf_counter()-started)*1000)
            # Only required results and trace; no credentials or prompts.
            self.json(200,r)
        except json.JSONDecodeError:self.json(400,{"error":"İstek JSON biçiminde okunamadı."})
        except ValueError as e:self.json(400,{"error":str(e)})
        except (KeyError,TypeError,AttributeError):self.json(400,{"error":"SQL, hedef tablo veya yükleme bilgisi eksik ya da geçersiz."})
        except RuntimeError as e:self.json(502,{"error":str(e)})
        except Exception:self.json(500,{"error":"Beklenmeyen analiz hatası. SQL sorgusunu ve hedef bilgilerini kontrol edip yeniden deneyin."})

def main():
    load_env()
    parser=argparse.ArgumentParser();parser.add_argument("--port",type=int,default=8765);a=parser.parse_args()
    print(f"SQL2STM  |  http://127.0.0.1:{a.port}",flush=True)
    print("AI Agent yapılandırıldı." if configured() else "Offline analiz hazır. AI agent’ları için .env dosyasını yapılandırın.",flush=True)
    try:ThreadingHTTPServer(("127.0.0.1",a.port),Handler).serve_forever()
    except KeyboardInterrupt:pass

if __name__=="__main__": main()
