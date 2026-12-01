(()=>{
"use strict";
const $=id=>document.getElementById(id), el=(tag,text)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n;};
const key="helpdesk.dashboard."; let categories=[], current=null, editing=null, manage=false, timer, seq=0;
const roles=()=>{try{return (JSON.parse(sessionStorage.getItem(key+"user"))?.roles||[]).map(r=>r.role_code);}catch{return [];}};
const isAdmin=()=>roles().includes("ADMIN"), staff=()=>isAdmin()||roles().includes("PROCESSOR");
async function api(path,method="GET",data){const token=sessionStorage.getItem(key+"accessToken");const r=await fetch("/api/v1"+path,{method,headers:{Authorization:"Bearer "+token,"Content-Type":"application/json"},...(data===undefined?{}:{body:JSON.stringify(data)})});const p=await r.json();if(!r.ok)throw Error(p.message||"Yêu cầu thất bại. Vui lòng đăng nhập lại nếu phiên hết hạn.");return p.data;}
function msg(s){$("kb-message").textContent=s;}
function button(text,fn){const b=el("button",text);b.type="button";b.className="button button--secondary";b.onclick=()=>Promise.resolve().then(fn).catch(e=>msg(e.message));return b;}
function fill(select,first){select.replaceChildren(new Option(first,""));for(const c of categories)select.add(new Option(c.category_name,c.category_id));}
let kbPage=1;
function renderArticles(rows){
 const out=$("kb-list");out.replaceChildren();
 const summary=el("div",`${rows.length} bài viết${rows.length===100?" (giới hạn kết quả)":""}`);summary.className="kb-summary";out.append(summary);
 if(!rows.length){out.append(el("p","Chưa có bài viết phù hợp."));return;}
 const size=12,pages=Math.ceil(rows.length/size);kbPage=Math.min(kbPage,pages);
 const grid=el("div");grid.className="kb-grid";
 for(const a of rows.slice((kbPage-1)*size,kbPage*size)){
 const card=el("article");card.className="kb-article";
 const top=el("div");top.className="kb-article-top";
 const cat=el("span",categories.find(c=>c.category_id===a.category_id)?.category_name||"Chung");cat.className="kb-category-tag";top.append(cat);
 if(manage){const status=el("span",({DRAFT:"Bản nháp",PUBLISHED:"Xuất bản",ARCHIVED:"Lưu trữ"})[a.status]||a.status);status.className="kb-status";top.append(status);}
 const title=button(a.title,()=>open(a.id));title.className="kb-article-title";
 const footer=el("div");footer.className="kb-article-footer";footer.append(el("span",`${a.views} lượt xem`));const read=button("Đọc bài viết →",()=>open(a.id));read.className="kb-read";footer.append(read);
 card.append(top,title,footer);grid.append(card);
 }out.append(grid);
 const nav=el("div");nav.className="kb-pagination";const prev=button("← Trước",()=>{kbPage--;renderArticles(rows);});prev.disabled=kbPage===1;const next=button("Sau →",()=>{kbPage++;renderArticles(rows);});next.disabled=kbPage===pages;nav.append(prev,el("span",`Trang ${kbPage} / ${pages}`),next);out.append(nav);
}
async function list(){const n=++seq;const params=new URLSearchParams({q:$("kb-search").value,manage:String(manage)});if($("kb-category").value)params.set("category_id",$("kb-category").value);const rows=await api("/knowledge?"+params);if(n!==seq)return;kbPage=1;renderArticles(rows);}
async function open(id){const a=await api("/knowledge/"+id);current=a;const d=$("kb-detail");d.replaceChildren(el("h3",a.title),el("p",a.content),el("p",`${a.helpful} lượt hữu ích`));d.children[1].className="kb-content";if(a.status==="PUBLISHED"){const b=button(a.voted?"Đã đánh giá":"Bài viết hữu ích",async()=>{await api("/knowledge/"+id+"/helpful","POST");b.disabled=true;b.textContent="Đã đánh giá";});b.disabled=a.voted;d.append(b);}if(isAdmin()||(staff()&&a.status==="DRAFT"&&a.author_id===JSON.parse(sessionStorage.getItem(key+"user")).user_id))d.append(button("Chỉnh sửa",()=>edit(a)));d.hidden=false;d.scrollIntoView({block:"start",behavior:"smooth"});}
function edit(a){editing=a;$("kb-form").hidden=false;$("kb-title").value=a?.title||"";$("kb-content").value=a?.content||"";$("kb-edit-category").value=a?.category_id||"";$("kb-status").value=a?.status||"DRAFT";$("kb-status").disabled=!isAdmin();$("kb-form").scrollIntoView({block:"nearest"});}
async function init(){if(!sessionStorage.getItem(key+"accessToken"))return;$("kb-manage").hidden=!staff();$("kb-new").hidden=!staff();categories=await api("/categories");fill($("kb-category"),"Tất cả danh mục");fill($("kb-edit-category"),"Không phân loại");await list();}
function safe(fn){return (...args)=>Promise.resolve().then(()=>fn(...args)).catch(e=>msg(e.message));}
document.addEventListener("DOMContentLoaded",()=>{if(!$("kb-section"))return;$("kb-search").oninput=()=>{clearTimeout(timer);timer=setTimeout(safe(list),300);};$("kb-category").onchange=safe(list);$("kb-manage").onclick=safe(async()=>{manage=!manage;$("kb-manage").textContent=manage?"Xem bài đã xuất bản":"Quản lý bài viết";$("kb-detail").hidden=true;await list();});$("kb-new").onclick=()=>edit(null);$("kb-cancel").onclick=()=>{$("kb-form").hidden=true;};$("kb-form").onsubmit=safe(async e=>{e.preventDefault();const b=$("kb-save");b.disabled=true;try{await api("/knowledge"+(editing?"/"+editing.id:""),editing?"PUT":"POST",{title:$("kb-title").value,content:$("kb-content").value,category_id:Number($("kb-edit-category").value)||null,status:isAdmin()?$("kb-status").value:"DRAFT"});$("kb-form").hidden=true;$("kb-detail").hidden=true;msg("Đã lưu bài viết.");await list();}finally{b.disabled=false;}});window.addEventListener("portal:authenticated",safe(init));if($("admin-shell")){const shell=$("admin-shell");if(!shell.hidden)safe(init)();else{const obs=new MutationObserver(()=>{if(!shell.hidden){obs.disconnect();safe(init)();}});obs.observe(shell,{attributes:true,attributeFilter:["hidden"]});}}const title=$("ticket-create-title-input");if(title){const suggest=el("div");title.after(suggest);let t,version=0;title.addEventListener("input",()=>{clearTimeout(t);const v=++version;suggest.replaceChildren();const q=title.value.trim();if(q.length<3)return;t=setTimeout(async()=>{try{const rows=await api("/knowledge?q="+encodeURIComponent(q));if(v!==version)return;if(rows.length){suggest.append(el("p","Bài viết liên quan:"));for(const a of rows.slice(0,3))suggest.append(button(a.title,async()=>{const d=await api("/knowledge/"+a.id);const p=el("p",d.content);p.className="kb-content";suggest.append(p);}));}}catch{}},400);});}});
})();
