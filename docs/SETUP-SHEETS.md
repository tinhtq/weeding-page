# Cài đặt Google Sheets cho RSVP và sổ lưu bút

1. Vào https://sheets.google.com, tạo một Sheet mới (ví dụ "Đám cưới - RSVP").
2. Menu **Extensions > Apps Script**.
3. Xóa code mặc định, dán toàn bộ nội dung file `docs/apps-script.gs`, bấm **Save**.
4. Bấm **Deploy > New deployment**. Chọn loại **Web app**.
   - Execute as: **Me**
   - Who has access: **Anyone**
5. Bấm **Deploy**, cấp quyền khi Google hỏi (Advanced > Go to project > Allow).
6. Sao chép **Web app URL** (dạng `https://script.google.com/macros/s/.../exec`).
7. Mở `site/config.js`, dán vào:
   ```js
   window.SHEETS_ENDPOINT = 'https://script.google.com/macros/s/XXXX/exec';
   ```
8. Commit và push. Chờ GitHub Pages cập nhật khoảng 1 phút.
9. Thử gửi một RSVP và một lời chúc trên trang. Hai tab `RSVP` và `LoiChuc` sẽ tự được tạo.

Lưu ý:
- Mỗi lần sửa code Apps Script, phải **Deploy > Manage deployments > Edit > New version** thì URL cũ mới nhận code mới.
- URL này công khai. Ai biết URL đều gửi được dữ liệu; code đã giới hạn độ dài và có trường chống spam (honeypot).
- Chỉ tên và lời chúc được trả ra công khai (GET). Dữ liệu RSVP chỉ nằm trong Sheet.
- Khi `SHEETS_ENDPOINT` để trống, form báo "chưa được cấu hình" và sổ lưu bút hiện lời chúc mẫu.
