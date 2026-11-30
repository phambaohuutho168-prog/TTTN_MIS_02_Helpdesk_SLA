from pathlib import Path
from datetime import datetime
import shutil

root = Path.cwd()
p = root / 'templates/dashboard.html'
if not p.is_file():
    raise SystemExit('Hay chay script trong thu muc Code.')
old = p.read_text(encoding='utf-8')
links = [
    '<a class="nav-link" href="/portal"><span aria-hidden="true">←</span> Về trang chính</a>',
    '<a href="/portal">Về trang chính</a>',
]
if 'data-dashboard-admin' not in old:
    raise SystemExit('Can cai sua_menu_dashboard.py truoc.')
if all(x not in old for x in links) and 'Về trang chính' not in old:
    raise SystemExit('OK: Nut da duoc bo.')
if any(old.count(x) != 1 for x in links):
    raise SystemExit('Ma nguon khong khop; chua sua file.')
new = old
for link in links:
    new = ''.join(line for line in new.splitlines(keepends=True) if line.strip() != link)
if any(x in new for x in links) or 'Về trang chính' in new:
    raise SystemExit('Khong the bo nut an toan; chua sua file.')
backup = root / ('backup-dashboard-menu-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f')) / 'templates/dashboard.html'
backup.parent.mkdir(parents=True)
shutil.copy2(p, backup)
try:
    p.write_text(new, encoding='utf-8')
except Exception:
    shutil.copy2(backup, p)
    raise
print('OK: Removed duplicate navigation. Backup:', backup)
