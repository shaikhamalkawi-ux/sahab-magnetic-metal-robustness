// Rebuild the single-file Decision Lab 2.3 from frozen 2.2 pages and S54 outputs.
const fs=require('node:fs');
const sources=[
  "docs/index.html",
  "docs/mean-estimator.html",
  "docs/joint-assay.html",
  "docs/prepared-extract.html",
  "docs/target-robustness.html",
  "supplementary/ENV28/browse/S54/reference_outputs/joint/JOINT_CORRELATION.csv",
  "supplementary/ENV28/browse/S54/reference_outputs/sampling/outputs/decision_summary.csv",
  "supplementary/ENV28/browse/S54/reference_outputs/loso/outputs/summary.csv",
  "supplementary/ENV28/browse/S54/reference_outputs/sign/NECESSITY_BOUNDS.csv"
];
function build(src) {
 const base="https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness";
 const paths=["index.html","mean-estimator.html","joint-assay.html","prepared-extract.html","target-robustness.html"];
 function cleanPage(name) {
  let s=src["docs/"+name];
  if(name==="mean-estimator.html"){
   const pairs=[
    ['<html lang="ar" dir="rtl">','<html lang="en" dir="ltr">'],
    ['← ابدأ هنا / Start here','Decision Lab home'],
    ['تخطيط تقدير متوسط التركيز','Estimate a batch mean'],
    ['اختيار العينات ثم حساب المتوسط وخطأ المعاينة — دون معادلات على المستخدم.','Choose the specimens, freeze the sampling plan, and calculate the mean and sampling standard error.'],
    ['ملفات Excel للتنزيل / Download Excel files','Download Excel examples and templates'],
    ['قائمة التدريب — 48 عينة / Training roster — 48 specimens','Training roster — 48 specimens'],
    ['قالب فارغ / Blank roster template','Blank roster template'],
    ['نتائج التدريب — 24 تحليلًا / Training lab results — 24 assays','Training lab results — 24 assays'],
    ['خطة التدريب المثبتة (JSON) / Saved training plan (JSON)','Saved training plan (JSON)'],
    ['1. جهّز الدفعة قبل التحليل','1. Prepare the batch before assays'],
    ['الافتراضي عينة عشوائية بسيطة. استخدم الطبقات فقط إذا اخترت مساعدًا متاحًا لكل الدفعة ومبررًا مسبقًا، دون الاطلاع على كيمياء الدفعة. سقف التباين لا يضمن انخفاض الخطأ الفعلي أو صلاحية القياس. لا تستخدم هذه الأداة لتقرير السلامة أو لاستبدال تحاليل ملزمة.','Simple random sampling is the default. Use rank strata only with an auxiliary available for the entire batch and justified before chemistry. The variance cap does not guarantee a gain or measurement validity. Do not use this tool for safety clearance or to replace required assays.'],
    ['حمّل المثال التدريبي (48 عينة)','Load training roster (48 specimens)'],
    ['أعد المثال المحفوظ بنتيجة ثابتة / Replay saved example','Replay saved example'],
    ['شغّل المثال كاملًا بضغطة واحدة','Run complete synthetic example'],
    ['تنزيل نموذج CSV','Download CSV template'],
    ['اسم الدفعة / Batch','Batch name'],['العنصر والمستخلص / Endpoint','Element and extract'],['الوحدة وأساس الكتلة / Unit and basis','Unit and mass basis'],['عدد التحاليل / Assays','Number of assays'],['طريقة الاختيار / Sampling design','Sampling design'],['عينة عشوائية بسيطة (SRS) — الافتراضي','Simple random sampling (SRS) — default'],['طبقتان وفق ترتيب مساعد محدد مسبقًا (Rank strata)','Two predeclared auxiliary-rank strata'],['اسم المساعد / Auxiliary','Auxiliary'],['أقصى زيادة نسبية مسموحة في تباين التصميم (%)','Maximum permitted design-variance increase (%)'],['تبرير اختيار المساعد قبل الكيمياء / Prior justification','Pre-assay justification for the auxiliary'],
    ['5% قيمة توضيحية من البحث، لا معيارًا تنظيميًا. إذا لم تحقق أي طبقتين هذا الحد تعود الخطة إلى SRS.','5% is a research illustration, not a regulatory standard. If no two-stratum design meets this cap, the plan falls back to SRS.'],
    ['قائمة العينات / Roster (CSV أو نسخ عمود/عمودين من Excel)','Specimen roster (upload Excel/CSV or paste cells)'],
    ['أؤكد أن الدفعة والميزانية والهدف مثبتة قبل التحليل وأن جميع المعرفات المختارة ستعاد دون استبدال.','I confirm that the roster, budget and endpoint are fixed before chemistry and that all selected IDs will be returned without substitution.'],
    ['راجع التصميم من جديد / Review the design again.','Review the design again.'],
    ['راجع التصميم','Review design'],['ثبّت الخطة واسحب مرة واحدة','Freeze plan and draw once'],['أدخل البيانات أو اضغط المثال.','Enter data or load an example.'],
    ['2. أرسل قائمة العينات إلى المختبر','2. Send the selected specimen list to the laboratory'],['احفظ الخطة قبل بدء الكيمياء. لا تعِد السحب بناءً على المعرفات أو النتائج.','Save the plan before chemistry. Do not redraw based on IDs or returned values.'],['حفظ الخطة JSON','Save plan (JSON)'],['قائمة المختبر CSV','Laboratory list (CSV)'],
    ['3. بعد التحليل: أدخل النتائج المختارة فقط','3. After chemistry, enter only the selected results'],['أدخل قياسًا كميًا غير سالب لكل معرف مختار. لا تستبدل ND أو القيم المفقودة بصفر. عند عدم اكتمال النتائج يبقى التقرير معلقًا؛ لا تعِد السحب.','Enter one nonnegative quantitative result per selected ID. Do not replace ND or missing values with zero. Incomplete returns leave the report on HOLD; do not redraw.'],
    ['تنزيل نتائج التدريب فقط / Download synthetic training results','Download synthetic training results'],['استيراد ملف نتائج المختبر / Import returned results (CSV/TSV/XLSX)','Import returned results (CSV/TSV/XLSX)'],['تعبئة نتائج المثال الاصطناعي','Fill synthetic example results'],['احسب التقرير','Calculate report'],['بانتظار الكيمياء / Results not yet verified.','Results not yet verified.'],['بانتظار الكيمياء.','Awaiting chemistry.'],['حفظ التقرير JSON','Save report (JSON)'],['حفظ ملخص CSV','Save summary (CSV)'],['طباعة التقرير','Print report'],['فتح خطة محفوظة / Restore','Restore a saved plan'],['ملف JSON من هذه الأداة فقط. يعاد فحص بنية الخطة ولا يعاد السحب. سجل المختبر الأصلي هو المرجع.','Use a JSON file from this tool only. The plan is validated and restored without a new draw. The original laboratory record remains authoritative.'],['بدء دفعة مستقلة','Start a new independent batch'],['ما معنى التقرير؟','How to interpret the report'],
    ['المتوسط يقدّر متوسط الدفعة المحددة. خطأ المعاينة المقدر ناتج عن السحب الاحتمالي فقط؛ لا يشمل خطأ الجهاز أو تحضير العينات. لا ينتج التطبيق فاصل ثقة أو ضمانًا عن دقة التركيز الفردي. وعند استعمال الطبقتين، السقف المحسوب قبل القياس يقيد نسبة تباين التصميم إلى SRS عند الميزانية نفسها، لا يثبت أن التقسيم أفضل فعليًا.','The estimate describes the declared finite batch. Its sampling standard error concerns the probability draw only, not instrument or preparation error. No concentration-level accuracy guarantee or confidence interval is produced. For two strata, the pre-assay ceiling limits the design-variance ratio to SRS at the same budget; it does not establish that stratification improves precision.'],
    [' / استخدم قالبًا بقيم ثابتة أو CSV','; use a literal-value template or CSV'],['رقم مفقود أو غير صالح / Invalid numeric cell','Invalid numeric cell'],['Fixed rank strata / طبقتان ثابتتان','Fixed rank strata'],['Simple random sampling / عشوائي بسيط','Simple random sampling'],['SYNTHETIC / مثال تدريبي','SYNTHETIC'],['DECLARED BATCH / الدفعة المحددة','DECLARED BATCH'],['متوسط الدفعة / Mean','Mean'],['تباين التقدير المقدّر / Variance','Estimated variance'],['خطأ المعاينة المقدر / SE','Sampling SE'],['Imported; review and freeze / تم الاستيراد، راجع التصميم','Imported; review and freeze'],['Imported; calculate report / تم الاستيراد، احسب التقرير','Imported; calculate report']
   ];
   s=s.replace(/<p lang="ar" dir="rtl">[\s\S]*?<\/p>/g,"");
   for(const [a,b] of pairs.sort((a,b)=>b[0].length-a[0].length))s=s.split(a).join(b);
  }else{
   s=s.replace(/<p\b[^>]*>[^<]*[\u0600-\u06ff][^<]*<\/p>/g,"");
   const pairs=[["Start here / ابدأ هنا","Start here"],["Batch label / اسم الدفعة","Batch label"],["Route / نوع القرار","Route"],["Thresholds / العتبات المحددة مسبقًا","Thresholds"],["Specimen roster / قائمة العينات","Specimen roster"]];
   for(const [a,b] of pairs)s=s.split(a).join(b);
   if(name==="index.html")s=s.replace(/<div class="tools">[\s\S]*?<\/div>\s*<section class="card" id="audit">/,"<section class=\"card\" id=\"audit\">");
  }
  // The standalone parent supplies navigation; preserve the calculation controls.
  s=s.replace(/<a\b[^>]*href="(?:index|start|start-en|target-robustness|joint-assay|prepared-extract|mean-estimator)\.html[^"]*"[^>]*>[\s\S]*?<\/a>/g,"");
  s=s.replace(/lang="ar"/g,'lang="en"').replace(/dir="rtl"/g,'dir="ltr"').replace(/direction:rtl/g,'direction:ltr').replace(/text-align:right/g,'text-align:left');
  s=s.replace(/<a\b([^>]*href="https?:\/\/[^"]+"[^>]*)>/g,'<a $1 target="_blank" rel="noopener noreferrer">');
  s=s.replace(/location\.reload\(\)/g,"window.parent.postMessage({kind:'sahab-reset'},'*')");
  const leftover=s.match(/[\u0600-\u06ff]/);
  if(leftover)throw Error(name+" untranslated: "+s.slice(Math.max(0,leftover.index-80),leftover.index+160));
  return s;
 }
 let pages=Object.fromEntries(paths.map(p=>[p,cleanPage(p)]));
 // Reuse the existing strict XLSX parser, broadening its contiguous column limit for
 // the additional tables; original calculation-specific parsers still validate inputs.
 let mean=pages["mean-estimator.html"];
 let start=mean.indexOf("async function xlsxTable("),end=mean.indexOf("async function readInput(",start);
 if(start<0||end<0)throw Error("XLSX parser source not found");
 let reader=mean.slice(start,end)
 .replace("async function xlsxTable(file, mode)","async function readWorkbook(file)")
 .replace("cells.length>2","cells.length>32").replace("Only the expected one or two columns","Use at most 32 contiguous columns")
 .replace("'AB'[k]+(j+1)","columnName(k)+(j+1)")
 .replace("if(k===0||j===0)","if(j===0||['id','metal'].includes(out[0].split(',')[k].toLowerCase()))")
 .replace("if(!v.trim()||/[\\r\\n\\t,]/.test(v))","if(/[\\r\\n\\t,]/.test(v))")
 .replace("parse(text,mode);return text;","return text;");
 if(reader.includes("parse(text,mode)")||reader.includes("'AB'[k]"))throw Error("XLSX parser adaptation incomplete");
 function excelTools(){
  const mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";
  const E=new TextEncoder();
  function xml(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&apos;")}
  function crc(bytes){let c=-1;for(const b of bytes){c^=b;for(let i=0;i<8;i++)c=(c>>>1)^((c&1)?0xedb88320:0)}return (c^-1)>>>0}
  function zip(parts){
   const local=[],central=[];let offset=0,cs=0;
   function header(n){let u=new Uint8Array(n),d=new DataView(u.buffer);return {u,w:(i,v)=>d.setUint16(i,v,true),l:(i,v)=>d.setUint32(i,v,true)}}
   for(const [name,text] of Object.entries(parts)){
    let n=E.encode(name),b=E.encode(text),c=crc(b),h=header(30),t=header(46);
    h.l(0,0x04034b50);h.w(4,20);h.w(12,33);h.l(14,c);h.l(18,b.length);h.l(22,b.length);h.w(26,n.length);
    t.l(0,0x02014b50);t.w(4,20);t.w(6,20);t.w(14,33);t.l(16,c);t.l(20,b.length);t.l(24,b.length);t.w(28,n.length);t.l(42,offset);
    local.push(h.u,n,b);central.push(t.u,n);offset+=30+n.length+b.length;cs+=46+n.length;
   }
   let e=header(22),num=Object.keys(parts).length;e.l(0,0x06054b50);e.w(8,num);e.w(10,num);e.l(12,cs);e.l(16,offset);
   return new Blob([...local,...central,e.u],{type:mime});
  }
  function columnName(k){let s="";for(k++;k;k=Math.floor((k-1)/26))s=String.fromCharCode(65+(k-1)%26)+s;return s}
  function makeWorkbook(csv){
   let rows=csv.trim().split(/\r?\n/).map(l=>l.split(","));
   if(!rows.length||rows[0].length>32||rows.length>501||rows.some(r=>r.length!==rows[0].length))throw Error("Use 1–500 rows with consistent columns.");
   let cols=rows[0];
   let cells=rows.map((r,i)=>`<row r="${i+1}">`+r.map((v,j)=>{
    let addr=columnName(j)+(i+1), isNum=i>0&&!/^(id|metal)$/i.test(cols[j])&&v.trim()!==""&&/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i.test(v)&&Number.isFinite(Number(v));
    return isNum?`<c r="${addr}"><v>${xml(v)}</v></c>`:`<c r="${addr}" t="inlineStr"><is><t xml:space="preserve">${xml(v)}</t></is></c>`;
   }).join("")+"</row>").join("");
   const ns="http://schemas.openxmlformats.org/spreadsheetml/2006/main",rel="http://schemas.openxmlformats.org/officeDocument/2006/relationships",pkg="http://schemas.openxmlformats.org/package/2006/relationships";
   return zip({
    "[Content_Types].xml":`<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>`,
    "_rels/.rels":`<Relationships xmlns="${pkg}"><Relationship Id="rId1" Type="${rel}/officeDocument" Target="xl/workbook.xml"/></Relationships>`,
    "xl/workbook.xml":`<workbook xmlns="${ns}" xmlns:r="${rel}"><sheets><sheet name="Input" sheetId="1" r:id="rId1"/></sheets></workbook>`,
    "xl/_rels/workbook.xml.rels":`<Relationships xmlns="${pkg}"><Relationship Id="rId1" Type="${rel}/worksheet" Target="worksheets/sheet1.xml"/></Relationships>`,
    "xl/worksheets/sheet1.xml":`<worksheet xmlns="${ns}"><cols>${cols.map((_,i)=>`<col min="${i+1}" max="${i+1}" width="19" customWidth="1"/>`).join("")}</cols><sheetData>${cells}</sheetData></worksheet>`
   });
  }
  function download(name,blob){let url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1500)}
  // __READER__
  function attach(id,example,options={}){
   let field=document.getElementById(id);if(!field)return;
   let group=document.createElement("div");group.className="excel-actions";group.style.cssText="display:flex;align-items:center;flex-wrap:wrap;gap:6px;margin:8px 0";
   let msg=document.createElement("small");msg.setAttribute("role","status");msg.style.display="block";
   function button(label,action){let b=document.createElement("button");b.type="button";b.className="secondary";b.textContent=label;b.addEventListener("click",()=>{try{action();msg.textContent=""}catch(e){msg.textContent=e.message}});group.append(b);return b}
   if(example){button("Download Excel example",()=>download("Sahab_"+id+"_SYNTHETIC.xlsx",makeWorkbook(example)));button("Blank Excel template",()=>download("Sahab_"+id+"_blank.xlsx",makeWorkbook(example.split(/\r?\n/)[0])))}
   button("Download current table (.xlsx)",()=>{if(!field.value.trim())throw Error("Enter data or load an example first.");download("Sahab_"+id+"_current.xlsx",makeWorkbook(field.value))});
   if(options.import!==false){
    const file=document.createElement("input");file.type="file";file.accept=".xlsx";file.hidden=true;file.setAttribute("aria-label","Import Excel for "+id);
    let b=button("Import Excel",()=>{if(field.disabled)throw Error("The plan is frozen.");file.click()});
    let token=0;
    file.onchange=async()=>{const f=file.files[0],t=++token;if(!f)return;
     try{if(field.disabled)throw Error("The plan is frozen.");const content=await readWorkbook(f);if(t!==token||field.disabled)return;field.value=content;field.dispatchEvent(new Event("input",{bubbles:true}));msg.textContent="Imported. Review the table before calculating."}
     catch(e){if(t===token&&!field.disabled){field.value="";field.dispatchEvent(new Event("input",{bubbles:true}));msg.textContent="HOLD — "+e.message}}
     finally{if(t===token)file.value=""}
    };
    group.append(file);
   }
   field.after(group,msg);
  }
  return {attach,makeWorkbook,download,readWorkbook};
 }
 let helper=excelTools.toString().replace("// __READER__",reader);
 function insert(s,code){return s.replace("</body>",'<script>'+code+'</script></body>')}
 // Existing xlsx importer/embedded training downloads remain untouched in mean planner.
 // Add an export of the actual selected-ID result template.
 pages["mean-estimator.html"]=insert(mean,`(()=>{const E=(${helper})();E.attach('chem',null,{import:false});})()`);
 pages["target-robustness.html"]=insert(pages["target-robustness.html"],`(()=>{const E=(${helper})();E.attach('data',SYNTH);document.getElementById('syntheticExample').click();})()`);
 pages["joint-assay.html"]=insert(pages["joint-assay.html"],`(()=>{const E=(${helper})();const th='metal,water_threshold,acid_threshold,sum_threshold\\nMn,0.12,0.20,0.33\\nCu,0.12,0.20,0.33\\nNi,0.12,0.20,0.33\\nZn,0.12,0.20,0.33';const roster='id,magnetic\\n'+Array.from({length:48},(_,i)=>'DEMO'+String(i+1).padStart(2,'0')+','+(2.5-i*.025).toFixed(3)).join('\\n');E.attach('thresholds',th);E.attach('roster',roster);E.attach('refs','metal,center,scale\\nMn,0.11,0.04\\nCu,0.11,0.04\\nNi,0.11,0.04\\nZn,0.11,0.04');E.attach('assays',null);})()`);
 pages["prepared-extract.html"]=insert(pages["prepared-extract.html"],`(()=>{const E=(${helper})();E.attach('frame',demoRows);E.attach('results',null);})()`);
 const tableKeys={
  joint:"supplementary/ENV28/browse/S54/reference_outputs/joint/JOINT_CORRELATION.csv",
  sampling:"supplementary/ENV28/browse/S54/reference_outputs/sampling/outputs/decision_summary.csv",
  loso:"supplementary/ENV28/browse/S54/reference_outputs/loso/outputs/summary.csv",
  necessity:"supplementary/ENV28/browse/S54/reference_outputs/sign/NECESSITY_BOUNDS.csv"
 };
 function reducedCSV(text,cols){
  const rows=text.trim().split(/\r?\n/).map(x=>x.split(",")),h=rows.shift(),ids=cols.map(c=>h.indexOf(c));
  if(ids.some(x=>x<0)||rows.some(x=>x.length!==h.length))throw Error("Unexpected archived CSV layout");
  return rows.map(r=>Object.fromEntries(cols.map((c,i)=>[c,r[ids[i]]])));
 }
 const data={
  joint:reducedCSV(src[tableKeys.joint],["frame","case","K","alpha","target","lower","upper","status"]),
  sampling:reducedCSV(src[tableKeys.sampling],["frame","reverse_ties","K","alpha","objective","best","h","a","lower_float","upper_float","exact_minimax"]),
  loso:reducedCSV(src[tableKeys.loso],["frame","reverse","K","alpha","rule","sites","magnetic","certified","witnessed_loss","unresolved","srs","nominal_mean_gain_pct","certified_mean_gain_pct","worst_site_guaranteed_gain_pct"]),
  necessity:reducedCSV(src[tableKeys.necessity],["frame","case","metal","support_multiplier","nominal_sign","necessity_lower","necessity_upper","quadratic_membership_N_lower","quadratic_membership_N_upper"])
 };
 const css=`:root{color-scheme:light;--ink:#17333b;--muted:#526970;--line:#cfdbdc;--bg:#f4f7f7;--accent:#14686d}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,sans-serif}main{max-width:1120px;margin:auto;padding:22px}header{background:#103f46;color:white;padding:26px;border-radius:16px}h1{font-size:clamp(26px,4.2vw,42px);line-height:1.12;margin:7px 0}h2{font-size:23px;line-height:1.25;margin:0 0 12px}h3{font-size:17px;margin:0 0 7px}p{margin:8px 0 14px}.small,small{font-size:13px;color:var(--muted)}header small{color:#cce8e7}a{color:var(--accent)}header a{color:#e0f5f3}button,.btn{font:inherit;font-weight:650;background:var(--accent);color:white;border:1px solid var(--accent);border-radius:8px;padding:10px 14px;cursor:pointer;text-decoration:none;display:inline-block}button.secondary{background:#fff;color:var(--accent)}button[aria-pressed=true]{background:#103f46;color:white}button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #ecb95c;outline-offset:3px}.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.card,section{background:white;border:1px solid var(--line);border-radius:13px;padding:20px;margin:14px 0}.tile{border:1px solid var(--line);border-radius:10px;padding:16px;display:flex;flex-direction:column;align-items:flex-start}.tile p{flex:1}.step{text-transform:uppercase;letter-spacing:.09em;font-weight:750;font-size:12px;color:var(--accent)}nav{margin:15px 0;display:flex;gap:6px;flex-wrap:wrap}nav button{font-size:14px;padding:8px 10px}label{display:block;font-size:14px;font-weight:650}input,select,textarea{display:block;width:100%;min-width:0;font:inherit;padding:9px;border:1px solid #9db5b7;border-radius:7px;margin:4px 0 10px;background:white;color:var(--ink)}textarea{min-height:90px;font-family:monospace}.fieldgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 14px}.out{padding:14px;border:1px solid var(--line);background:#edf4f4;border-radius:8px;white-space:pre-wrap;overflow-wrap:anywhere;min-height:46px}iframe{width:100%;height:1000px;border:1px solid var(--line);border-radius:12px;background:white;display:block}[hidden]{display:none!important}.tablewrap{overflow:auto}table{border-collapse:collapse;width:100%;font-size:14px}td,th{text-align:left;border-bottom:1px solid var(--line);padding:8px;vertical-align:top}th{color:#425e65}details{margin-top:12px}summary{cursor:pointer;font-weight:650}.notice{border-left:3px solid #b38344;padding:10px 12px;background:#fff9ee;font-size:14px}.range{height:12px;background:#e5eaea;border-radius:10px;position:relative;margin:16px 5px 4px}.range i{position:absolute;height:12px;background:#147c80;border-radius:10px}.range:before{content:'';position:absolute;left:50%;top:-5px;height:22px;width:2px;background:#39545c}.range-label{display:flex;justify-content:space-between;font-size:12px}.metric{font-size:26px;font-weight:700}.muted{color:var(--muted)}footer{padding:12px 0 30px;font-size:13px;color:var(--muted)}@media(max-width:760px){main{padding:12px}.grid{grid-template-columns:1fr}.fieldgrid{grid-template-columns:1fr 1fr}header,section{padding:15px}}@media(max-width:410px){.fieldgrid{grid-template-columns:1fr}button,.btn{font-size:14px}}`;
 const cardData=[
  ["mean","Estimate a batch mean","Select a probability sample. Download the specimen roster, freeze a plan, and import returned chemistry."],
  ["audit","Bound unassayed positives","Enter a fixed random-audit count and obtain a finite-frame upper count."],
  ["joint","Plan a multi-metal assay","Freeze one specimen list and preserve the random remainder audit."],
  ["extract","Plan prepared-extract readings","Use supported prior intervals and a fixed ANY-threshold decision."],
  ["target","Analyze magnetic association","Explore signed target-family correlation before and after iron adjustment."],
  ["safeguards","Check mathematical safeguards","Calculate the sharp variance-loss ceiling and paired first-hit reading bounds."],
  ["evidence","Explore fuzzy–robust evidence","Change the uncertainty cut and inspect the archived exact S54 scenarios and held-site results."]
 ];
 const tabs=cardData.map(([id,title])=>`<button type="button" class="secondary" data-view="${id}" aria-pressed="false">${title}</button>`).join("");
 const cards=cardData.map(([id,title,desc])=>`<article class="tile"><div class="step">${id==="evidence"||id==="safeguards"?"ENV28-aligned":"Laboratory decision"}</div><h3>${title}</h3><p>${desc}</p><button type="button" data-view="${id}">Open tool</button></article>`).join("");
 const jescape=x=>JSON.stringify(x).replace(/</g,"\\u003c").replace(/[\u2028\u2029]/g,c=>"\\u"+c.charCodeAt(0).toString(16));
 const html=`<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Sahab Decision Lab 2.3 | Research companion</title><style>${css}</style></head>
<body><main>
<header><small>SAHAB RESEARCH COMPANION · DECISION LAB 2.3 · ENV28</small><h1>Soil-metal assay decision lab</h1><p>Choose a laboratory decision, try an example, then import your own data. All calculations and file processing run in your browser. No installation, account or network connection is required.</p><div class="row"><button id="home" class="secondary">Start here</button><button id="offline" class="secondary">Download standalone HTML</button><a href="${base}/tree/main/supplementary/ENV28" target="_blank" rel="noopener">Research evidence</a></div></header>
<nav aria-label="Choose a tool">${tabs}</nav>
<div id="homeview"><section><div class="step">Getting started</div><h2>What do you need to decide?</h2><p>1. Select a tool. 2. Run a synthetic example or download its Excel template. 3. Enter your own values without changing the headers. 4. Review the output and save the plan or report.</p><div class="notice">Research software only. No environmental clearance, chemical assay replacement, prospective savings or calibrated uncertainty is claimed. Synthetic files are invented for training. Freeze decisions before observing the results.</div><div class="grid" style="margin-top:16px">${cards}</div></section>
<section><h2>Practice files and workflow</h2><p>The batch-mean tool includes a matched 48-specimen Excel roster, 24-result Excel file, blank roster and saved JSON plan. The other input tables have downloadable examples or current-table Excel exports. Excel files must contain one visible sheet with literal values and a header row; preserve text identifiers and General numeric cells. For a real batch, export the selected-ID template after freezing the plan, fill it in Excel, then import it without redrawing.</p><button type="button" data-view="mean">Open Excel practice files</button></section>
<section><h2>Latest scientific evidence</h2><div class="grid"><article class="tile"><h3>Correlation enclosure</h3><div class="metric">−0.132 to 0.142</div><p>Conditional Sahab non-Fe outer range, not a confidence interval or exact extrema.</p></article><article class="tile"><h3>Sampling loss ceiling</h3><div class="metric">47/46</div><p>Sharp pre-assay variance-ratio cap for the declared 24-of-48 two-stratum design.</p></article><article class="tile"><h3>Reading order</h3><div class="metric">114–115 vs 128</div><p>Retrospective elemental determinations after extracts were prepared; no demonstrated financial savings.</p></article></div><p>The 219-record Whidbey analysis has a conditional pooled benefit but no certified gain under the primary seven-site held-out robust rule. Use the evidence explorer to inspect the exact archived scenario rows.</p><a href="${base}/blob/main/supplementary/ENV28/CONTRIBUTIONS.md" target="_blank" rel="noopener">All 13 contribution families and reproducibility routes</a></section></div>
<div id="legacy" hidden aria-label="Calculation workspace"></div>
<div id="safeguards" hidden>
<section><h2>1. Pre-assay variance-loss ceiling</h2><p>For a fixed two-stratum probability design with complete return, compare its maximum design variance to SRS at the same budget. Enter integer stratum sizes and draws; no chemistry is required.</p>
<div class="fieldgrid"><label>Stratum 1 size<input id="n1" type="number" min="2" max="1000000" value="24"></label><label>Stratum 2 size<input id="n2" type="number" min="2" max="1000000" value="24"></label><label>Stratum 1 draws<input id="b1" type="number" min="2" value="12"></label><label>Stratum 2 draws<input id="b2" type="number" min="2" value="12"></label><label>Maximum allowed relative loss (%)<input id="limit" type="number" min="0" max="100" step="0.01" value="5"></label></div>
<div class="row"><button id="capRun">Calculate exact geometry cap</button><button id="capDemo" class="secondary">Load 24-of-48 example</button><button id="capExcel" class="secondary">Download Excel example</button><button id="capBlank" class="secondary">Blank Excel template</button><label>Import Excel<input id="capFile" type="file" accept=".xlsx"></label></div><div class="out" id="capOut" role="status"></div><p class="small">Result 2. A ceiling limits possible relative loss, not assured improvement. Census has zero sampling variance; the ratio is undefined. The attaining witness may be nonbinary. Use the mean planner to freeze and draw an actual list.</p></section>
<section><h2>2. Sharp first-hit reading-position bounds</h2><p>Compare two fixed orders of the same chemical elements, with equal reading costs. Stop at the first threshold-crossing element, or complete the panel if none crosses. Enter each order as a comma-separated list.</p><div class="fieldgrid"><label>Reference order<input id="order0" value="Cu,Mn,Ni,Zn"></label><label>Alternative order<input id="order1" value="Zn,Cu,Ni,Mn"></label><label>Observed crossing elements (optional)<input id="cross" placeholder="e.g. Zn"></label></div><div class="row"><button id="orderRun">Calculate sharp bounds</button><button id="orderDemo" class="secondary">Load example</button><button id="orderExcel" class="secondary">Download Excel example</button><button id="orderBlank" class="secondary">Blank Excel template</button><label>Import Excel<input id="orderFile" type="file" accept=".xlsx"></label></div><div class="out" id="orderOut" role="status"></div><p class="small">Result 3. Positive differences favor the alternative. Both endpoints are attainable if every unresolved element can independently cross its threshold. Coupled or bounded increments, adaptive orders and unequal costs may change attainability. This is not a full concentration report.</p></section>
<section><h2>3. Conditional correlation enclosure</h2><p>Result 1 uses common separation and signed witness inequalities. Try an exact integer-residual witness illustration at fixed Fe. Enter already centered residual vectors; this calculator checks the supplied common separator and bounds the correlations of every nonnegative mixture. It is not the full historical Fe-box replay.</p><label>Residual table (integer components; columns u,h,b1,b2,...)</label><textarea id="witnessData" rows="6">u,h,b1,b2
1,0,1,-2
-1,0,-1,2
0,1,10,10
0,-1,-10,-10</textarea><div class="row"><button id="witnessRun">Verify witness and calculate enclosure</button><button id="witnessDemo" class="secondary">Load synthetic example</button><button id="witnessExcel" class="secondary">Download Excel example</button><button id="witnessBlank" class="secondary">Blank Excel template</button><label>Import Excel<input id="witnessFile" type="file" accept=".xlsx"></label></div><div id="witnessOut" class="out" role="status"></div><p class="small">This illustration requires zero-sum residual columns and a strictly positive separator projection for every target. The Fe residualization and admissibility of any input table must be justified separately. Bounds use exact integer comparisons on a 0.001 grid; they are outward enclosures, not attained extrema. The restricted historical matrix is not included. For original Fe-adjusted point-table ranges and public S54 evidence, use the following tools.</p><div class="row"><button data-view="target">Point-table association</button><button data-view="evidence">Fuzzy joint enclosure explorer</button><a href="${base}/blob/main/supplementary/ENV28/mathematics/README.md" target="_blank" rel="noopener">Proofs and verification code</a></div></section>
</div>
<div id="evidence" hidden>
<section><div class="step">Public S54 archived exact calculations</div><h2>Fuzzy–robust scenario explorer</h2><p>Browse the original conditional calculations for Whidbey sediment. Choose the table, then the scenario. This view retrieves archived rows, not a new optimizer or a new-data uncertainty certificate. K scales the reported error fields; the triangular alpha-cut radius is K(1−alpha). Alpha and necessity are not probabilities.</p><label>Evidence table<select id="eTable"><option value="joint">Joint correlation enclosure</option><option value="sampling">Pooled robust sampling bracket</option><option value="loso">Leave-one-site-out transfer</option><option value="necessity">Fuzzy sign necessity bracket</option></select></label><div id="eFilters" class="fieldgrid"></div><div id="eResult" class="out" role="status"></div><div id="eRange" hidden><div class="range"><i id="eBar"></i></div><div class="range-label"><span>−1</span><span>0</span><span>+1</span></div></div><p class="small" id="eMeaning"></p><button id="eDownload" class="secondary">Download selected scenario (.xlsx)</button> <button id="eAll" class="secondary">Download displayed evidence table (.csv)</button></section>
<section><h2>What the published analyses support</h2><div class="tablewrap"><table><thead><tr><th>Contribution</th><th>Conditional finding</th><th>Interpretation</th></tr></thead><tbody><tr><td>Joint correlation</td><td>K=1, alpha=0, Fe-adjusted fuzzy weights: [0.014, 1] (rounded)</td><td>Positive conditional sign. Doubling widths loses this certificate; not observed sign reversal.</td></tr><tr><td>Pooled robust sampling</td><td>Weighted minimax bracket [0.98309, 0.98923]</td><td>At least 1.07% conditional weighted variance advantage; not exact global optimum or mixture variance.</td></tr><tr><td>Held-site transfer</td><td>0/7 certified gains for primary robust learned rule</td><td>Three magnetic selections admit adverse witnesses; no prospective transfer guarantee.</td></tr><tr><td>Arapli</td><td>Coding audit only</td><td>Unresolved physical-unit and chemical-error coding; no chemical-performance admission.</td></tr></tbody></table></div><p>Source: McKenzie et al., PANGAEA <a href="https://doi.org/10.1594/PANGAEA.965545" target="_blank" rel="noopener">10.1594/PANGAEA.965545</a>, CC BY 4.0. <a href="${base}/tree/main/supplementary/ENV28/browse/S54" target="_blank" rel="noopener">Original protocols and replay code</a>. The full exact fractions are in the original archived CSVs.</p></section></div>
<footer>Decision Lab 2.3 · Research companion to ENV28 (author-review manuscript, not submitted). The prior 2.2 calculation engines are retained with English interface text and additional Excel adapters. The new geometry and first-hit checks implement existing results; the S54 explorer uses archived outcomes. No change to manuscript results.</footer>
</main><script id="source-data" type="application/json">${jescape({pages,data})}</script>
<script>
const SOURCE=JSON.parse(document.getElementById('source-data').textContent);
const EXCEL=(${helper})();
const $=id=>document.getElementById(id);
const FRAME_MAP={mean:"mean-estimator.html",audit:"index.html",joint:"joint-assay.html",extract:"prepared-extract.html",target:"target-robustness.html"};
const frames=new Map();
let view="home";
function openView(key){
 if(!["home","safeguards","evidence",...Object.keys(FRAME_MAP)].includes(key))key="home";
 view=key;
 for(const [id,k] of [["homeview","home"],["safeguards","safeguards"],["evidence","evidence"]])$(id).hidden=key!==k;
 $("legacy").hidden=!FRAME_MAP[key];
 document.querySelectorAll("nav [data-view]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.view===key)));
 for(const [k,f] of frames)f.hidden=k!==key;
 if(FRAME_MAP[key]&&!frames.has(key)){
  const f=document.createElement("iframe");f.title="Decision Lab: "+key;f.dataset.tool=key;f.setAttribute("sandbox","allow-scripts allow-same-origin allow-downloads allow-modals allow-popups allow-popups-to-escape-sandbox");
  f.addEventListener("load",()=>{try{if(f._observer)f._observer.disconnect();const m=f.contentDocument.querySelector("main")||f.contentDocument.body;const resize=()=>{if(!f.hidden&&m.offsetHeight>0)f.style.height=Math.max(620,m.offsetHeight+28)+"px"};f._observer=new ResizeObserver(resize);f._observer.observe(m);resize()}catch(e){f.style.height="1000px"}});f.srcdoc=SOURCE.pages[FRAME_MAP[key]];frames.set(key,f);$("legacy").append(f);
 }
}
document.querySelectorAll("[data-view]").forEach(b=>b.addEventListener("click",()=>{openView(b.dataset.view);document.querySelector("nav").scrollIntoView({block:"start"})}));
$("home").onclick=()=>{openView("home");window.scrollTo(0,0)};
window.addEventListener("message",e=>{if(e.data?.kind==="sahab-reset"&&frames.get(view)?.contentWindow===e.source){const f=frames.get(view);f.srcdoc=SOURCE.pages[FRAME_MAP[view]];}});
$("offline").onclick=()=>{const doc=document.documentElement.cloneNode(true);doc.querySelector("#legacy").replaceChildren();doc.querySelector("#legacy").hidden=true;doc.querySelector("#homeview").hidden=false;doc.querySelector("#safeguards").hidden=true;doc.querySelector("#evidence").hidden=true;doc.querySelector("#eFilters").replaceChildren();doc.querySelector("#eResult").textContent="";doc.querySelector("#capOut").textContent="";doc.querySelector("#orderOut").textContent="";doc.querySelector("#witnessOut").textContent="";doc.querySelector("#witnessData").textContent=witnessExample;doc.querySelector("#eRange").hidden=true;doc.querySelector("#eMeaning").textContent="";doc.querySelectorAll("nav [data-view]").forEach(b=>b.setAttribute("aria-pressed","false"));EXCEL.download("Sahab_Decision_Lab_2_3.html",new Blob(["<!doctype html>\\n"+doc.outerHTML],{type:"text/html;charset=utf-8"}))};
function gcd(a,b){while(b){let t=a%b;a=b;b=t}return a<0n?-a:a}
function frac(n,d){let g=gcd(n,d);return [n/g,d/g]}
function int(id){const v=$(id).value;if(!/^\\d+$/.test(v)||Number(v)>1000000||Number(v)<2)throw Error("Enter integers from 2 to 1,000,000.");return BigInt(v)}
function cap(){
 const h=[int("n1"),int("n2")],a=[int("b1"),int("b2")],N=h[0]+h[1],B=a[0]+a[1],raw=$("limit").value;
 if(a.some((b,i)=>b>h[i]))throw Error("Draws cannot exceed stratum sizes.");
 if(!/^\\d+(?:\\.\\d{1,2})?$/.test(raw)||Number(raw)>100)throw Error("Enter a loss cap from 0 to 100%, with at most two decimals.");
 if(B===N)return "Census: zero sampling variance; the relative variance ratio is undefined.";
 const gs=h.map((v,i)=>frac((N-1n)*v*(v-a[i])*B,(v-1n)*N*a[i]*(N-B)));
 const g=gs[0][0]*gs[1][1]>=gs[1][0]*gs[0][1]?gs[0]:gs[1];
 const bp=BigInt(Math.round(Number(raw)*100)),ok=g[0]*10000n<=g[1]*(10000n+bp);
 const ratio=Number(g[0])/Number(g[1]);
 return "Sharp ceiling: "+g[0]+"/"+g[1]+" = "+ratio.toFixed(8)+"\\nMaximum relative loss: "+Math.max(0,100*(ratio-1)).toFixed(4)+"%\\n"+(ok?"Eligible under the declared geometry cap.":"Exceeds the declared cap. Use SRS or review another predeclared geometry.");
}
function runCap(){try{$("capOut").textContent=cap()}catch(e){$("capOut").textContent="HOLD — "+e.message}}
const capExample="N1,N2,b1,b2,loss_pct\\n24,24,12,12,5";
function capDemo(){for(const [id,x] of [["n1",24],["n2",24],["b1",12],["b2",12],["limit",5]])$(id).value=x;runCap()}
$("capRun").onclick=runCap;$("capDemo").onclick=capDemo;
$("capExcel").onclick=()=>EXCEL.download("Sahab_geometry_SYNTHETIC.xlsx",EXCEL.makeWorkbook(capExample));$("capBlank").onclick=()=>EXCEL.download("Sahab_geometry_blank.xlsx",EXCEL.makeWorkbook(capExample.split("\\n")[0]));
$("capFile").onchange=async()=>{try{const f=$("capFile").files[0];if(!f)return;const r=(await EXCEL.readWorkbook(f)).trim().split(/\\r?\\n/);if(r.length!==2||r[0]!==capExample.split("\\n")[0])throw Error("Use the geometry template and exactly one data row.");const cells=r[1].split(",");["n1","n2","b1","b2","limit"].forEach((id,i)=>$(id).value=cells[i]);runCap()}catch(e){$("capOut").textContent="HOLD — "+e.message}finally{$("capFile").value=""}};
function order(){
 const parse=id=>$(id).value.split(",").map(x=>x.trim());
 const a=parse("order0"),b=parse("order1"),J=a.length;
 if(J<1||J>32||a.some(x=>!/^[A-Za-z][A-Za-z0-9_]{0,19}$/.test(x))||new Set(a).size!==J||b.length!==J||new Set(b).size!==J||b.some(x=>!a.includes(x)))throw Error("Use two unique permutations of the same 1–32 element names.");
 const dif=a.map((x,i)=>i-b.indexOf(x)),lo=Math.min(...dif),hi=Math.max(...dif);
 let s="Sharp lower/upper difference: ["+lo+", "+hi+"] readings\\nLower witness: "+a[dif.indexOf(lo)]+"; upper witness: "+a[dif.indexOf(hi)]+"\\n"+(lo===hi?"The two orders are identical.":"Neither order dominates every unrestricted completion.");
 if($("cross").value.trim()){let E=parse("cross");if(new Set(E).size!==E.length||E.some(x=>!a.includes(x)))throw Error("Crossing elements must be unique members of the declared panel.");let x=Math.min(...E.map(x=>a.indexOf(x)+1)),y=Math.min(...E.map(x=>b.indexOf(x)+1));s+="\\nObserved example: reference "+x+", alternative "+y+", difference "+(x-y)+"."}
 return s;
}
function runOrder(){try{$("orderOut").textContent=order()}catch(e){$("orderOut").textContent="HOLD — "+e.message}}
const orderExample="reference,alternative\\nCu,Zn\\nMn,Cu\\nNi,Ni\\nZn,Mn";
$("orderRun").onclick=runOrder;$("orderDemo").onclick=()=>{$("order0").value="Cu,Mn,Ni,Zn";$("order1").value="Zn,Cu,Ni,Mn";$("cross").value="Zn";runOrder()};
$("orderExcel").onclick=()=>EXCEL.download("Sahab_reading_order_SYNTHETIC.xlsx",EXCEL.makeWorkbook(orderExample));$("orderBlank").onclick=()=>EXCEL.download("Sahab_reading_order_blank.xlsx",EXCEL.makeWorkbook(orderExample.split("\\n")[0]));
$("orderFile").onchange=async()=>{try{const f=$("orderFile").files[0];if(!f)return;let r=(await EXCEL.readWorkbook(f)).trim().split(/\\r?\\n/).map(x=>x.split(","));if(r[0].join(",")!=="reference,alternative"||r.length<2)throw Error("Use the reading-order template.");$("order0").value=r.slice(1).map(x=>x[0]).join(",");$("order1").value=r.slice(1).map(x=>x[1]).join(",");$("cross").value="";runOrder()}catch(e){$("orderOut").textContent="HOLD — "+e.message}finally{$("orderFile").value=""}};
for(const id of ["n1","n2","b1","b2","limit"])$(id).oninput=()=>{$("capOut").textContent="Review inputs and calculate again."};for(const id of ["order0","order1","cross"])$(id).oninput=()=>{$("orderOut").textContent="Review inputs and calculate again."};
const witnessExample="u,h,b1,b2\\n1,0,1,-2\\n-1,0,-1,2\\n0,1,10,10\\n0,-1,-10,-10";
function witness(){
 const rows=$("witnessData").value.trim().split(/\\r?\\n/).map(x=>x.split(",").map(v=>v.trim())), names=rows.shift();
 if(!names||names.length<3||names.length>10||names[0]!=="u"||names[1]!=="h"||new Set(names).size!==names.length||names.slice(2).some(x=>!/^b[A-Za-z0-9_]*$/.test(x))||rows.length<2||rows.length>500||rows.some(r=>r.length!==names.length||r.some(v=>!/^[-+]?\\d{1,9}$/.test(v))))throw Error("Use 2–500 complete rows of integer residuals, with u,h and 1–8 distinct b columns.");
 const x=names.map((_,j)=>rows.map(r=>BigInt(r[j]))),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0n),sum=a=>a.reduce((s,v)=>s+v,0n);
 if(x.some(a=>sum(a)!==0n))throw Error("All residual columns must sum to zero.");
 const [u,h,...B]=x,U=dot(u,u),H=dot(h,h);
 if(U===0n||H===0n||B.some(b=>dot(h,b)<=0n))throw Error("HOLD: nonzero residuals and strictly positive common separation are required.");
 function signed(sign){
  const works=k=>B.every(b=>{const p=sign*dot(u,b),q=dot(h,b);return p<=0n||p*p*H*1000000n<=BigInt(k)*BigInt(k)*U*q*q});
  if(!works(1000))return {k:1000,trivial:true};
  let lo=0,hi=1000;while(lo<hi){let m=Math.floor((lo+hi)/2);if(works(m))hi=m;else lo=m+1}
  return {k:lo,trivial:false};
 }
 const neg=signed(-1n),pos=signed(1n);
 return "Exact grid enclosure: ["+(-neg.k/1000).toFixed(3)+", "+(pos.k/1000).toFixed(3)+"]\\nCommon separation: PASS for "+B.length+" target columns.\\n"+(neg.trivial||pos.trivial?"At least one side uses the trivial correlation bound.":"Both signed inequalities verified by exact integer arithmetic.")+"\\nFixed supplied residuals only; no Fe perturbation or empirical source admission.";
}
function runWitness(){try{$("witnessOut").textContent=witness()}catch(e){$("witnessOut").textContent="HOLD — "+e.message}}
$("witnessRun").onclick=runWitness;$("witnessDemo").onclick=()=>{$("witnessData").value=witnessExample;runWitness()};$("witnessData").oninput=()=>{$("witnessOut").textContent="Review inputs and verify again."};
$("witnessExcel").onclick=()=>EXCEL.download("Sahab_witness_SYNTHETIC.xlsx",EXCEL.makeWorkbook(witnessExample));$("witnessBlank").onclick=()=>EXCEL.download("Sahab_witness_blank.xlsx",EXCEL.makeWorkbook(witnessExample.split("\\n")[0]));
$("witnessFile").onchange=async()=>{try{const f=$("witnessFile").files[0];if(!f)return;$("witnessData").value=await EXCEL.readWorkbook(f);runWitness()}catch(e){$("witnessOut").textContent="HOLD — "+e.message}finally{$("witnessFile").value=""}};
const filters={joint:["frame","case","K","alpha","target"],sampling:["frame","reverse_ties","K","alpha","objective"],loso:["frame","reverse","K","alpha","rule"],necessity:["frame","case","metal","support_multiplier"]};
const defaults={joint:{frame:"all219",case:"Fe",K:"1",alpha:"0",target:"fuzzy"},sampling:{frame:"Whidbey219",reverse_ties:"False",K:"1",alpha:"0",objective:"fuzzy"},loso:{frame:"219",reverse:"False",K:"1",alpha:"0",rule:"robust"},necessity:{frame:"all219",case:"Fe",metal:"Cu",support_multiplier:"1"}};
const labels={frame:"Analysis frame",case:"Adjustment case",K:"Support multiplier K",alpha:"Alpha cut",target:"Target family",reverse_ties:"Reverse tied ranks",reverse:"Reverse tied ranks",objective:"Sampling objective",rule:"Transfer rule",metal:"Element",support_multiplier:"Support multiplier K"};
let selected=null;
function number(x,d=6){let n=Number(x);return Number.isFinite(n)?n.toFixed(d):String(x)}
function showEvidence(changed){
 const t=$("eTable").value,rows=SOURCE.data[t],keys=filters[t],prior=changed?Object.fromEntries([...$("eFilters").querySelectorAll("select")].map(x=>[x.dataset.key,x.value])):defaults[t];let candidates=rows;
 $("eFilters").replaceChildren();
 for(const k of keys){
  let choices=[...new Set(candidates.map(r=>r[k]))],v=choices.includes(prior[k])?prior[k]:choices[0];
  let label=document.createElement("label"),sel=document.createElement("select");label.textContent=labels[k]||k;sel.dataset.key=k;sel.id="filter-"+k;
  for(const val of choices){let o=document.createElement("option");o.value=val;o.textContent=val;sel.append(o)}sel.value=v;sel.onchange=()=>showEvidence(true);label.append(sel);$("eFilters").append(label);candidates=candidates.filter(r=>r[k]===v);
 }
 const r=candidates[0];selected=r;$("eRange").hidden=true;
 if(!r){$("eResult").textContent="No archived scenario.";return}
 if(t==="joint"){
  const lo=Number(r.lower),hi=Number(r.upper);
  if(r.lower!==""&&r.upper!==""&&Number.isFinite(lo)&&Number.isFinite(hi)&&lo<=hi&&lo>=-1&&hi<=1){$("eResult").textContent="Outer correlation enclosure: ["+number(lo)+", "+number(hi)+"]\\n"+(lo>0?"Uniform positive sign within the stated box.":hi<0?"Uniform negative sign within the stated box.":"No uniform sign certificate from this enclosure.")+"\\nArchived status: "+r.status;$("eRange").hidden=false;$("eBar").style.left=((lo+1)*50)+"%";$("eBar").style.width=((hi-lo)*50)+"%";}
  else $("eResult").textContent="No admissible numerical enclosure in this archived scenario. Status: "+r.status;
  $("eMeaning").textContent="Outer bound, not an attained range or confidence interval. Fixed recorded susceptibility; hypothetical chemistry and Fe boxes.";
 }else if(t==="sampling"){
  $("eResult").textContent="Minimax bracket: ["+number(r.lower_float)+", "+number(r.upper_float)+"]\\nSelected design: "+r.best+" | first stratum size "+r.h+" | draws "+r.a+"\\nExact optimum certified: "+r.exact_minimax+"\\n"+(Number(r.upper_float)<1?"Conditional weighted gain of at least "+number(100*(1-Number(r.upper_float)),4)+"%.":"No strictly positive gain certificate relative to SRS.");
  $("eMeaning").textContent="Weighted endpoint variance ratios, not a mixture variance. Retrospective design comparison; not a new-batch optimization.";
 }else if(t==="loso"){
  $("eResult").textContent="Sites: "+r.sites+" | Certified gain: "+r.certified+" | Witnessed loss: "+r.witnessed_loss+" | Unresolved: "+r.unresolved+"\\nMagnetic selections: "+r.magnetic+" | SRS: "+r.srs+"\\nMean nominal gain: "+number(r.nominal_mean_gain_pct,3)+"%\\nWorst-site guaranteed gain: "+number(r.worst_site_guaranteed_gain_pct,3)+"%";
  $("eMeaning").textContent="Frozen within-campaign transfer diagnostic, not prospective validation. SRS has exact ratio one.";
 }else{
  $("eResult").textContent="Nominal sign: "+r.nominal_sign+"\\nTriangular necessity bracket: ["+number(r.necessity_lower)+", "+number(r.necessity_upper)+"]\\nQuadratic-membership bracket: ["+number(r.quadratic_membership_N_lower)+", "+number(r.quadratic_membership_N_upper)+"]";
  $("eMeaning").textContent="Necessity belongs to the specified possibility model and is not a probability or calibrated confidence.";
 }
}
$("eTable").onchange=()=>showEvidence(false);
$("eDownload").onclick=()=>{if(selected){let k=Object.keys(selected);EXCEL.download("Sahab_S54_archived_scenario.xlsx",EXCEL.makeWorkbook(k.join(",")+"\\n"+k.map(x=>selected[x]).join(",")))}};
$("eAll").onclick=()=>{let rows=SOURCE.data[$("eTable").value],k=Object.keys(rows[0]);EXCEL.download("Sahab_S54_archived_display.csv",new Blob([k.join(",")+"\\n"+rows.map(r=>k.map(x=>r[x]).join(",")).join("\\n")+"\\n"],{type:"text/csv"}))};
runCap();runOrder();runWitness();showEvidence(false);openView("home");
</script></body></html>`;
 if(/[\u0600-\u06ff]/.test(html))throw Error("Arabic content remains in standalone");
 return html;
}
const src=Object.fromEntries(sources.map(p=>[p,fs.readFileSync(p,'utf8')]));
fs.writeFileSync('docs/decision-lab.html',build(src));
