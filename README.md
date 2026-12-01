# Thiệp cưới Tinh & Partner

Trang tĩnh (HTML/CSS/JS), chạy được trên GitHub Pages. Địa chỉ: https://tinhtq.github.io/weeding-page/

## Bật GitHub Pages (CI/CD)
1. Một lần duy nhất: repo **Settings > Pages > Build and deployment > Source = GitHub Actions**.
2. Merge nhánh `pages-setup` vào `main`. Workflow `.github/workflows/pages.yml` tự chạy khi push vào `main` (hoặc chạy tay ở tab Actions > Run workflow).
3. Workflow kiểm tra mọi `href`/`src` nội bộ (`scripts/check_links.py`), rồi chỉ đẩy các file của trang web lên Pages (không gồm `docs/`, README, `.github`, `legacy-server/`).
4. Sau khoảng 1 phút, trang chạy tại https://tinhtq.github.io/weeding-page/

## Cấu hình Google Sheets (RSVP, lưu bút)
Làm theo `docs/SETUP-SHEETS.md`, rồi dán URL vào `config.js` (`SHEETS_ENDPOINT`). Khi để trống, form báo "chưa được cấu hình".

## Việc còn phải điền
- Tên cô dâu, chú rể (hiện là "Tinh & Partner"), ngày giờ, địa điểm (đang là `[Thứ Bảy, 15.05.2027]`, `[Thành phố]`).
- Bản đồ và link chỉ đường (đang trỏ Hanoi mẫu), số tài khoản và QR mừng cưới (`img/qr1.svg`, `img/qr2.svg` là mẫu).
- Ảnh thật thay ảnh mẫu trong `img/` (xem `CREDITS.md`), file lịch `wedding.ics`.
- `og:image` và `og:url` trong `index.html` đã trỏ tới `https://tinhtq.github.io/weeding-page/`. Nếu đổi tên repo hoặc dùng tên miền riêng, sửa lại hai dòng này.
- Mọi đường dẫn đều tương đối nên chạy được dưới `/weeding-page/`.

## Chạy thử trên máy
```
python3 -m http.server 8090 --bind 127.0.0.1
```
rồi mở http://127.0.0.1:8090/

`legacy-server/` là server Python cũ (không dùng cho GitHub Pages, chỉ để tham khảo).
