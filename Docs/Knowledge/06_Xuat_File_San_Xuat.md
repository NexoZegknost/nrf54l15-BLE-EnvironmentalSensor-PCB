# Chương 06. Xuất file sản xuất (Gerber, Drill, BOM, CPL)

## 6.1. Nhà sản xuất cần những file gì

| File | Dùng cho | Nội dung |
|---|---|---|
| **Gerber** (RS-274X) | Làm mạch in | Mỗi lớp một file: đồng, solder mask, silkscreen, paste, outline |
| **NC Drill** (Excellon) | Khoan lỗ | Vị trí và kích thước lỗ (mạ / không mạ) |
| **BOM** (Bill of Materials) | Lắp ráp | Danh sách linh kiện, số lượng, mã LCSC |
| **CPL / Pick & Place** | Lắp ráp | Tọa độ tâm, góc xoay, mặt (Top/Bottom) của từng linh kiện |

Với bài nộp môn học, thêm: **PDF schematic**, **PDF bản vẽ lắp ráp**, **ảnh 3D**, **báo cáo ERC/DRC**.

**Vì sao Gerber mà không gửi file Altium:** Gerber là định dạng trung lập, mọi nhà sản xuất đọc được, và "đóng băng" thiết kế: thứ bạn kiểm tra trên trình xem Gerber chính là thứ được sản xuất.

## 6.2. Cách tốt nhất: dùng OutJob

**OutJob** (Output Job File) là "công thức xuất file" lưu trong project. Cấu hình một lần, sau mỗi lần sửa thiết kế chỉ cần bấm một nút là xuất lại đủ bộ, không quên file nào.

1. **File → New → Output Job File**, lưu `Hardware/BLE_EnvSensor.OutJob`.
2. Trong OutJob, thêm các mục:
   - **Fabrication Outputs:** Gerber Files, NC Drill Files.
   - **Assembly Outputs:** Generates pick and place files, Assembly Drawings.
   - **Report Outputs:** Bill of Materials, Design Rules Check, Electrical Rules Check.
   - **Documentation Outputs:** Schematic Prints, PCB 3D Print (ảnh 3D).
3. Mỗi mục: chuột phải → **Configure** theo các mục dưới.
4. Bên phải, **Output Containers**: thêm một **Folder Structure** trỏ đến `Output/`, và một **PDF** cho tài liệu.
5. Bấm **Generate Content** cho từng container.

## 6.3. Gerber

**Cấu hình** (theo hướng dẫn Altium của JLCPCB; kiểm tra lại trang help của JLCPCB khi đặt hàng):

| Tab | Thiết lập |
|---|---|
| General | Units: **Inches**, Format: **2:5** |
| Layers | **Plot Layers → Used On**; tích thêm lớp Mechanical chứa outline (Mechanical 1) |
| Drill Drawing | Không cần cho JLCPCB |
| Apertures | **Embedded apertures (RS274X)** |
| Advanced | Film size đủ lớn, Leading/Trailing zeroes: **Suppress leading zeroes**, Position on film: **Reference to relative origin** |

Các file sinh ra (đuôi file của Altium):

| Đuôi | Lớp |
|---|---|
| `.GTL` / `.GBL` | Đồng TOP / BOTTOM |
| `.G1` / `.G2` | Đồng Inner 1 / Inner 2 |
| `.GTS` / `.GBS` | Solder mask TOP / BOTTOM |
| `.GTO` / `.GBO` | Silkscreen TOP / BOTTOM |
| `.GTP` / `.GBP` | Paste TOP / BOTTOM (cho stencil) |
| `.GM1` | Mechanical 1 (outline) |

## 6.4. NC Drill

| Thiết lập | Giá trị |
|---|---|
| Units / Format | Inches, 2:5 (cùng với Gerber) |
| Leading/Trailing zeroes | Suppress leading zeroes |
| Coordinate Positions | Reference to relative origin (cùng gốc với Gerber) |
| Tùy chọn | **Generate separate NC Drill files for plated & non-plated holes** (lỗ định vị TC2030 là lỗ không mạ) |

Đuôi file: `.TXT` (Excellon), có thể có `-Plated.TXT` và `-NonPlated.TXT`.

## 6.5. BOM cho JLCPCB

JLCPCB cần các cột: **Comment** (giá trị), **Designator**, **Footprint**, **LCSC Part #** (hoặc "JLCPCB Part #").

1. Mục **Bill of Materials** → Configure.
2. Trong **Columns**: bật `Comment`, `Designator`, `Footprint`, `LCSC` (tham số đã điền ở schematic), `Quantity`.
3. Gom nhóm theo `Comment` + `Footprint` (Altium tự gộp các linh kiện giống nhau thành một dòng).
4. Loại J1 (DNP): dùng Variant "Not Fitted" hoặc lọc tham số `DNP`.
5. File Format: **CSV** hoặc **Excel**.
6. Đổi tên cột trong file xuất (nếu cần) cho khớp mẫu BOM của JLCPCB.

## 6.6. Pick & Place (CPL)

1. Mục **Generates pick and place files** → Configure.
2. Units: **Metric**. Format: **CSV**.
3. Cột cần có: `Designator`, `Center-X(mm)`, `Center-Y(mm)`, `Layer`, `Rotation`.
4. JLCPCB đọc được file CPL của Altium. Nếu trang báo giá báo lỗi cột, đổi tiêu đề thành `Designator`, `Mid X`, `Mid Y`, `Layer`, `Rotation`.
5. Gốc tọa độ: dùng cùng gốc với Gerber (relative origin).

**Lỗi góc xoay hay gặp:** mỗi thư viện footprint có quy ước góc 0° riêng, khác quy ước của JLCPCB. Sau khi tải BOM và CPL lên, JLCPCB hiển thị **ảnh xem trước vị trí linh kiện**. Kiểm tra từng linh kiện có cực tính hoặc hướng (U1, U2, X2, D1, ANT1, BT1): chấm chân 1 trên ảnh phải trùng chấm chân 1 trên silkscreen. Linh kiện nào lệch thì xoay trên trang JLCPCB (hoặc sửa cột Rotation) và ghi lại để lần sau sửa trong file.

## 6.7. Kiểm tra trước khi đặt hàng

1. Nén thư mục Gerber + Drill thành một file `.zip`.
2. Mở bằng trình xem Gerber độc lập (ví dụ trình xem trên trang JLCPCB khi tải lên, hoặc **Altium CAMtastic: File → Import → Gerber**, hoặc gerbv/KiCad GerbView). Kiểm tra:
   - [ ] Đủ 4 lớp đồng, đúng thứ tự, Inner 1 là GND liền mạch.
   - [ ] Outline đóng kín, kích thước 25 × 35 mm.
   - [ ] Vùng anten không có đồng ở **mọi** lớp.
   - [ ] Lỗ khoan đúng vị trí, có lỗ không mạ của TC2030.
   - [ ] Solder mask mở đúng ở pad, pad TC2030 **không có paste**.
   - [ ] Silkscreen không đè lên pad.
3. Tải lên JLCPCB, chọn:
   - Layers: **4**, Thickness: **1,6 mm**, Outer copper **1 oz**, Inner copper **0,5 oz**.
   - **Impedance Control: Yes**, stack-up **JLC04161H-1080**.
   - Surface finish: ENIG (bề mặt phẳng, tốt cho QFN và LGA của BME280) hoặc HASL không chì (rẻ hơn, kém phẳng hơn). Khuyên ENIG cho QFN52 bước 0,4 mm và linh kiện 0201.
   - Via covering: **Tented** (phủ mask lên via) hoặc theo mặc định; via trong pad giữa U1 nên **Epoxy filled & capped** nếu có tùy chọn, tránh thiếc chảy xuống via làm hở mối hàn (đối chiếu với ghi chú reference Nordic).
4. Lưu ảnh chụp trang báo giá (thông số đã chọn) vào báo cáo.

## 6.8. Lưu vào repo

```
Output/
  01_Gerber/          *.GTL, *.G1, ..., *.TXT, BLE_EnvSensor_Gerber.zip
  02_Assembly/        BLE_EnvSensor_BOM.csv, BLE_EnvSensor_CPL.csv, Assembly.pdf
  03_ERC_DRC_Reports/ ERC.html, DRC.html
  04_Docs/            Schematic.pdf, 3D.png
```

Commit với thông điệp rõ ràng, ví dụ `Add v1.0 manufacturing outputs`.
