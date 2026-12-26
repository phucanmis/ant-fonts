# Ant Fonts — font dùng chung cho SAPVN4ALL

Bản tổng hợp v1.0.0 gồm **Ant Sans** cho giao diện/văn bản và **Ant Mono** cho terminal/code. Hỗ trợ tiếng Việt, tiếng Anh, bao gồm bộ cài Windows/Linux/macOS và font WOFF2 nhúng web.

**Repository đích:** https://github.com/phucanmis/ant-fonts (Public).

Sau khi repository có tag v1.0.0 và CDN đã được xác nhận hoạt động, thay CSS cũ bằng:

    @import url('https://cdn.jsdelivr.net/gh/phucanmis/ant-fonts@v1.0.0/sapvn4all.css');

    :root {
        --sapvn-font-ui: "Ant Sans", "Segoe UI", Arial, sans-serif;
        --sapvn-font-heading: "Ant Sans", "Segoe UI", Arial, sans-serif;
        --sapvn-font-code: "Ant Mono", "JetBrains Mono", Consolas, monospace;
    }

File sapvn4all.css đã có sẵn các biến trên, chỉ cần import một dòng. Đây là URL dự kiến; không tuyên bố là live khi chưa publish.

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
