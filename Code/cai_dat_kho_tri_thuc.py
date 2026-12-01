# -*- coding: utf-8 -*-
import asyncio, sys, os
from pathlib import Path
ROOT=Path.cwd()
if not (ROOT/'app/models/knowledge.py').is_file():
    raise SystemExit('Hay chay script trong thu muc Code cua du an.')
sys.path.insert(0,str(ROOT))
from sqlalchemy import text
from app.database.session import AsyncSessionLocal, engine

# Each record contains category, title, symptom/cause, specific troubleshooting.
DATA='''Phần cứng|Máy tính không lên nguồn|Nguồn điện hoặc bộ sạc không hoạt động.|Kiểm tra ổ điện; kiểm tra dây nguồn và bộ sạc; ngắt thiết bị ngoại vi rồi thử bật lại.
Phần cứng|Màn hình không hiển thị|Cáp tín hiệu lỏng hoặc chọn sai đầu vào.|Kiểm tra nguồn màn hình; chọn đúng HDMI/DP; thử cáp khác tương thích.
Phần cứng|Máy tính quá nóng|Khe thông gió bị che hoặc tải cao.|Đặt máy trên mặt phẳng thoáng; đóng ứng dụng nặng; tắt máy nếu quá nóng.
Phần cứng|Bàn phím không hoạt động|Kết nối USB hoặc pin có vấn đề.|Cắm lại bàn phím; thử cổng USB khác; kiểm tra pin nếu dùng không dây.
Phần cứng|Chuột không di chuyển|Cảm biến bẩn hoặc mất kết nối.|Lau cảm biến; thử mặt phẳng khác; kiểm tra pin và đầu thu USB.
Phần cứng|Máy in không in|Máy in ngoại tuyến hoặc hàng đợi bị kẹt.|Kiểm tra nguồn và giấy; chọn đúng máy in; kiểm tra hàng đợi in.
Phần cứng|Máy in kẹt giấy|Giấy lệch hoặc không phù hợp.|Tắt máy theo hướng dẫn hãng; lấy giấy theo chiều quy định; nạp lại giấy đúng khổ.
Phần cứng|Bản in bị mờ|Mực sắp hết hoặc chế độ tiết kiệm mực.|Kiểm tra mức mực; kiểm tra chế độ in; in trang thử.
Phần cứng|Webcam không hoạt động|Nắp che hoặc quyền camera bị tắt.|Mở nắp che; chọn đúng camera; kiểm tra quyền camera của ứng dụng.
Phần cứng|Micro không thu âm|Chọn sai thiết bị hoặc micro bị tắt.|Kiểm tra nút mute; chọn đúng đầu vào; thử ghi âm.
Phần cứng|Loa không phát âm thanh|Sai thiết bị đầu ra hoặc âm lượng bằng không.|Kiểm tra âm lượng; chọn đúng loa; thử tai nghe.
Phần cứng|USB không nhận|Cổng hoặc thiết bị lưu trữ có lỗi.|Thử cổng khác; kiểm tra Disk Management; không format nếu còn dữ liệu.
Phần cứng|Laptop không sạc pin|Bộ sạc không tương thích hoặc pin lỗi.|Kiểm tra công suất bộ sạc; thử ổ điện khác; ngừng sử dụng nếu pin phồng.
Phần cứng|Máy chiếu không nhận tín hiệu|Sai đầu vào hoặc chế độ trình chiếu.|Chọn đúng nguồn; kiểm tra cáp; dùng Windows+P chọn Duplicate.
Phần cứng|Máy tính chạy chậm|Thiếu RAM hoặc ổ đĩa quá tải.|Mở Task Manager; kiểm tra CPU/RAM/disk; đóng ứng dụng không cần thiết.
Mạng|Đứt dây cáp mạng LAN|Dây mạng hỏng gây mất kết nối.|Kiểm tra đèn cổng LAN; thử dây tốt; báo kỹ thuật nếu dây âm tường bị hỏng.
Mạng|Không kết nối được Wi-Fi|Sai mật khẩu hoặc tín hiệu yếu.|Kiểm tra chế độ máy bay; chọn đúng SSID; thử kết nối lại.
Mạng|Wi-Fi kết nối nhưng không có Internet|Mạng thượng nguồn hoặc DNS gặp lỗi.|Thử trang khác; kiểm tra thiết bị khác cùng mạng; báo thời điểm lỗi.
Mạng|Mạng Internet chậm|Tải lớn hoặc tín hiệu yếu.|Dừng tải không cần thiết; thử gần điểm phát; đo tốc độ và ghi kết quả.
Mạng|Mất kết nối mạng nội bộ|Cáp, IP hoặc thiết bị mạng gặp lỗi.|Kiểm tra cáp; chạy ipconfig; thử truy cập tài nguyên nội bộ khác.
Mạng|Không truy cập được VPN|Sai cấu hình hoặc phiên xác thực hết hạn.|Kiểm tra Internet; xác nhận cấu hình do đơn vị cấp; đăng nhập lại.
Mạng|Lỗi DNS khi truy cập website|Không phân giải được tên miền.|Thử website khác; chạy nslookup tên miền; gửi kết quả cho kỹ thuật.
Mạng|Xung đột địa chỉ IP|Hai thiết bị dùng cùng IP.|Ghi lại cảnh báo; kiểm tra cấu hình IP; liên hệ quản trị mạng, không tự đặt IP tĩnh.
Mạng|Wi-Fi thường xuyên ngắt kết nối|Tín hiệu yếu hoặc driver lỗi.|Thử vị trí khác; kiểm tra thiết bị khác; ghi lại thời điểm mất mạng.
Mạng|Không truy cập được máy chủ nội bộ|Thiếu kết nối VPN hoặc máy chủ gián đoạn.|Kiểm tra mạng nội bộ; xác nhận địa chỉ máy chủ; hỏi đồng nghiệp có cùng lỗi không.
Mạng|Không kết nối được mạng phòng học|Có thể sai mạng hoặc điểm phát gặp lỗi.|Xác nhận SSID chính thức; thử thiết bị khác; ghi số phòng và thời điểm.
Mạng|Trang web tải không hoàn chỉnh|Kết nối gián đoạn hoặc cache lỗi.|Tải lại trang; thử cửa sổ riêng tư; kiểm tra mạng khác nếu được phép.
Mạng|Không truy cập được thư mục chia sẻ|Thiếu quyền hoặc sai đường dẫn.|Kiểm tra đường dẫn; kết nối mạng nội bộ; yêu cầu cấp quyền nếu cần.
Mạng|Lỗi chứng chỉ HTTPS|Giờ hệ thống sai hoặc chứng chỉ không hợp lệ.|Kiểm tra ngày giờ; xác nhận tên miền; không bỏ qua cảnh báo chứng chỉ.
Mạng|Họp trực tuyến bị giật|Băng thông hoặc độ trễ không ổn định.|Tắt tải nền; giảm chất lượng video; thử kết nối có dây.
Tài khoản|Quên mật khẩu Helpdesk|Không nhớ mật khẩu đăng nhập.|Chọn Quên mật khẩu; nhập email đã đăng ký; làm theo hướng dẫn OTP.
Tài khoản|Không nhận được email OTP|Email sai hoặc thư bị lọc.|Kiểm tra email đã đăng ký; kiểm tra Spam; yêu cầu lại mã khi được phép.
Tài khoản|OTP không hợp lệ|Mã sai hoặc hết hạn.|Dùng mã mới nhất; nhập đúng ký tự; yêu cầu mã mới nếu hết hạn.
Tài khoản|Đổi mật khẩu lần đầu|Tài khoản mới yêu cầu đổi mật khẩu.|Đăng nhập bằng thông tin được cấp; đặt mật khẩu mới theo yêu cầu; không chia sẻ mật khẩu.
Tài khoản|Đổi mật khẩu trong hồ sơ|Cần cập nhật mật khẩu đang sử dụng.|Mở hồ sơ; chọn đổi mật khẩu; nhập thông tin theo biểu mẫu.
Tài khoản|Tài khoản bị khóa|Tài khoản có thể bị vô hiệu hóa.|Kiểm tra email đăng nhập; liên hệ Admin để xác minh trạng thái; không tạo tài khoản thay thế trái phép.
Tài khoản|Không có quyền truy cập chức năng|Vai trò hiện tại không có quyền tương ứng.|Kiểm tra vai trò; ghi tên chức năng; gửi yêu cầu cấp quyền có lý do.
Tài khoản|Phiên đăng nhập hết hạn|Token hoặc phiên không còn hiệu lực.|Lưu nội dung đang soạn nếu có thể; đăng nhập lại; thử thao tác lại.
Tài khoản|Nghi ngờ tài khoản bị chiếm dụng|Có đăng nhập hoặc hoạt động bất thường.|Đổi mật khẩu từ thiết bị tin cậy; báo quản trị viên; không xóa minh chứng.
Tài khoản|Nhận email giả mạo yêu cầu mật khẩu|Có dấu hiệu phishing.|Không nhấn liên kết; xác minh người gửi qua kênh chính thức; báo bộ phận CNTT.
Phần mềm|Ứng dụng bị treo|Ứng dụng không phản hồi do lỗi hoặc thiếu tài nguyên.|Chờ ngắn; lưu dữ liệu nếu có thể; đóng ứng dụng bị treo và mở lại.
Phần mềm|Không mở được file Word|File hỏng hoặc ứng dụng không tương thích.|Tạo bản sao file; thử Open and Repair; kiểm tra định dạng file.
Phần mềm|Excel mở file lỗi|File hỏng hoặc liên kết ngoài không khả dụng.|Tạo bản sao; thử mở Excel trước; không bật macro không rõ nguồn.
Phần mềm|Không mở được PDF|Trình đọc PDF hoặc file gặp lỗi.|Thử trình đọc khác; tải lại từ nguồn tin cậy; kiểm tra kích thước file.
Phần mềm|Trình duyệt hiển thị giao diện cũ|Cache chứa tài nguyên phiên bản cũ.|Nhấn Ctrl+F5; thử cửa sổ riêng tư; kiểm tra lại phiên bản hệ thống.
Phần mềm|Không tải được tệp đính kèm|Tệp quá lớn hoặc định dạng không hỗ trợ.|Kiểm tra giới hạn hiển thị; thử tệp nhỏ hợp lệ; ghi thông báo lỗi.
Phần mềm|Ổ đĩa gần đầy|Tệp tạm hoặc dữ liệu chiếm dung lượng.|Kiểm tra Storage; xóa tệp cá nhân không cần; không xóa thư mục hệ thống.
Phần mềm|Windows Update gặp lỗi|Thiếu dung lượng hoặc kết nối gián đoạn.|Kiểm tra dung lượng và mạng; ghi mã lỗi; liên hệ kỹ thuật nếu lặp lại.
Phần mềm|Không gửi được email|Sai địa chỉ hoặc dịch vụ gián đoạn.|Kiểm tra người nhận; kiểm tra Outbox; thử gửi thư nhỏ không đính kèm.
Phần mềm|Không đồng bộ được OneDrive|Phiên đăng nhập hoặc dung lượng có vấn đề.|Kiểm tra biểu tượng đồng bộ; kiểm tra dung lượng; không xóa bản gốc chưa đồng bộ.
Phần mềm|Không vào được lớp học trực tuyến|Sai tài khoản hoặc liên kết hết hiệu lực.|Kiểm tra tài khoản trường; xác nhận liên kết với giảng viên; thử trình duyệt khác.
Phần mềm|Không truy cập được tài nguyên thư viện|Thiếu quyền hoặc yêu cầu mạng trường.|Kiểm tra hướng dẫn chính thức của thư viện; xác nhận tài khoản; ghi tên tài nguyên lỗi.
Phần mềm|Không tìm thấy thông tin trên cổng đào tạo|Bộ lọc hoặc dữ liệu chưa cập nhật.|Kiểm tra học kỳ và bộ lọc; tải lại trang; liên hệ đơn vị phụ trách.
Phần mềm|Tạo ticket hỗ trợ hiệu quả|Thiếu mô tả khiến việc phân loại khó khăn.|Nhập tiêu đề cụ thể; mô tả lỗi và thời điểm; đính kèm minh chứng đã che dữ liệu nhạy cảm.
Phần mềm|Sử dụng HELI gợi ý phân loại|Cần xác định danh mục và mức ưu tiên.|Nhập tiêu đề và mô tả; chọn HELI gợi ý phân loại; kiểm tra rồi áp dụng nếu phù hợp.
Phần mềm|Theo dõi trạng thái ticket|Cần biết tiến độ yêu cầu đã gửi.|Mở danh sách ticket của mình; chọn ticket; xem trạng thái và lịch sử trao đổi.
Phần mềm|Bổ sung thông tin cho ticket|Người xử lý cần thêm dữ liệu.|Mở ticket đang chờ bổ sung; đọc yêu cầu; gửi thông tin và minh chứng phù hợp.
Phần mềm|Mở lại ticket chưa được giải quyết|Kết quả xử lý chưa đáp ứng nhu cầu.|Mở ticket đã xử lý; chọn mở lại nếu được phép; mô tả vấn đề còn tồn tại.
Phần mềm|Hiểu cảnh báo SLA|Ticket có nguy cơ trễ hoặc đã quá hạn.|Kiểm tra loại SLA và hạn hiệu lực; ưu tiên xử lý theo quy định; báo Admin nếu cần.
Phần mềm|Đánh giá kết quả hỗ trợ|Cần phản hồi chất lượng xử lý.|Mở ticket đủ điều kiện đánh giá; chọn mức hài lòng; ghi nhận xét cụ thể.
'''
ARTICLES=[line.split('|') for line in DATA.strip().splitlines()]
async def main():
    async with AsyncSessionLocal() as s:
        async with s.begin():
            admins=(await s.execute(text("SELECT u.user_id,u.email FROM users u JOIN user_roles ur ON ur.user_id=u.user_id JOIN roles r ON r.role_id=ur.role_id WHERE u.is_active AND r.is_active AND r.role_code='ADMIN' ORDER BY u.user_id"))).all()
            if not admins: raise RuntimeError('Khong co Admin dang hoat dong.')
            for i,a in enumerate(admins,1): print(i,a.email)
            n=int(input('Chon Admin tac gia (so): '))
            if not 1<=n<=len(admins): raise ValueError('Lua chon khong hop le')
            cats=dict((name,id) for id,name in (await s.execute(text('SELECT category_id,category_name FROM categories WHERE is_active'))).all())
            existing={v.strip().casefold() for v in (await s.execute(text('SELECT title FROM knowledge_articles'))).scalars()}
            added=skipped=0
            for cat,title,cause,steps in ARTICLES:
                if title.casefold() in existing: skipped+=1; continue
                content='DẤU HIỆU / NGUYÊN NHÂN\n'+cause+'\n\nHƯỚNG DẪN XỬ LÝ\n'+'\n'.join(f'{i}. {step.strip().rstrip(".")}.' for i,step in enumerate(steps.split(';'),1))+'\n\nKHI CẦN HỖ TRỢ\nNếu lỗi vẫn tiếp diễn, tạo ticket kèm thông báo lỗi, thời điểm và các bước đã thử. Không gửi mật khẩu hoặc OTP.'
                await s.execute(text('INSERT INTO knowledge_articles (title,content,category_id,author_id,status,views) VALUES (:title,:content,:cat,:author,\'PUBLISHED\',0)'),dict(title=title,content=content,cat=cats.get(cat),author=admins[n-1].user_id))
                existing.add(title.casefold()); added+=1
            print(f'Se them {added} bai, bo qua {skipped} bai trung tieu de.')
            if input('Xac nhan ghi database (y/N): ').strip().lower()!='y': raise RuntimeError('Da huy; khong ghi du lieu.')
        print(f'SUCCESS: {added} bai da xuat ban.')
if __name__=='__main__':
    async def run():
        try: await main()
        finally: await engine.dispose()
    try: asyncio.run(run())
    except Exception as e: print('ERROR:',type(e).__name__,str(e)); sys.exit(1)
