from io import BytesIO
from datetime import datetime, timezone, timedelta
from pathlib import Path
import os


def report_sections(o, s):
    c = o.ticket_counts
    def sla_row(label, x):
        return [label, x.met, x.breached, x.total, x.compliance_rate]
    return [
        ('Tổng quan', ['Chỉ số', 'Giá trị'], [['Tổng ticket', c.total], ['Đang mở', c.open], ['Đã đóng', c.closed], ['Từ chối', c.rejected], ['Mở lại', c.reopened], ['Phản hồi TB (phút)', o.average_first_response_minutes], ['Số mẫu phản hồi', o.first_response_sample_size], ['Giải quyết TB (phút)', o.average_resolution_minutes], ['Số mẫu giải quyết', o.resolution_sample_size], ['Tỷ lệ SLA (%)', o.sla_compliance.compliance_rate], ['Điểm hài lòng (/5)', o.satisfaction.average_score]]),
        ('Trạng thái', ['Trạng thái', 'Số lượng'], [[x.status_name,x.count] for x in o.by_status]),
        ('Danh mục', ['Danh mục', 'Số lượng'], [[x.category_name,x.count] for x in o.by_category]),
        ('Ưu tiên', ['Ưu tiên', 'Số lượng'], [[x.priority_name,x.count] for x in o.by_priority]),
        ('SLA', ['Loại SLA','Đạt','Vi phạm','Tổng','Tỷ lệ (%)'], [sla_row('Phản hồi',s.response),sla_row('Giải quyết',s.resolution),sla_row('Tổng thể',s.overall)]),
        ('Xu hướng SLA', ['Ngày','Đạt','Vi phạm','Tổng','Tỷ lệ (%)'], [[x.date.isoformat(),x.met,x.breached,x.total,x.compliance_rate] for x in s.trend]),
        ('Hài lòng', ['Chỉ số','Giá trị'], [['Số ticket đánh giá',o.satisfaction.rated_tickets],['Điểm trung bình',o.satisfaction.average_score]]+[[f'{x.score} sao',x.count] for x in o.satisfaction.by_score]),
    ]


def metadata(query, user, sla):
    tz = timezone(timedelta(hours=7))
    def dt(x): return x.astimezone(tz).strftime('%d/%m/%Y %H:%M:%S') if x else 'Không giới hạn'
    return [['Lập lúc (UTC+7)',dt(datetime.now(timezone.utc))],['Từ (UTC+7)',dt(query.date_from)],['Đến (UTC+7)',dt(query.date_to)],['Người lập (ID)',user.user_id],['Danh mục (ID)',query.category_id or 'Tất cả'],['Ưu tiên (ID)',query.priority_id or 'Tất cả'],['Phòng ban (ID)',query.department_id or 'Tất cả'],['Người xử lý (ID)',query.assignee_id or 'Theo quyền truy cập'],['SLA không áp dụng (loại trừ)',sla.excluded_not_applicable]]


def excel_report(sections, meta):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    wb=Workbook(); wb.remove(wb.active)
    for name, headers, rows in [('Thông tin',['Thông tin','Giá trị'],meta)]+sections:
        ws=wb.create_sheet(name); ws.append(headers)
        for row in rows:
            ws.append(row)
            for cell in ws[ws.max_row]:
                if isinstance(cell.value,str): cell.data_type='s'
                elif isinstance(cell.value,float): cell.number_format='0.00'
        for cell in ws[1]:
            cell.font=Font(bold=True,color='FFFFFF'); cell.fill=PatternFill('solid',fgColor='2454D5')
        ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
        for i in range(1,len(headers)+1):
            ws.column_dimensions[get_column_letter(i)].width= min(65,max(16,max(len(str(c.value or '')) for c in ws[get_column_letter(i)])+3))
    out=BytesIO(); wb.save(out); return out.getvalue()


def pdf_report(sections, meta):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from xml.sax.saxutils import escape
    candidates=[Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/arial.ttf',Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),Path('/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf')]
    if os.environ.get('HELPDESK_REPORT_FONT'): candidates.insert(0,Path(os.environ['HELPDESK_REPORT_FONT']))
    font=next((p for p in candidates if p.is_file()),None)
    if font is None: raise RuntimeError('Thiếu font Unicode cho PDF; cấu hình HELPDESK_REPORT_FONT.')
    pdfmetrics.registerFont(TTFont('HelpdeskReport',str(font)))
    normal=ParagraphStyle('report',fontName='HelpdeskReport',fontSize=9,leading=13)
    heading=ParagraphStyle('heading',parent=normal,fontSize=14,leading=19,textColor=colors.HexColor('#2454D5'),spaceBefore=14,spaceAfter=7,keepWithNext=True)
    title=ParagraphStyle('title',parent=heading,fontSize=19,leading=25)
    white=ParagraphStyle('white',parent=normal,textColor=colors.white)
    def p(x,style=normal): return Paragraph(escape('—' if x is None else str(round(x,2) if isinstance(x,float) else x)),style)
    out=BytesIO(); doc=SimpleDocTemplate(out,pagesize=A4,rightMargin=40,leftMargin=40,topMargin=40,bottomMargin=45)
    story=[p('BÁO CÁO HELPDESK & SLA',title),Spacer(1,8)]
    for name,headers,rows in [('Thông tin báo cáo',['Thông tin','Giá trị'],meta)]+sections:
        story.append(p(name,heading)); n=len(headers)
        widths=[doc.width*.60,doc.width*.40] if n==2 else [doc.width/n]*n
        data=[[p(x,white) for x in headers]]+[[p(x) for x in row] for row in rows]
        if not rows: data.append([p('Không có dữ liệu')]+[p('')]*(n-1))
        t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT'); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#2454D5')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F1F5F9')]),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7)])); story.append(t)
    def footer(canvas,doc):
        canvas.setFont('HelpdeskReport',9); canvas.drawRightString(A4[0]-40,25,f'Trang {doc.page}')
    doc.build(story,onFirstPage=footer,onLaterPages=footer); return out.getvalue()
