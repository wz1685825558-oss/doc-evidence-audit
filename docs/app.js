"use strict";
const data=window.DOC_DEMO;
let locale=(navigator.language||"en").toLowerCase().startsWith("zh")?"zh":"en";
let selected=0, page=1, revealed=false;
const $=id=>document.getElementById(id);
const t=(en,zh)=>locale==="zh"?zh:en;
const statuses={
 "quote_matched":["Literal quote matched","字面引句匹配"],
 "wrong_page":["Quote is on another page","引文在其他页"],
 "quote_truncates_token":["Quote cuts a word/number","截断单词或数字"],
 "quote_not_found":["Quote not found","未找到原文"],
 "unreadable_page":["No extracted text","无可提取文本"],
 "page_out_of_range":["Page out of range","页码越界"],
 "unknown_document":["Unknown document","未知文档"],
 "present":["Present in cited quote","引文中存在"],
 "not_in_quote":["Not in cited quote","引文中不存在"],
 "present_in_matched_quote":["Present in matched quote","匹配引文中存在"],
 "not_in_matched_quotes":["Not in matched quotes","匹配引文中不存在"],
 "invalid_literal":["Unsupported literal","不支持的数值形式"],
 "unparsed_numeric_fragment":["Needs manual review","需人工复核"]
};
function label(code){const a=statuses[code];return a?t(a[0],a[1]):code;}
function el(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;}
function renderText(){document.documentElement.lang=locale;document.querySelectorAll("[data-en][data-zh]").forEach(n=>n.textContent=n.dataset[locale]);$("lang").textContent=t("中文","EN");}
function renderSource(){
 const c=data.cases[selected]; const q=c.input.citations[0].quote; const value=data.pages[page-1];
 const box=$("source-page");box.replaceChildren();
 // Visual highlighting compares the exact string; the Python report may use
 // additional documented normalization. This is an illustration, not a verifier.
 const i=value.indexOf(q);
 if(revealed&&i>=0){
   box.append(document.createTextNode(value.slice(0,i)),el("mark",q),document.createTextNode(value.slice(i+q.length)));
 }else box.textContent=value;
 $("source-index").textContent=t("Page "+page+" of "+data.pages.length,"第 "+page+" / "+data.pages.length+" 页");
 const tabs=$("pages");tabs.replaceChildren();
 data.pages.forEach((_,idx)=>{const b=el("button",t("Page "+(idx+1),"第 "+(idx+1)+" 页"),"page-tab");b.type="button";b.setAttribute("aria-pressed",String(page===idx+1));b.onclick=()=>{page=idx+1;renderSource();};tabs.append(b);});
}
function detail(title,body){const d=el("div",undefined,"detail");d.append(el("b",title),el("span",body));return d;}
function renderResult(){
 const c=data.cases[selected],r=c.result,e=r.citations[0],pass=r.status==="evidence_checks_pass";
 $("result").hidden=!revealed;
 $("result").classList.toggle("review",!pass);
 // Link only to a new issue draft with this public demo's case ID. Never
 // append the visitor's source text or submit anything automatically.
 const feedback=new URL("https://github.com/wz1685825558-oss/doc-evidence-audit/issues/new");
 feedback.searchParams.set("template","evidence-issue.md");
 feedback.searchParams.set("title","[Evidence] Demo case "+String(selected+1).padStart(2,"0")+" ("+c.id+")");
 $("report-result").href=feedback.href;

 $("verdict").textContent=pass?t("✓ EVIDENCE CHECKS PASS","✓ 字面证据检查通过"):t("! REVIEW REQUIRED","! 需要复核");
 $("explanation").textContent=c.description[locale];
 const d=$("details");d.replaceChildren(detail(t("Quotation / page","引句 / 页码"),label(e.status)));
 if(e.other_matching_pages?.length)d.append(detail(t("Other matching pages","其他匹配页"),e.other_matching_pages.join(", ")));
 e.numeric_checks.forEach(n=>d.append(detail(t("Explicit number","显式数字")+" · "+n.literal,label(n.status))));
 r.statement_numeric_checks.forEach(n=>d.append(detail(t("Statement number","正文数字")+" · "+n.literal,label(n.status))));
 if(e.normalized_start!==undefined)d.append(detail(t("Normalized text offsets","标准化文本位置"),e.normalized_start+"–"+e.normalized_end));
}
function renderCase(){
 const cs=$("cases");cs.replaceChildren();
 data.cases.forEach((c,i)=>{const b=el("button",undefined,"case");b.type="button";b.setAttribute("aria-pressed",String(i===selected));b.append(el("span",String(i+1).padStart(2,"0"),"num"),el("span",c.label[locale]));b.onclick=()=>{selected=i;page=data.cases[i].input.citations[0].page;revealed=false;renderCase();};cs.append(b);});
 const c=data.cases[selected],cite=c.input.citations[0];
 $("statement").textContent=c.input.statement;$("quote").textContent=cite.quote;
 $("cited-page").textContent=t("Physical page "+cite.page,"物理页码 "+cite.page);
 const nums=$("literals");nums.replaceChildren();
 (cite.numbers||[]).forEach(n=>nums.append(el("span",n,"literal")));
 if(!cite.numbers?.length)nums.append(el("span",t("None supplied","未单独提供"),"muted"));
 renderSource();renderResult();
}
$("run").onclick=()=>{revealed=true;renderSource();renderResult();};
$("lang").onclick=()=>{locale=locale==="zh"?"en":"zh";renderText();renderCase();};
$("download").onclick=()=>{
 const c=data.cases[selected];
 const blob=new Blob([JSON.stringify({schema:"doc-evidence-claims/1",claims:[c.input]},null,2)],{type:"application/json"});
 const url=URL.createObjectURL(blob),a=el("a");a.href=url;a.download=c.id+".json";a.click();URL.revokeObjectURL(url);
};
$("copy").onclick=async()=>{try{await navigator.clipboard.writeText($("command").textContent);$("copy").textContent=t("Copied","已复制");}catch{$("copy").textContent=t("Select code to copy","请选中代码复制");}};
renderText();renderCase();
