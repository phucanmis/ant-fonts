# Ant Fonts — font dùng chung cho SAPVN4ALL

Bản tổng hợp v1.2.1 gồm **Ant Sans** cho giao diện/văn bản và **Ant Mono** cho terminal/code. Hỗ trợ tiếng Việt, tiếng Anh, bao gồm bộ cài Windows/Linux/macOS và font WOFF2 nhúng web.

**Repository đích:** https://github.com/phucanmis/ant-fonts (Public).

Ant Sans 1.200 thu gọn thân chữ theo từng nhóm và độ đậm, đồng thời điều chỉnh vị trí dấu. Bộ font giữ nguyên tên, đường dẫn, chiều cao dòng và độ rộng chữ số. Ant Mono giữ nguyên phiên bản 1.100.

Tag v1.2.0 đã phát hành nhầm với các tệp Ant Sans 1.100 cũ. Hãy dùng v1.2.1. Xem [CHANGELOG.md](CHANGELOG.md).

## Cập nhật website

Dùng dòng import dưới đây để theo các bản phát hành 1.x trên jsDelivr.

    @import url('https://cdn.jsdelivr.net/gh/phucanmis/ant-fonts@1/sapvn4all.css');

File `sapvn4all.css` đã khai báo `--sapvn-font-ui` và `--sapvn-font-heading` cho Ant Sans, `--sapvn-font-code` cho Ant Mono. Có thể giữ nguyên `font-family: "Ant Sans"` hiện tại.

Chỉ cập nhật nhánh main chưa đủ để link `@1` đổi phiên bản. Cần có tag mới và chờ bộ nhớ đệm làm mới. Để cố định một bản, thay `@1` bằng tag đầy đủ `@v1.2.1`.

Máy tính đã cài font cần cập nhật các tệp TTF. Các ứng dụng tự lưu font cần thay tệp trong gói cài đặt.

## Dùng offline / Electron

Copy fonts.css, sapvn4all.css và thư mục web/ vào assets của ứng dụng, giữ nguyên cấu trúc. Dùng CSS local để không phụ thuộc Internet.

## Kiểm tra và publish

1. Đọc PUBLISH-INSTRUCTIONS.md.
2. Dùng CLAUDE-PUBLISH-PROMPT.md giao cho Claude Code.
3. Chạy python -m pip install -r requirements.txt và python scripts/verify_fonts.py.
4. Chạy kiểm tra trình duyệt bằng Playwright và Fontspector theo README.
5. Publish đúng repo, tag version, kiểm tra CDN thực tế rồi mới thay CSS trong các dịch vụ.

TTF: 38 file (20 Ant Sans, 16 Ant Mono static, 2 Ant Mono variable).
WOFF2: 22 file (20 Ant Sans static, 2 Ant Mono variable).

Cả hai font đều theo SIL OFL 1.1. Giữ nguyên thông báo bản quyền gốc. Bản Mono cũ (Ant Sans Mono) không được đưa vào bộ phân phối hiện tại.
