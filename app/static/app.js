const $=id=>document.getElementById(id);
const HEADERS=["TARGET SCHEMA","TARGET TABLE","TARGET COLUMN","SOURCE SCHEMA","SOURCE TABLE","SOURCE COLUMN","TRANSFORMATION RULE","JOIN CONDITION"];
let last=null,revision=0;
const durationFormat=new Intl.NumberFormat("tr-TR",{minimumFractionDigits:3,maximumFractionDigits:3});
const seconds=ms=>durationFormat.format(Math.max(0,Number(ms)||0)/1000)+" sn";
const stageNames={"SQL analyzer":"SQL Analyzer","Mapping agent":"Mapping Agent","Review agent":"Review Agent","Validate mapping agent":"Mapping doğrulama","Validate review agent":"Review doğrulama","LLM agents":"LLM Agent’ları","Output validation":"Çıktı kontrolü","Excel export":"Excel oluşturma"};
const stageStatus={"ok":"Tamamlandı","error":"Hata","skipped (offline)":"Çalıştırılmadı","review required":"İnceleme gerekli"};
function invalidate(){revision++;last=null;$("results").hidden=true;$("download").disabled=true;$("trace").replaceChildren()}
for(const id of ["sql","target"])$(id).addEventListener("input",invalidate);
$("method").addEventListener("change",invalidate);
async function sample(){try{const response=await fetch("/api/sample");if(!response.ok)throw new Error();const r=await response.json();invalidate();$("sql").value=r.sql;$("target").value=r.target;$("error").textContent="";}catch(e){$("error").textContent="Örnek yüklenemedi."}}
$("sample").onclick=sample;
$("file").onchange=async()=>{let f=$("file").files[0];if(f){if(f.size>100000){$("error").textContent="SQL dosyası çok büyük.";return}try{invalidate();$("sql").value=await f.text();$("error").textContent=""}catch(e){$("error").textContent="SQL dosyası okunamadı."}}};
$("mode").onchange=()=>{invalidate();$("consentline").hidden=$("mode").value!=="ai"};
fetch("/api/config").then(r=>r.json()).then(c=>{$("config").textContent=c.ai_available?"AI Agent yapılandırıldı":"Offline mod · API anahtarı yok"; if(!c.ai_available)$("mode").options[1].disabled=true;else{$("mode").value="ai";$("consentline").hidden=false}}).catch(()=>{$("config").textContent="Bağlantı hatası"});
function render(r){
 last=r;$("results").hidden=false;$("download").disabled=false;
 $("resultdesc").textContent=r.target+" · "+(r.llm_used?"AI agent + doğrulama":"Offline SQL analyzer — LLM çalıştırılmadı");
 $("columns").textContent=r.rows.length;$("tables").textContent=new Set(r.facts.flatMap(f=>f.sources.map(s=>s[0]+"."+s[1]))).size;
 $("warnings-count").textContent=r.warnings.length;$("elapsed").textContent=seconds(r.elapsed_ms);
 $("head").replaceChildren();let tr=document.createElement("tr");for(const h of HEADERS){let th=document.createElement("th");th.textContent=h;tr.append(th)}$("head").append(tr);
 $("body").replaceChildren();for(const row of r.rows){let tr=document.createElement("tr");for(const h of HEADERS){let td=document.createElement("td");td.textContent=row[h];tr.append(td)}$("body").append(tr)}
 $("tablewrap").scrollLeft=0;$("tablewrap").scrollTop=0;
 $("warnings").replaceChildren();if(r.warnings.length){let n=document.createElement("div");n.className="notice";n.textContent=r.warnings.join("\n");$("warnings").append(n)}
 $("agreement").textContent=r.agreement?"Parser uyumu: mapping %"+r.agreement.before.agreement+" → review %"+r.agreement.after_review.agreement+" → doğrulama %"+r.agreement.final.agreement:"";
 $("trace").replaceChildren();for(const t of r.trace){let a=document.createElement("div");a.className="trace-row";let b=document.createElement("span");b.textContent=(stageNames[t.stage]||t.stage)+" · "+(stageStatus[t.status]||t.status);let c=document.createElement("strong");c.textContent=t.status==="skipped (offline)"?"—":seconds(t.ms);a.append(b,c);$("trace").append(a)}
 $("results").scrollIntoView({behavior:"smooth",block:"start"});
}
$("generate").onclick=async()=>{invalidate();const runRevision=revision;$("error").textContent="";$("generate").disabled=true;$("generate").textContent="Analiz ediliyor…";$("download").disabled=true;try{let resp=await fetch("/api/generate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({sql:$("sql").value,target:$("target").value,method:$("method").value,mode:$("mode").value,consent:$("consent").checked})});let r=await resp.json();if(!resp.ok)throw new Error(r.error||"Analiz gerçekleştirilemedi.");if(runRevision===revision)render(r)}catch(e){if(runRevision===revision)$("error").textContent=e instanceof TypeError?"Uygulama sunucusuna bağlanılamadı. Yeniden deneyin.":e instanceof SyntaxError?"Sunucudan geçerli yanıt alınamadı.":e.message;$("download").disabled=!last;}finally{$("generate").disabled=false;$("generate").textContent="STM Oluştur →"}};
$("download").onclick=()=>{if(!last)return;let raw=atob(last.xlsx);let bytes=Uint8Array.from(raw,c=>c.charCodeAt(0));let url=URL.createObjectURL(new Blob([bytes],{type:"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}));let link=document.createElement("a");link.href=url;link.download=last.target.replace(".","_")+"_STM.xlsx";link.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};
sample();

// Contextual information: hover, keyboard focus, or tap; Escape/outside click dismisses.
let activeHelp=null,helpCloseTimer=null;
function closeHelp(){
 clearTimeout(helpCloseTimer);
 if(!activeHelp)return;
 activeHelp.tooltip.hidden=true;
 activeHelp.button.setAttribute("aria-expanded","false");
 activeHelp=null;
}
function positionHelp(){
 if(!activeHelp)return;
 const {button,tooltip}=activeHelp;
 const rect=button.getBoundingClientRect(),padding=12,gap=8;
 const w=tooltip.offsetWidth,h=tooltip.offsetHeight;
 const process=button.closest(".process");
 const panelLeft=process?.getBoundingClientRect().left;
 const beside=process&&panelLeft>=w+gap+padding;
 const x=beside?panelLeft-w-gap:Math.max(padding,Math.min(rect.left+(rect.width-w)/2,window.innerWidth-w-padding));
 let y=beside?rect.top:rect.bottom+gap;
 if(!beside&&y+h>window.innerHeight-padding&&rect.top-h-gap>=padding)y=rect.top-h-gap;
 y=Math.max(padding,Math.min(y,window.innerHeight-h-padding));
 tooltip.style.left=x+"px";tooltip.style.top=y+"px";
}
function showHelp(button,tooltip){
 clearTimeout(helpCloseTimer);
 if(activeHelp?.button!==button)closeHelp();
 activeHelp={button,tooltip};
 tooltip.hidden=false;
 button.setAttribute("aria-expanded","true");
 positionHelp();
}
function queueHelpClose(){clearTimeout(helpCloseTimer);helpCloseTimer=setTimeout(closeHelp,150);}
for(const button of document.querySelectorAll(".info-button")){
 const tooltip=document.getElementById(button.getAttribute("aria-describedby"));
 button.setAttribute("aria-expanded","false");
 button.addEventListener("pointerenter",e=>{if(e.pointerType!=="touch")showHelp(button,tooltip)});
 button.addEventListener("pointerleave",()=>{if(document.activeElement!==button)queueHelpClose()});
 button.addEventListener("focus",()=>showHelp(button,tooltip));
 button.addEventListener("blur",()=>{if(activeHelp?.button===button)closeHelp()});
 button.addEventListener("click",()=>showHelp(button,tooltip));
 tooltip.addEventListener("pointerenter",()=>clearTimeout(helpCloseTimer));
 tooltip.addEventListener("pointerleave",()=>{if(document.activeElement!==button)queueHelpClose()});
}
document.addEventListener("pointerdown",e=>{if(activeHelp&&!activeHelp.button.contains(e.target)&&!activeHelp.tooltip.contains(e.target))closeHelp()});
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&activeHelp)closeHelp()});
window.addEventListener("resize",positionHelp);
window.addEventListener("scroll",positionHelp,true);
