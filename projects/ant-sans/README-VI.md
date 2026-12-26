# Ant Sans 1.1.0

Bộ font mã nguồn mở phát triển từ DM Sans 4.004, bổ sung bộ ký tự tiếng Việt với dấu thanh, dấu mũ, dấu râu, Đ/đ và ký hiệu đồng ₫.

- **Ant Sans**: font giao diện, văn bản, ứng dụng. 10 độ đậm Thin (100) đến ExtraBlack (1000), mỗi độ đậm có chữ đứng và chữ nghiêng.
- **Ant Sans Mono**: dùng cho terminal, SSH, log và code. 4 độ đậm Regular/Medium/SemiBold/Bold, chữ đứng và nghiêng. Mỗi ký tự có độ rộng cố định; I, l, 1, 0, O được phân biệt rõ hơn.

## Cài đặt

Giải nén ZIP, vào `fonts/AntSans` và `fonts/AntSansMono` để cài TTF. Trên Windows, chọn file rồi nhấn chuột phải > Install. Trên macOS, dùng Font Book. Linux có thể chép font vào `~/.local/share/fonts`, sau đó chạy `fc-cache -f`.

Với ứng dụng Electron, web hoặc giao diện tự phát triển: copy thư mục `web`, import `ant-sans.css` và dùng tên family "Ant Sans" cho UI; "Ant Sans Mono" cho terminal.

Mở `web/specimen.html` để xem trực tiếp hai family. `qa/Preview.png` là ảnh render mẫu; `qa/test-results.json` là kết quả kiểm tra.

## Lưu ý

Phiên bản này gồm font static (không phải variable font), giữ optical size 9 pt của DM Sans. Khoảng cách dòng được tăng để đủ chỗ cho dấu tiếng Việt. Mono là bản chuyển thể hình học, chưa phải font lập trình được vẽ thủ công hoàn chỉnh; chỉ tích hợp bộ ký tự box drawing đơn giản, chưa tích hợp Nerd Font hoặc Powerline đầy đủ. Chưa thử nghiệm trực tiếp trên Windows/macOS và các terminal thương mại. Nên xem và kiểm tra trên ứng dụng thực tế trước khi phát hành rộng rãi.

Font phát hành theo SIL Open Font License 1.1, giữ bản quyền gốc DM Sans Project Authors. Có thể sử dụng và nhúng vào ứng dụng thương mại theo điều kiện OFL. Không bán riêng bộ font. Tên Ant Sans chưa được tra cứu bảo hộ thương hiệu.
