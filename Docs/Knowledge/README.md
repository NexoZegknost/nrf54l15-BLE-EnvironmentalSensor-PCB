# Tài liệu kiến thức dự án: Module cảm biến môi trường BLE nRF54L15

Bộ tài liệu này giải thích **toàn bộ dự án từ đầu đến cuối**: hệ thống làm gì, vì sao chọn từng linh kiện, nguyên lý của từng khối mạch, lý thuyết RF cần biết, và **các bước thao tác cụ thể trong Altium Designer** để đi từ schematic đến file Gerber gửi JLCPCB.

Mục tiêu là để bạn (1) tự làm được từng bước mà không phải đoán, (2) hiểu lý do đằng sau mỗi quyết định để trả lời được câu hỏi của giảng viên, và (3) có sẵn nội dung để viết báo cáo và làm slide.

## Cách đọc

Đọc theo thứ tự. Mỗi chương mở đầu bằng phần **"Bạn cần hiểu"** (lý thuyết, lý do) và kết thúc bằng phần **"Các bước thực hiện"** (thao tác cụ thể) hoặc **"Kiểm tra"**.

| # | Chương | Nội dung chính |
|---|---|---|
| 01 | [Tổng quan hệ thống](01_TongQuan_HeThong.md) | Bài toán, sơ đồ khối, luồng hoạt động, ngân sách năng lượng và thời lượng pin |
| 02 | [Linh kiện và lý do chọn](02_LinhKien_LyDoChon.md) | Từng linh kiện trong BOM: chức năng, thông số quan trọng, vì sao chọn, phương án thay thế |
| 03 | [Thiết kế schematic từng khối](03_Schematic_TungKhoi.md) | Nguồn + DC/DC, decoupling, thạch anh, RF, I²C + BME280, SWD, LED; các bước vẽ trong Altium |
| 04 | [Stack-up, đường 50 Ω và antenna](04_Stackup_RF_Antenna.md) | Stack-up 4 lớp JLC04161H-1080, lý thuyết trở kháng và CPWG, mạng matching, keep-out antenna |
| 05 | [Layout PCB từng bước](05_Layout_TungBuoc.md) | Dựng board, nạp stack-up, luật thiết kế, đặt linh kiện, đi dây RF/nguồn/tín hiệu, đổ đồng, via stitching |
| 06 | [Xuất file sản xuất](06_Xuat_File_San_Xuat.md) | Gerber, Drill, BOM, Pick & Place (CPL) cho JLCPCB, OutJob, kiểm tra trước khi đặt |
| 07 | [Kiểm tra, lỗi thường gặp, hỏi đáp](07_KiemTra_LoiThuongGap_HoiDap.md) | Checklist review, lỗi hay gặp và cách sửa, câu hỏi bảo vệ thường gặp |
| 08 | [Thuật ngữ](08_ThuatNgu.md) | Giải thích các thuật ngữ và viết tắt |

## Liên kết với các file khác trong repo

| File | Vai trò |
|---|---|
| `Design/01_PinAssignment_nRF54L15_QGAA.csv` | Bảng gán chân 53 chân của nRF54L15-QGAA |
| `Design/02_BOM_draft.csv` | BOM nháp (mã linh kiện, footprint, LCSC) |
| `Design/03_DesignDecisions.md` | Tóm tắt các quyết định thiết kế (bản ngắn của chương 02–04) |
| `Design/04_Layout_Checklist.md` | Checklist layout ngắn gọn (bản ngắn của chương 05) |
| `Calc/CPWG_50ohm.md` | **Kết quả tính** chiều rộng/khe đường CPWG 50 Ω. Tài liệu này chỉ giải thích lý thuyết, số liệu W/G lấy từ file đó |
| `Docs/01_nRF54L15/Reference_Layout_QFN52/` | Reference layout chính thức của Nordic (Altium), nền tảng của cụm RF |

> **Quy ước:** Số chương/mục trong datasheet được ghi kèm để bạn tra lại. Những chỗ ghi **"(cần kiểm tra)"** là giá trị ước lượng hoặc phụ thuộc phiên bản phần mềm/năng lực nhà sản xuất tại thời điểm đặt hàng; hãy đối chiếu lại trước khi dùng.

## Lộ trình đến hạn 12/12/2026

| Ngày | Việc | Chương liên quan |
|---|---|---|
| 4–5/12 | Đọc chương 01–04, tạo project Altium, tạo thư viện | 01, 02, 03 |
| 6–8/12 | Vẽ schematic, ERC sạch, review | 03, 07 |
| 8–10/12 | Layout, DRC sạch, review RF | 04, 05, 07 |
| 10/12 | Xuất Gerber/BOM/CPL, kiểm tra trên trình xem Gerber và trang báo giá JLCPCB | 06 |
| 10–11/12 | Báo cáo và slide (dùng lại nội dung các chương) | tất cả |
