from pathlib import Path
from datetime import datetime
import shutil

root = Path.cwd()
h = root / 'templates/dashboard.html'
j = root / 'app/static/dashboard.js'
if not h.is_file() or not j.is_file():
    raise SystemExit('Hay chay script trong thu muc Code.')
a, b = h.read_text(encoding='utf-8'), j.read_text(encoding='utf-8')
marker = 'data-dashboard-admin'
if marker in a and 'dashboard-nav-2' in a and marker in b:
    raise SystemExit('OK: Dashboard navigation already installed.')
def replace_once(s, old, new):
    if s.count(old) != 1:
        raise SystemExit('Khong khop phien ban ma nguon; chua sua file: ' + old[:80])
    return s.replace(old, new, 1)
a = replace_once(a, '<a class="nav-link" href="/docs#/Tickets"><span aria-hidden="true">▤</span> Ticket</a>\n                <a class="nav-link" href="/docs#/Dashboard"><span aria-hidden="true">◴</span> Báo cáo API</a>\n                <a class="nav-link" href="/docs"><span aria-hidden="true">⌘</span> Tài liệu API</a>', '<a class="nav-link" href="/portal"><span aria-hidden="true">▤</span> Ticket</a>\n                <a class="nav-link" href="/portal#kb-section"><span aria-hidden="true">▣</span> Kho tri thức</a>\n                <a class="nav-link" href="/admin" data-dashboard-admin hidden><span aria-hidden="true">⚙</span> Quản trị hệ thống</a>\n                <a class="nav-link" href="/portal"><span aria-hidden="true">←</span> Về trang chính</a>')
a = replace_once(a, '<a href="/docs#/Tickets">Ticket</a>\n                <a href="/docs#/Dashboard">Báo cáo API</a>', '<a href="/portal">Ticket</a>\n                <a href="/portal#kb-section">Kho tri thức</a>\n                <a href="/admin" data-dashboard-admin hidden>Quản trị hệ thống</a>\n                <a href="/portal">Về trang chính</a>')
a = replace_once(a, '/static/dashboard.js?v=report-1', '/static/dashboard.js?v=dashboard-nav-2')
b = replace_once(b, '    const role = dashboardRole();\n    elements.userName.textContent', '    const role = dashboardRole();\n    document.querySelectorAll("[data-dashboard-admin]").forEach((link) => {\n        link.hidden = role !== "ADMIN";\n    });\n    elements.userName.textContent')
backup = root / ('backup-dashboard-nav-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
for p in (h,j):
    dest = backup / p.relative_to(root)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p,dest)
try:
    h.write_text(a, encoding='utf-8')
    j.write_text(b, encoding='utf-8')
except Exception:
    for p in (h,j): shutil.copy2(backup / p.relative_to(root),p)
    raise
print('OK: Dashboard navigation installed. Backup:', backup)
