# Ant Mono 1.1.0

Ant Mono là font monospace dành cho lập trình, SSH, terminal và log; được chuyển thể độc lập từ JetBrains Mono 2.211 theo SIL Open Font License 1.1. Đây là bản thay thế được thiết kế mới cho Ant Sans Mono trước đây; hãy dùng Ant Sans cho UI và Ant Mono cho code.

## Đặc điểm thiết kế

- Giữ nguyên cấu trúc chữ, x-height, độ rộng ô 600/1000 em và khoảng cách dòng của JetBrains Mono. Dấu tổ hợp không chiếm ô; ba ký hiệu mũi tên dài vốn có của nguồn giữ độ rộng hai ô.
- Làm mềm đầu nét và góc nhọn bằng đường cong quadratic. Tùy theo weight, bán kính bo tại các master được giới hạn 15–43 font units và theo chiều dài cạnh để không làm biến dạng chữ.
- Tinh chỉnh độ tròn của O/o và một số glyph tương ứng, làm tròn các dấu câu/dấu chấm tiếng Việt. Giữ dấu chấm của số 0; dạng gạch chéo tùy chọn của JetBrains Mono vẫn có trong OpenType feature zero.
- Giữ nguyên bộ Unicode, đặc biệt là tiếng Việt, 128 ký tự box drawing, 32 block elements, bảy Powerline glyph có sẵn, contextual programming ligatures và các tính năng OpenType gốc.
- Không nhập glyph từ DM Sans vào Ant Mono để tránh phá vỡ cấu trúc monospace. Cảm hứng DM Sans được thực hiện bằng các góc mềm và tinh chỉnh nét tròn.

## Bộ cài

- `fonts/static/`: 16 file TTF, 8 weights (100–800), mỗi weight có Regular/upright và Italic.
- `fonts/variable/`: 2 file TTF variable (Roman và Italic), trục wght 100–800.
- `web/`: WOFF2 cho static và variable, file CSS và trang thử chữ offline.
- `source/`: script xây dựng, kiểm tra, tạo specimen, TTF nguồn và giấy phép gốc.
- `qa/`: báo cáo kiểm thử, mẫu hình, checksum.

Cài static **hoặc** variable, không cài đồng thời tất cả hai bộ để tránh trùng family. Tên font trong hệ điều hành: **Ant Mono**. Cỡ chữ đề xuất terminal: 13–15 pt; weight 400 hoặc 500. Nếu terminal không hiện font ngay, khởi động lại ứng dụng. Fontconfig upstream báo spacing 90 (dual-width) do ba mũi tên dài có advance 1200; Ant Mono cố ý giữ nguyên đặc tính này.

VS Code:
```json
{
  "editor.fontFamily": "'Ant Mono', 'JetBrains Mono', monospace",
  "editor.fontLigatures": true,
  "editor.fontSize": 14,
  "terminal.integrated.fontFamily": "'Ant Mono'",
  "terminal.integrated.fontSize": 14
}
```

Web/Electron: import `web/ant-mono.css`, sử dụng `font-family: "Ant Mono", monospace`. CSS mặc định tải bản variable; muốn hiệu ứng ligatures, bật feature `calt` tại nơi cần. Với terminal ưu tiên tương thích lưới ký tự, có thể tắt ligatures bằng `font-variant-ligatures: none` hoặc cấu hình riêng của terminal.

Mở `web/specimen.html` để kiểm tra tại chỗ, đổi weight (100–800), italic, bật/tắt ligatures và nhập nội dung tiếng Việt.

## Giấy phép và ghi công

Copyright 2020 The JetBrains Mono Project Authors (https://github.com/JetBrains/JetBrainsMono).
JetBrains Mono do Philipp Nurullin, Konstantin Bulenkov và JetBrains phát triển. Ant Mono là một bản chuyển thể độc lập, không phải sản phẩm chính thức của JetBrains. Giữ nguyên thông báo bản quyền và toàn văn OFL 1.1 trong OFL.txt. Có thể nhúng/phân phối font trong phần mềm theo OFL; không được bán riêng font.

Nguồn: https://github.com/google/fonts/tree/main/ofl/jetbrainsmono và https://github.com/JetBrains/JetBrainsMono.

## Giới hạn

Đây là release đầu tiên của Ant Mono, tinh chỉnh có kiểm soát dựa trên geometry nguồn, chưa phải font vẽ lại thủ công từng glyph. Giữ chính xác source advance và các ký tự đường nối terminal. Chưa kiểm thử trên Windows/macOS, Windows Terminal, Universal Tool hay các terminal cụ thể; cần test thực tế trước khi đưa vào release production. Chưa tra cứu quyền thương hiệu đối với tên Ant Mono. Bản này không bổ sung Nerd Font đầy đủ (chỉ giữ Powerline và các ký hiệu có trong font nguồn).

## Build

Từ thư mục release:
```sh
python -m pip install -r source/requirements.txt
python source/build.py
python source/verify.py
```

Phiên bản 1.1.0 · 2026-12-26
