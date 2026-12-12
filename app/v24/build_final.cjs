const fs=require('node:fs');
function buildFinal(old,viewer) {
 const re=/<script id="source-data" type="application\/json">([\s\S]*?)<\/script>/;
 const m=old.match(re);if(!m)throw Error("Existing data missing");const d=JSON.parse(m[1]);
 if(Object.keys(d.pages).length!==5||d.pages["s55.html"])throw Error("Unexpected frozen app");
 d.pages["s55.html"]=viewer;
 let h=old.replace(re,()=>'<script id="source-data" type="application/json">'+JSON.stringify(d).replace(/</g,"\\u003c").replace(/[\u2028\u2029]/g,c=>"\\u"+c.charCodeAt(0).toString(16))+'</script>');
 function replace(a,b){if(!h.includes(a))throw Error("Missing anchor: "+a.slice(0,70));h=h.replace(a,()=>b)}
 replace("Sahab Decision Lab 2.3 | Research companion","Sahab Decision Lab 2.4 | ENV31 final research companion");
 replace("DECISION LAB 2.3 · ENV28","DECISION LAB 2.4 · ENV31");
 replace('https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/tree/main/supplementary/ENV28" target="_blank" rel="noopener">Research evidence','https://github.com/shaikhamalkawi-ux/sahab-magnetic-metal-robustness/blob/main/CURRENT.md" target="_blank" rel="noopener">Research evidence');
 replace('Explore fuzzy–robust evidence</button></nav>','Explore fuzzy–robust evidence</button><button type="button" class="secondary" data-view="s55" aria-pressed="false">Explore S55 coupled certificates</button></nav>');
 replace('data-view="evidence">Open tool</button></article></div></section>','data-view="evidence">Open tool</button></article><article class="tile"><div class="step">ENV31 · S55</div><h3>Explore coupled certificates</h3><p>Compare the original and coupled exact bounds, gain requirements and held-site evidence. Export archived scenarios and a synthetic worked example.</p><button type="button" data-view="s55">Open tool</button></article></div></section>');
 replace('<h2>Latest scientific evidence</h2>','<h2>Latest scientific evidence</h2><p><strong>S55:</strong> on the fixed 109-of-219 retrospective design, the coupled upper ratio is 0.998326 at twice the assumed error-field width, establishing at least 0.1674% weighted variance gain within that model. No held-site benefit, per-metal protection, calibrated errors or prospective validation is established. <button type="button" class="secondary" data-view="s55">Inspect exact bounds</button></p>');
 replace('target:"target-robustness.html"};','target:"target-robustness.html",s55:"s55.html"};');
 const parentAnchor="const $=id=>document.getElementById(id);",parentIndex=h.lastIndexOf(parentAnchor);if(parentIndex<h.match(re).index+h.match(re)[0].length)throw Error("Parent anchor missing");h=h.slice(0,parentIndex)+parentAnchor+"\nwindow.sahabS55Workbook=(csv,name)=>{if(![\"S55_archived_scenario.xlsx\",\"S55_synthetic_example.xlsx\"].includes(name))throw Error(\"Unsupported export\");EXCEL.download(name,EXCEL.makeWorkbook(csv))};"+h.slice(parentIndex+parentAnchor.length);
 replace('Sahab_Decision_Lab_2_3.html','Sahab_Decision_Lab_2_4_FINAL.html');
 replace('No change to manuscript results.</footer>','No change to manuscript results. Decision Lab 2.4 adds the archived S55 explorer (531 objective records, 708 endpoint records) and Excel exports. This is a frozen evidence viewer, not a new-data optimizer. ENV31 is the final scientific author-review manuscript; not submitted.</footer>');
 if(/[\u0600-\u06ff]/.test(h))throw Error("Non-English content");
 return h;
}
fs.writeFileSync('docs/decision-lab-final.html',buildFinal(fs.readFileSync('docs/decision-lab.html','utf8'),fs.readFileSync('supplementary/ENV31/S55/outputs/S55_public_explorer.html','utf8')));
