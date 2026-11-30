(() => {
 window.addEventListener('admin:authenticated', () => window.dispatchEvent(new Event('portal:authenticated')));
 window.addEventListener('portal:profile-updated', e => {
  const user=e.detail?.user; if(user) document.getElementById('admin-current-user-name').textContent=user.full_name;
 });
 window.addEventListener('portal:open-ticket', e => {
  const id=Number(e.detail?.ticketId); if(Number.isSafeInteger(id)&&id>0) location.href='/portal?open_ticket='+id;
 });
})();
