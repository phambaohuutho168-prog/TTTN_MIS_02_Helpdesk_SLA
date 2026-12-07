# HỆ THỐNG QUẢN LÝ YÊU CẦU HỖ TRỢ VÀ SLA

**Helpdesk Request and SLA Management System**

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688?logo=fastapi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql)
![Redis](https://img.shields.io/badge/Redis-7-DC382D?logo=redis)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker)

## 1. Giới thiệu dự án

Hệ thống Helpdesk SLA là ứng dụng web quản lý tập trung các yêu cầu hỗ trợ (ticket), từ tiếp nhận, phân loại, phân công và xử lý đến xác nhận kết quả, đóng yêu cầu và đánh giá mức độ hài lòng. Hệ thống hỗ trợ theo dõi cam kết mức dịch vụ (Service Level Agreement – SLA), truy vết hoạt động và cung cấp dữ liệu phục vụ quản trị.

Dự án được thực hiện trong khuôn khổ Học kỳ doanh nghiệp của Nhóm 03, ngành Hệ thống thông tin quản lý, Đại học Giao thông vận tải Thành phố Hồ Chí Minh (UTH), tại Trung tâm Thông tin - Thư viện.

- Đề tài: **Hệ thống quản lý yêu cầu hỗ trợ và SLA**.
- Kho mã nguồn: [TTTN_MIS_02_Helpdesk_SLA](https://github.com/phambaohuutho168-prog/TTTN_MIS_02_Helpdesk_SLA).
- Phiên bản API khai báo trong mã nguồn: `1.0.0`.
- Bản README được cập nhật theo mã nguồn bàn giao ngày 07/12/2026.

> Đây là sản phẩm học tập và triển khai thử nghiệm. Các kết quả kiểm thử nội bộ không đồng nghĩa với nghiệm thu chính thức, chứng nhận bảo mật hoặc hiệu quả KPI trong môi trường sản xuất.

## 2. Thành viên thực hiện

| STT | Họ và tên |
| --- | --- |
| 1 | Phạm Bao Hữu Thọ |
| 2 | Lại Lê Phương Anh |
| 3 | Nguyễn Thị Mai Thy |
| 4 | Nguyễn Thị Thảo Nhi |
| 5 | Trương Dư Hoài |

**Giảng viên hướng dẫn:** GV. Mai Ngọc Châu và GV. Nguyễn Chi Thảo.  
**Cố vấn doanh nghiệp:** TS. Đặng Nhân Cách – Giám đốc Trung tâm Thông tin - Thư viện.

## 3. Chức năng hệ thống

### 3.1. Vai trò người dùng

| Vai trò | Mã trong hệ thống | Phạm vi chức năng |
| --- | --- | --- |
| Người gửi yêu cầu (Requester) | `REQUESTER` | Tạo và theo dõi ticket của mình, bổ sung thông tin, trao đổi, đính kèm, xác nhận kết quả, mở lại theo điều kiện và đánh giá hài lòng; tra cứu kho tri thức, sử dụng HELI. |
| Người xử lý (Handler / Processor) | `PROCESSOR` | Xem và xử lý ticket được phân công, phản hồi, yêu cầu bổ sung, ghi nhận kết quả, từ chối theo quy tắc nghiệp vụ, theo dõi SLA và dashboard trong phạm vi quyền; soạn bài viết nháp, sử dụng HELI gợi ý xử lý. |
| Quản trị viên (Admin) | `ADMIN` | Quản lý tài khoản, vai trò, phòng ban, danh mục, mức ưu tiên, phân công ticket, chính sách SLA, cấu hình vận hành, nhật ký kiểm toán, kho tri thức và báo cáo toàn hệ thống theo quyền. |

Quyền truy cập được kiểm soát phía API, không chỉ bằng việc ẩn hoặc hiện nút trên giao diện. `PROCESSOR` là tên vai trò trong mã nguồn; Handler là tên gọi nghiệp vụ tương ứng.

### 3.2. Các phân hệ

| Phân hệ | Chức năng chính |
| --- | --- |
| Xác thực và phiên | Đăng nhập, JWT, refresh token, đăng xuất, hồ sơ cá nhân, thay đổi mật khẩu, thiết lập mật khẩu lần đầu, khôi phục bằng liên kết email. |
| Tài khoản và phân quyền | RBAC, quản lý tài khoản, vai trò, phòng ban; tải mẫu, kiểm tra và nhập danh sách Excel; xuất danh sách tài khoản. |
| Ticket và workflow | Tạo yêu cầu, tra cứu, lọc, phân trang, phân công/tái phân công, theo dõi lịch sử, phản hồi, yêu cầu bổ sung, xử lý, đóng, mở lại, từ chối. |
| Tệp đính kèm và trao đổi | Tải lên/tải xuống theo quyền, giới hạn dung lượng, bình luận công khai/nội bộ, chỉnh sửa bình luận theo điều kiện. |
| SLA và escalation | SLA phản hồi, SLA xử lý, tạm dừng/tiếp tục theo nghiệp vụ, cảnh báo, quá hạn, chính sách SLA có phiên bản. |
| Tự động hóa | Phân công theo Least Load, giới hạn tải, thông báo phân công, script quét cảnh báo SLA và tự động đóng ticket. |
| Báo cáo và thông báo | Hộp thông báo, đánh dấu đã đọc, đánh giá CSAT, dashboard KPI, xuất ticket Excel, xuất dashboard Excel/PDF. |
| Kho tri thức | Tìm kiếm, phân loại, xem bài viết, trạng thái nháp/công bố/lưu trữ, đánh giá hữu ích, nhập bài viết Excel theo quyền. |
| HELI | Trò chuyện, gợi ý phân loại ticket và mức ưu tiên, gợi ý hướng xử lý; tích hợp Gemini API và ngữ cảnh kho tri thức. |
| Quản trị vận hành | Audit Log, cấu hình tự phân công, SLA, tự đóng/mở lại, đánh giá, HELI, khôi phục mật khẩu và lịch sử cấu hình. |
| Giao diện | Portal, Admin, Dashboard, tìm kiếm dùng chung, giao diện thích ứng kích thước màn hình. |

HELI chỉ cung cấp gợi ý; người dùng cần kiểm tra trước khi áp dụng. Dịch vụ AI bên ngoài có thể gặp lỗi hạn mức, hết thời gian chờ hoặc mô hình không khả dụng.

## 4. Quy trình nghiệp vụ

Luồng xử lý chính (minh họa; các transition thực tế tuân theo quyền và business rules):

```mermaid
flowchart TD
    A[NEW - Mới] --> B[ASSIGNED - Đã phân công]
    B --> C[IN_PROGRESS - Đang xử lý]
    C --> D[PENDING_INFO - Chờ bổ sung]
    D --> C
    C --> E[RESOLVED - Đã xử lý]
    E --> F[CLOSED - Đã đóng]
    E --> G[REOPENED - Mở lại]
    F --> G
    G --> C
    C -. Từ chối theo quy tắc .-> H[REJECTED - Từ chối]
```

### 4.1. Chính sách SLA mẫu

Script `scripts/seed_initial_data.py` khởi tạo các mức sau; đây là cấu hình mẫu, không phải cam kết dịch vụ chính thức của đơn vị.

| Mức | Ý nghĩa | SLA phản hồi | SLA xử lý |
| --- | --- | ---: | ---: |
| P1 | Khẩn cấp | 15 phút | 240 phút |
| P2 | Cao | 30 phút | 480 phút |
| P3 | Trung bình | 60 phút | 1.440 phút |
| P4 | Thấp | 240 phút | 2.880 phút |

- Response SLA theo dõi thời hạn phản hồi; Resolution SLA theo dõi thời hạn xử lý.
- Phân công tự động ưu tiên người xử lý hợp lệ có ít ticket chưa kết thúc nhất, trong giới hạn tải cấu hình.
- Mặc định dịch vụ cấu hình vận hành đặt thời gian tự đóng và cửa sổ mở lại là 3 ngày, cảnh báo SLA 30 phút; giá trị thực tế có thể được thay đổi trong trang quản trị.
- Khi chưa có bản ghi cấu hình vận hành, tính năng tự phân công sử dụng `AUTO_ASSIGN_TICKETS` từ môi trường.

## 5. Kiến trúc và công nghệ

```mermaid
flowchart LR
    U[Requester / Handler / Admin] --> W[Web UI - HTML / CSS / JS]
    W --> A[FastAPI / Uvicorn]
    A --> S[Business services / RBAC / SLA]
    S --> P[(PostgreSQL 16)]
    S --> R[(Redis 7)]
    S --> L[Local attachment storage]
    A --> G[Gemini API - HELI]
    A --> M[SMTP - Email recovery]
    D[Docker Compose] -. services .-> P
    D -. services .-> R
```

| Thành phần | Công nghệ |
| --- | --- |
| Ngôn ngữ và runtime | Python; môi trường ZIP sử dụng Python 3.13 |
| Backend / API | FastAPI, Uvicorn, Pydantic |
| Giao diện | Jinja2, HTML, CSS, JavaScript |
| ORM và migration | SQLAlchemy AsyncIO 2.x, Alembic |
| Database | PostgreSQL 16, asyncpg |
| Phiên / giới hạn đăng nhập | Redis 7 |
| Bảo mật tài khoản | PyJWT, pwdlib/Argon2 |
| Excel / PDF | openpyxl, ReportLab |
| AI và HTTP client | Gemini API, HTTPX |
| Email | SMTP STARTTLS |
| Kiểm thử | Pytest, pytest-asyncio, SQLite/aiosqlite và test doubles |
| Hạ tầng phát triển | Docker Compose cho PostgreSQL và Redis; ứng dụng FastAPI chạy bằng Python trên máy host |

## 6. Cấu trúc mã nguồn

README này nằm tại `Code/README.md`. Các đường dẫn và lệnh tiếp theo được tính từ thư mục `Code`.

```text
Code/
├── alembic/                 # Migration và cấu hình phiên bản CSDL
│   └── versions/
├── app/
│   ├── api/                 # API router, first login, recovery
│   │   ├── dependencies/    # Authentication / authorization
│   │   └── v1/routes/       # Ticket, SLA, HELI, knowledge, admin...
│   ├── core/                # Config, security, RBAC, SLA, error contract
│   ├── database/            # Kết nối PostgreSQL và Redis
│   ├── middleware/          # Request ID
│   ├── models/              # SQLAlchemy models
│   ├── repositories/        # Truy cập dữ liệu
│   ├── schemas/             # Pydantic schemas
│   ├── services/            # Xử lý nghiệp vụ
│   ├── static/              # CSS, JavaScript, biểu tượng giao diện
│   └── main.py              # FastAPI entry point
├── data/                    # Dữ liệu KPI mô phỏng
├── evidence/                # Minh chứng kiểm thử từ các giai đoạn trước
├── scripts/                 # Seed, tác vụ SLA, test runners
├── storage/                 # Tệp runtime cục bộ (không commit)
├── templates/               # Portal, Admin, Dashboard, recovery, first login
├── tests/                   # Automated tests
├── .env.example             # Cấu hình mẫu, không có bí mật thật
├── .gitignore
├── alembic.ini
├── docker-compose.yml
├── pytest.ini
├── requirements.txt
└── README.md
```

## 7. Hướng dẫn cài đặt và khởi chạy (Windows)

### Bước 1. Chuẩn bị môi trường

Cài Git, Python 3.13 và Docker Desktop (có Docker Compose). Khởi động Docker Desktop trước khi chạy các dịch vụ.

```powershell
git clone https://github.com/phambaohuutho168-prog/TTTN_MIS_02_Helpdesk_SLA.git
cd TTTN_MIS_02_Helpdesk_SLA\Code
py -3.13 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install openpyxl==3.1.5 reportlab==5.1.2
```

> Trong snapshot ZIP, `requirements.txt` chưa khai báo `openpyxl` và `reportlab`, mặc dù mã nguồn sử dụng chúng. Hai phiên bản bổ sung trên được ghi nhận từ metadata thư viện trong môi trường ZIP. Nên bổ sung hai dòng này vào `requirements.txt` để cài đặt nhất quán. Nếu pip báo không tìm thấy phiên bản được ghim, kiểm tra phiên bản Python và kho package trước khi điều chỉnh.

### Bước 2. Tạo file cấu hình

Chỉ sao chép mẫu khi chưa có `.env` để tránh ghi đè cấu hình đang sử dụng.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Mở `.env`, thay `SECRET_KEY` bằng chuỗi ngẫu nhiên vừa tạo, thay các giá trị mẫu `CHANGE_ME` và bảo đảm thông tin kết nối PostgreSQL khớp với Docker Compose.

| Biến | Mục đích |
| --- | --- |
| `APP_ENV`, `DEBUG`, `BUILD_ID` | Môi trường, chế độ debug và mã nhận diện build |
| `SECRET_KEY` | Khóa ký JWT; tối thiểu 32 ký tự, không dùng placeholder |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Cấu hình khởi tạo PostgreSQL |
| `DATABASE_URL` | Chuỗi kết nối `postgresql+asyncpg://...` |
| `REDIS_URL` | Địa chỉ Redis, mặc định `redis://localhost:6379/0` |
| `SEED_ADMIN_EMAIL`, `SEED_ADMIN_FULL_NAME`, `SEED_ADMIN_PASSWORD` | Tài khoản Admin tạo bằng seed; mật khẩu ít nhất 12 ký tự |
| `SEED_DEMO_PASSWORD` | Mật khẩu demo cục bộ, ít nhất 12 ký tự |
| `ATTACHMENT_STORAGE_DIR`, `MAX_ATTACHMENT_SIZE_MB` | Nơi lưu tệp và giới hạn dung lượng |
| `AUTO_ASSIGN_TICKETS` | Bật/tắt tự phân công khi chưa có cấu hình lưu trong CSDL |

Không dùng mật khẩu demo trong môi trường công khai. Khi PostgreSQL đã có volume, thay biến mật khẩu trong `.env` không tự động đổi mật khẩu database đã khởi tạo.

### Bước 3. Khởi động hạ tầng và cập nhật cơ sở dữ liệu

```powershell
docker compose up -d
docker compose ps
python -m alembic upgrade head
python -m alembic current
python -m alembic heads
```

Hai dịch vụ `postgres` và `redis` cần hoạt động ổn định. Snapshot chứa 20 migration, revision cuối khai báo là `20261130_0020`. Không sử dụng `docker compose down -v` để xử lý lỗi thông thường vì lệnh này xóa volume dữ liệu.

### Bước 4. Tạo dữ liệu ban đầu

```powershell
python -m scripts.seed_initial_data
```

Script tạo vai trò, danh mục, trạng thái, mức ưu tiên, chính sách SLA mẫu và Admin theo cấu hình. Đăng nhập Admin bằng email và mật khẩu đã tự đặt trong `.env`.

Tùy chọn tạo bộ dữ liệu minh họa gồm sáu tình huống ticket và tài khoản demo:

```powershell
python -m scripts.seed_demo_data
```

Chỉ chạy seed demo trên cơ sở dữ liệu thử nghiệm; script có thể cập nhật tài khoản demo đã tồn tại. Không sử dụng dữ liệu cá nhân thật làm dữ liệu demo.

### Bước 5. Chạy ứng dụng

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

`--reload` dành cho phát triển. Docker Compose trong dự án chỉ khởi động database và Redis, không tự khởi động FastAPI.

| Thành phần | Địa chỉ cục bộ |
| --- | --- |
| Trang chính / Portal | <http://127.0.0.1:8000/portal> |
| Quản trị | <http://127.0.0.1:8000/admin> |
| Dashboard | <http://127.0.0.1:8000/dashboard> |
| Swagger / OpenAPI | <http://127.0.0.1:8000/docs> |
| Liveness | <http://127.0.0.1:8000/api/v1/health/live> |
| Readiness | <http://127.0.0.1:8000/api/v1/health/ready> |

### Lấy Access Token nhanh từ phiên đăng nhập hiện tại. 

Console nhập
copy(sessionStorage.getItem("helpdesk.dashboard.accessToken"));
hiển thị: sessionStorage.getItem("helpdesk.dashboard.accessToken")

## 8. Cấu hình các tính năng tích hợp

### 8.1. Trợ lý AI HELI

Thêm các biến dưới đây vào `.env` (file mẫu hiện chưa khai báo đầy đủ):

```dotenv
HELI_API_KEY="<API_KEY_CUA_BAN>"
HELI_MODEL="gemini-2.5-flash"
```

Tên mô hình trên là giá trị mặc định trong `app/core/config.py`, không phải xác nhận mô hình đang khả dụng. Chọn mô hình mà API key thực tế có quyền truy cập. Khởi động lại ứng dụng sau khi đổi `.env`. Kiểm tra các công tắc HELI trong cấu hình vận hành của Admin.

- Trò chuyện: `/api/v1/heli/chat`.
- Gợi ý phân loại: `/api/v1/heli/classify-ticket`.
- Gợi ý xử lý: `/api/v1/heli/tickets/{ticket_id}/suggest-solution`.

Không gửi API key ra frontend, không đưa dữ liệu nhạy cảm vào câu hỏi AI và không dùng gợi ý AI thay cho quyết định nghiệp vụ của người dùng.

### 8.2. Khôi phục mật khẩu qua email

Phiên bản mã nguồn hiện tại gửi **liên kết đặt lại mật khẩu có token**, không phải mã OTP nhập thủ công. Cấu hình SMTP STARTTLS, ví dụ Gmail:

```dotenv
SMTP_HOST="smtp.gmail.com"
SMTP_PORT=587
SMTP_FROM="<EMAIL_GUI>"
SMTP_USER="<EMAIL_GUI>"
SMTP_PASSWORD="<MAT_KHAU_UNG_DUNG>"
RESET_PUBLIC_URL="https://<TEN_MIEN_HTTPS_CUA_BAN>"
```

- Sử dụng thông tin xác thực SMTP phù hợp với nhà cung cấp email; không ghi mật khẩu thật trong README.
- `RESET_PUBLIC_URL` phải là origin HTTPS hợp lệ, không có đường dẫn, query hoặc fragment. `http://127.0.0.1:8000` không đáp ứng điều kiện kiểm tra của tính năng recovery.
- Bật chức năng khôi phục trong cấu hình Admin; thời hạn mặc định là 15 phút, có thể điều chỉnh.
- Các route recovery nằm ngoài tiền tố `/api/v1`: `/account/recovery/request`, `/account/recovery/reset`, trang `/account/recovery`.

### 8.3. Excel và PDF

Tính năng nhập/xuất Excel sử dụng openpyxl. Xuất dashboard PDF sử dụng ReportLab và cần font TrueType có hỗ trợ Unicode tiếng Việt. Mã nguồn tìm font hệ điều hành hoặc đường dẫn tùy chỉnh. Nếu thiếu font, đặt biến môi trường trước khi khởi chạy, ví dụ:

```powershell
$env:HELPDESK_REPORT_FONT = 'C:\Windows\Fonts\arial.ttf'
```

### 8.4. Truy cập từ bên ngoài (tùy chọn)

Có thể dùng Tailscale Funnel để chuyển tiếp ứng dụng thử nghiệm qua HTTPS. Tailscale phải được cài đặt và cấu hình phù hợp trên máy host. Ví dụ sau khi ứng dụng đã chạy:

```powershell
tailscale funnel 8000
tailscale funnel status
```

Địa chỉ demo ghi trong hồ sơ bàn giao: <https://helpdesk-sla.tail7127bc.ts.net/> (khả năng truy cập phụ thuộc máy host và Funnel; chưa xác minh trạng thái trực tuyến tại thời điểm viết README).

Chỉ bật truy cập công cộng khi được phép, đổi mật khẩu demo, bảo vệ dữ liệu thử nghiệm và rà soát cấu hình. Không công khai cổng PostgreSQL/Redis. Tắt Funnel khi không còn cần thiết.

## 9. API tiêu biểu

Tiền tố REST API mặc định là `/api/v1`. Xem Swagger `/docs` để biết schema, tham số và các API còn lại.

| Phương thức | Endpoint (sau `/api/v1`) | Chức năng |
| --- | --- | --- |
| POST | `/auth/login`, `/auth/refresh`, `/auth/logout` | Xác thực và quản lý phiên |
| GET | `/auth/me` | Thông tin người dùng hiện tại |
| PATCH | `/users/me` | Cập nhật hồ sơ |
| POST | `/users/me/password` | Đổi mật khẩu cá nhân |
| GET / POST | `/tickets` | Danh sách / tạo ticket |
| GET | `/tickets/{ticket_id}` | Chi tiết ticket |
| PUT | `/tickets/{ticket_id}/assignment` | Phân công hoặc phân công lại |
| POST | `/tickets/{ticket_id}/start` | Bắt đầu xử lý |
| POST | `/tickets/{ticket_id}/request-info`, `/tickets/{ticket_id}/provide-info` | Yêu cầu / cung cấp thông tin |
| POST | `/tickets/{ticket_id}/resolve`, `/tickets/{ticket_id}/close` | Ghi nhận kết quả / đóng |
| POST | `/tickets/{ticket_id}/reopen`, `/tickets/{ticket_id}/reject` | Mở lại / từ chối |
| GET | `/tickets/{ticket_id}/sla` | Theo dõi SLA |
| GET | `/sla/breaches` | Theo dõi vi phạm SLA |
| GET | `/notifications` | Danh sách thông báo |
| GET | `/dashboard/overview`, `/dashboard/sla-performance` | Thống kê dashboard |
| GET | `/dashboard/export/{file_format}` | Xuất `xlsx` hoặc `pdf` |
| GET | `/tickets/export` | Xuất danh sách ticket Excel |
| GET / POST | `/admin/users` | Quản lý tài khoản |
| GET / POST | `/admin/users/import/template` (GET), `/admin/users/import` (POST) | Mẫu / nhập tài khoản Excel |
| GET | `/admin/users/export` | Xuất tài khoản Excel |
| GET / PUT | `/admin/operating-settings` | Cấu hình vận hành |
| GET | `/admin/sla-policies` | Danh sách chính sách SLA |
| POST | `/admin/sla-policies/{priority_id}/versions` | Tạo phiên bản chính sách |
| GET | `/admin/audit-logs` | Nhật ký kiểm toán |
| GET / POST | `/knowledge` | Tra cứu / tạo bài viết theo quyền |
| PUT | `/knowledge/{article_id}` | Cập nhật bài viết |
| GET / POST | `/knowledge/excel/template` (GET), `/knowledge/excel/import` (POST) | Mẫu / nhập bài viết Excel |
| POST | `/heli/chat` | Trò chuyện với HELI |
| POST | `/heli/classify-ticket` | Gợi ý phân loại |
| POST | `/heli/tickets/{ticket_id}/suggest-solution` | Gợi ý hướng xử lý |
| GET | `/health/live`, `/health/ready` | Kiểm tra sức khỏe hệ thống |

## 10. Tác vụ định kỳ và vận hành

Hai script dưới đây chạy một lượt rồi kết thúc; `app/main.py` không tự khởi động scheduler cho chúng.

```powershell
python -m scripts.process_sla_escalations
python -m scripts.auto_close_resolved
```

Nếu cần thực thi định kỳ, thiết lập Windows Task Scheduler hoặc bộ lập lịch phù hợp, dùng đúng thư mục `Code`, Python của môi trường ảo và biến cấu hình. Không coi tác vụ định kỳ đã được thiết lập chỉ vì ứng dụng đang chạy.

Kiểm tra hệ thống trước bàn giao:

```powershell
git status --short
git log -1 --oneline
python --version
docker compose ps
python -m alembic current
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health/live
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health/ready
```

Dừng ứng dụng bằng `Ctrl+C`, sau đó có thể chạy `docker compose stop` để dừng các dịch vụ mà vẫn giữ dữ liệu.

## 11. Kiểm thử và đánh giá

### 11.1. Chạy kiểm thử

Thực hiện trên môi trường kiểm thử riêng. Fixture trong `tests/conftest.py` sử dụng SQLite in-memory, thư mục đính kèm tạm và session store giả lập; điều này không thay thế kiểm thử tích hợp PostgreSQL, Redis, SMTP hoặc Gemini thực tế.

```powershell
python -m pytest -q
python -m pytest -q --junitxml=evidence/latest_regression_junit.xml
```

Lệnh thứ hai là lựa chọn thay thế nếu cần xuất minh chứng JUnit. Có thể chạy theo nhóm:

```powershell
python -m pytest -m business_rule -v
python -m pytest -m uat -v
python -m pytest -m ui_complete -v
python -m pytest tests/test_email_recovery.py tests/test_first_login.py -v
```

Các script hỗ trợ tạo lại minh chứng:

```powershell
python scripts/run_automated_tests.py
python scripts/run_uat.py
python scripts/run_evaluation.py
python scripts/run_release_candidate.py
python scripts/run_ui_tests.py
```

### 11.2. Kết quả và giới hạn minh chứng

Các tệp trong `evidence/` của ZIP chứa kết quả lưu từ những giai đoạn trước:

| Nội dung | Kết quả ghi trong hồ sơ cũ | Tệp minh chứng |
| --- | --- | --- |
| Business-rule tests | 10/10 đạt | `evidence/automated_business_rule_test_result.txt` |
| Kịch bản UAT tự động theo vai trò | 3/3 đạt | `evidence/three_roles_uat_test_result.txt` |
| Regression release candidate | 308/308 đạt | `evidence/release_candidate_result.txt` |
| Kiểm thử UI | 5/5 đạt; regression 308/308 | `evidence/responsive_ui_test_result.txt` |
| KPI mô phỏng CV054 | 8/10 chỉ tiêu mẫu đạt | `evidence/kpi_evaluation_test_result.txt` |

Báo cáo HKDN tháng 12/2026 ghi nhận **157/157 ca checklist đạt** và **350 bài Pytest đạt** theo ảnh minh chứng của nhóm. Đây là các số liệu báo cáo tại thời điểm nhóm thực hiện, không phải kết quả chạy lại từ ZIP trong lần cập nhật README này. Không cộng hai số thành 507 ca độc lập vì có thể trùng phạm vi.

Kết quả KPI CV054 là dữ liệu mô phỏng lịch sử, không phải KPI vận hành thực tế. Kịch bản mang marker `uat` là kiểm thử tự động theo vai trò, không thay cho biên bản nghiệm thu của người dùng nghiệp vụ. Chưa có căn cứ xác nhận KPI thực tế, UAT chính thức, thử tải quy mô lớn hoặc đánh giá bảo mật độc lập.

## 12. Xử lý sự cố thường gặp

| Hiện tượng | Kiểm tra / xử lý |
| --- | --- |
| Không kết nối database | Docker Desktop, `docker compose ps`, mật khẩu và `DATABASE_URL`, cổng 5432. |
| Redis không hoạt động | Kiểm tra container, `REDIS_URL`, cổng 6379 và readiness. |
| Thiếu bảng hoặc cột | Kiểm tra revision rồi chạy `python -m alembic upgrade head` đúng database. |
| Lỗi thiếu `openpyxl` / `reportlab` | Cài các dependency bổ sung ở mục 7. |
| PDF lỗi font | Kiểm tra font Unicode và `HELPDESK_REPORT_FONT`. |
| HELI báo 401/429/503 | Kiểm tra API key, model, quota, mạng và cấu hình tính năng; không công khai key trong log. |
| Không nhận email khôi phục | Kiểm tra SMTP STARTTLS, thông tin xác thực, thư rác, HTTPS `RESET_PUBLIC_URL`, Redis và công tắc recovery. |
| Ticket chưa tự phân công | Kiểm tra công tắc auto-assign, tài khoản `PROCESSOR` hợp lệ và giới hạn số ticket đang mở. |
| Không có cảnh báo SLA / auto-close | Kiểm tra chính sách, cấu hình vận hành và lịch chạy hai script tại mục 10. |
| Cổng 8000 đang được dùng | Dừng tiến trình cũ hoặc chọn cổng khác, cập nhật URL tích hợp tương ứng. |

## 13. Bảo mật và bàn giao

- Không commit `.env`, khóa JWT, Gemini API key, mật khẩu SMTP, token, database cục bộ, dữ liệu người dùng thật hoặc tệp đính kèm runtime.
- Không đưa `.venv/`, `.pytest_cache/`, `__pycache__/` và `storage/` vào ZIP bàn giao. Dùng `.env.example` và `requirements.txt` để tái tạo môi trường.
- Tạo khóa riêng và mật khẩu riêng cho từng môi trường. Nếu bí mật từng bị chia sẻ, thay hoặc thu hồi bí mật đó; `.gitignore` không xóa dữ liệu đã commit.
- Khi triển khai công khai, kiểm tra HTTPS, quyền truy cập, backup/restore, nhật ký, hạn mức và chính sách bảo vệ dữ liệu; giới hạn hoặc vô hiệu hóa Swagger nếu cần bằng cấu hình/mã ứng dụng phù hợp (snapshot hiện bật `/docs` mặc định).
- Không sử dụng `--reload` cho vận hành chính thức; cần kế hoạch triển khai và giám sát riêng.

## 14. Hồ sơ dự án và hướng phát triển

Báo cáo Word chính thức: [`DOCX/BaoCaoHocKyDoanhNghiep_Nhom03_QuanLyYeuCauHoTroVaSLA.docx`](../DOCX/BaoCaoHocKyDoanhNghiep_Nhom03_QuanLyYeuCauHoTroVaSLA.docx).

Sơ đồ quy trình To-Be: [`Extra/Diagrams/To_Be_Support_Process/`](../Extra/Diagrams/To_Be_Support_Process/).

Các tài liệu trên được đặt ngoài thư mục `Code` trong repository; bộ mã nguồn ZIP riêng không chứa các thư mục đó.

Hướng phát triển: hoàn thiện minh chứng UAT, đánh giá KPI bằng dữ liệu vận hành được phép sử dụng, thử tải và kiểm thử bảo mật độc lập, nâng cao độ ổn định HELI, bổ sung giám sát tác vụ định kỳ, sao lưu và khôi phục dữ liệu.

---

**Nhóm 03 – Học kỳ doanh nghiệp 2026 | Hệ thống thông tin quản lý | UTH**
