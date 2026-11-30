(() => { window.addEventListener('portal:authenticated', () => {
 const url=new URL(location.href), id=Number(url.searchParams.get('open_ticket'));
 if(!Number.isSafeInteger(id)||id<=0)return;
 url.searchParams.delete('open_ticket'); history.replaceState(history.state,'',url);
 window.dispatchEvent(new CustomEvent('portal:open-ticket',{detail:{ticketId:id}}));
 }); })();
