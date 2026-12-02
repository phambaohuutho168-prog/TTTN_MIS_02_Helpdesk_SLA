(()=>{
'use strict';
const $=id=>document.getElementById(id);
const node=(tag,text)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;return e;};
function init(){
 const anchor=$('kb-new');if(!anchor||$('kb-excel-open'))return;
 const make=(id,label)=>{const b=node('button',label);b.id=id;b.type='button';b.className='button button--secondary';return b;};
 const template=make('kb-excel-template','Tải file mẫu'), open=make('kb-excel-open','Nhập từ Excel');
 // KB_EXCEL_LAYOUT_V2
 const toolbar=anchor.closest('.kb-controls');
 if(!toolbar)return;
 const group=node('div');group.className='kb-excel-toolbar';
 const manage=$('kb-manage');
 toolbar.append(group);
 group.append(template,open);
 if(manage)group.append(manage);
 group.append(anchor);
 const syncToolbar=()=>{const hide=Array.from(group.children).every(b=>b.hidden);if(group.hidden!==hide)group.hidden=hide;};
 new MutationObserver(syncToolbar).observe(group,{subtree:true,attributes:true,attributeFilter:['hidden']});
 syncToolbar();
 const panel=node('section');panel.className='kb-excel-panel';panel.hidden=true;
 const heading=node('h3','Nhập bài viết từ Excel'), hint=node('p','Tối đa 100 bài, 2 MB. Bài trùng hoặc không hợp lệ sẽ được bỏ qua.');
 const input=node('input');input.type='file';input.accept='.xlsx';input.setAttribute('aria-label','Chọn file Excel');
 const preview=make('kb-excel-preview','Kiểm tra dữ liệu'), confirm=make('kb-excel-confirm','Xác nhận nhập'), close=make('kb-excel-close','Đóng');confirm.disabled=true;
 const actions=node('div');actions.className='kb-excel-actions';actions.append(preview,confirm,close);
 const status=node('p');status.setAttribute('role','status');const output=node('div');output.className='kb-excel-output';
 panel.append(heading,hint,input,actions,status,output);$('kb-message').before(panel);
 const sync=()=>{template.hidden=open.hidden=anchor.hidden;if(anchor.hidden)panel.hidden=true;};new MutationObserver(sync).observe(anchor,{attributes:true,attributeFilter:['hidden']});sync();
 const headers=()=>({Authorization:'Bearer '+sessionStorage.getItem('helpdesk.dashboard.accessToken')});
 async function call(path,options={}){const r=await fetch('/api/v1/knowledge/excel/'+path,{...options,headers:headers()});if(!r.ok){let p;try{p=await r.json();}catch{}throw Error(p?.message||'Yêu cầu thất bại ('+r.status+').');}return r;}
 let checked=null,busy=false;
 const reset=()=>{checked=null;confirm.disabled=true;output.replaceChildren();status.textContent='';};input.onchange=reset;
 open.onclick=()=>{panel.hidden=false;panel.scrollIntoView({block:'nearest'});};close.onclick=()=>{panel.hidden=true;};
 template.onclick=async()=>{try{const r=await call('template');const url=URL.createObjectURL(await r.blob());const a=node('a');a.href=url;a.download='mau_bai_viet.xlsx';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}catch(e){$('kb-message').textContent=e.message;}};
 function render(data,commit){output.replaceChildren();status.textContent=commit?`Đã nhập ${data.created} bài; bỏ qua ${data.skipped} dòng.`:`Hợp lệ: ${data.valid}; bỏ qua: ${data.skipped}.`;
 const table=node('table'), head=node('thead'), hr=node('tr');for(const h of ['Dòng','Tiêu đề','Danh mục','Trạng thái','Kết quả'])hr.append(node('th',h));head.append(hr);table.append(head);const body=node('tbody');for(const r of data.rows){const tr=node('tr');for(const v of [r.row,r.title,r.category||'Chung',r.status,r.error||(commit?'Đã nhập':'Hợp lệ')])tr.append(node('td',String(v)));body.append(tr);}table.append(body);output.append(table);}
 async function run(commit){if(busy)return;const file=input.files[0];if(!file){status.textContent='Chọn file Excel trước.';return;}if(commit&&checked!==file)return;busy=true;preview.disabled=confirm.disabled=input.disabled=true;try{const fd=new FormData();fd.append('file',file);const r=await call('import?preview='+String(!commit),{method:'POST',body:fd});const p=await r.json();render(p.data,commit);checked=!commit&&p.data.valid?file:null;if(commit){input.value='';$('kb-search').dispatchEvent(new Event('input'));}}catch(e){checked=null;status.textContent=e.message;}finally{busy=false;input.disabled=preview.disabled=false;confirm.disabled=!checked;}}
 preview.onclick=()=>run(false);confirm.onclick=()=>run(true);
}
document.addEventListener('DOMContentLoaded',init);
})();
