from io import BytesIO
from zipfile import ZipFile

from openpyxl import Workbook, load_workbook
from pydantic import ValidationError

from app.schemas.user import AdminUserCreateRequest

HEADERS = ['full_name', 'email', 'password', 'phone', 'department_id', 'role_ids', 'is_active']
MAX_ROWS = 500
MAX_FILE_SIZE = 2 * 1024 * 1024


def create_excel_template():
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = 'DanhSachTaiKhoan'
    sheet.append(HEADERS)
    sheet.freeze_panes = 'A2'
    for column in ['A', 'B', 'C', 'D', 'F']:
        sheet.column_dimensions[column].width = 30
    for row in range(2, MAX_ROWS + 2):
        for column in ['C', 'D', 'F']:
            sheet[f'{column}{row}'].number_format = '@'
    output = BytesIO()
    workbook.save(output)
    workbook.close()
    output.seek(0)
    return output


def parse_active(value):
    if value is None or value == '':
        return True
    normalized = str(value).strip().lower()
    if normalized in ('true', '1', 'yes'):
        return True
    if normalized in ('false', '0', 'no'):
        return False
    raise ValueError('Trạng thái phải là TRUE hoặc FALSE.')


def parse_excel(content: bytes):
    if len(content) > MAX_FILE_SIZE:
        raise ValueError('File không được vượt quá 2 MB.')
    with ZipFile(BytesIO(content)) as archive:
        if sum(x.file_size for x in archive.infolist()) > 20 * 1024 * 1024:
            raise ValueError('Nội dung Excel quá lớn.')
    workbook = load_workbook(BytesIO(content), read_only=True, data_only=False, keep_links=False)
    try:
        sheet = workbook.active
        rows = sheet.iter_rows(values_only=True)
        headers = [str(value or '').strip() for value in next(rows, ())]
        if headers != HEADERS:
            raise ValueError('File không đúng cấu trúc. Vui lòng sử dụng file mẫu.')
        results = []
        seen_emails = set()
        for row_number, row in enumerate(rows, start=2):
            if row_number > MAX_ROWS + 1:
                raise ValueError('Chỉ hỗ trợ tối đa 500 dòng.')
            if all(value is None for value in row):
                continue
            item = dict(zip(HEADERS, row))
            email = str(item.get('email') or '').strip().lower()
            result = {'row': row_number, 'email': email, 'full_name': str(item.get('full_name') or ''), 'valid': False, 'error': None, 'payload': None}
            try:
                if any(isinstance(value, str) and value.startswith('=') for value in row):
                    raise ValueError('Không hỗ trợ ô chứa công thức.')
                roles = [int(value.strip()) for value in str(item.get('role_ids') or '').split(',') if value.strip()]
                department = item.get('department_id')
                payload = AdminUserCreateRequest(
                    full_name=str(item.get('full_name') or ''),
                    email=email,
                    password=str(item.get('password') or ''),
                    phone=str(item['phone']) if item.get('phone') else None,
                    department_id=department if department not in (None, '') else None,
                    role_ids=roles,
                    is_active=parse_active(item.get('is_active')),
                )
                if email in seen_emails:
                    raise ValueError('Email bị trùng trong file Excel.')
                seen_emails.add(email)
                result['valid'] = True
                result['payload'] = payload
            except ValidationError as exc:
                result['error'] = '; '.join('.'.join(map(str, error['loc'])) + ': ' + error['msg'] for error in exc.errors())
            except (ValueError, TypeError) as exc:
                result['error'] = str(exc)
            results.append(result)
        if not results:
            raise ValueError('File không có danh sách tài khoản.')
        return results
    finally:
        workbook.close()
