# Hướng dẫn dựng project Altium

Mục tiêu: dựng project trong `Hardware/`, tái sử dụng tối đa reference layout của Nordic (cụm nRF54L15 + DC/DC + thạch anh + matching RF), rồi thêm BME280, antenna, pin, SWD.

## 1. Cấu trúc file

```
Hardware/
  BLE_EnvSensor.PrjPcb
  01_MCU_RF.SchDoc          nRF54L15, decoupling, DC/DC, thạch anh, matching Nordic, matching antenna, antenna
  02_Sensor.SchDoc          BME280 + pull-up I2C + LED
  03_Power_Debug.SchDoc     CR2032, Tag-Connect TC2030 (SWD)
  BLE_EnvSensor.PcbDoc
  Libraries/
    BLE_EnvSensor.SchLib
    BLE_EnvSensor.PcbLib
  BLE_EnvSensor.OutJob
```

Một sheet phẳng cũng được nếu bạn quen; chia 3 sheet giúp report và slide dễ trình bày hơn.

## 2. Thư viện linh kiện

1. Lấy symbol + footprint nRF54L15 từ Nordic: mở `Docs/01_nRF54L15/.../nRF54L15_qgaa_4L_config1.SchDoc` → **Design → Make Schematic Library**; mở `...PcbDoc` → **Design → Make PCB Library**. Lưu (Save As) vào `Hardware/Libraries/`.
2. Các linh kiện thụ động 0201/0402/0603, thạch anh 2012/2016: lấy từ thư viện Nordic vừa tạo (đúng footprint reference).
3. BME280, 2450AT18A100, BS-CR2032-8: dùng **Manufacturer Part Search** (panel trong Altium) hoặc tải từ trang LCSC/EasyEDA, rồi kiểm tra kích thước với datasheet trong `Docs/`.
4. TC2030-NL: vẽ theo `Docs/06_Debug_SWD/TC2030-IDC-NL.pdf` (pad Ø0,991 mm, bước 1,27 mm, 3 lỗ NPTH Ø0,787 mm, không paste).
5. Điền tham số `LCSC`, `MPN`, `Manufacturer` cho từng linh kiện để BOM xuất ra dùng được cho JLCPCB.

## 3. Schematic

1. `01_MCU_RF`: copy toàn bộ schematic Nordic sang, **giữ nguyên designator** (U1, C1–C12, L1–L4, FB1, X1, X2) để bước 4 ghép layout theo designator.
2. Thêm 3 linh kiện matching antenna (C20, L20, C21: series–shunt–series) giữa đầu ra 50 Ω của Nordic và ANT1. Giá trị khởi đầu theo Johanson: 1,0 pF / 2,7 nH / 3,9 nH (ghi chú "tune").
3. Gán chân theo `Design/01_PinAssignment_nRF54L15_QGAA.csv` (I2C: P1.11 = SCL, P1.12 = SDA; LED: P1.10). Chân không dùng đặt No-ERC.
4. Net class `RF_50R` cho các net từ chân ANT đến antenna.
5. Compile project (**Project → Validate**), sửa hết lỗi ERC.

## 4. PCB: tái sử dụng layout Nordic

1. Copy file `nRF54L15_qgaa_4L_config1.PcbDoc` vào `Hardware/`, đổi tên thành `BLE_EnvSensor.PcbDoc`, thêm vào project.
2. **Design → Layer Stack Manager → File → Load Stackup from file** → chọn `Docs/07_Stackup_JLCPCB/jlcpcb_4L_1.6mm_..._JLC04161H-1080.stackupx`.
3. Trong tab **Impedance**: thêm profile Coplanar 50 Ω, Top Layer, ref Inner Layer 1, gap 0,15 mm → W ≈ 0,12 mm (xem `Calc/CPWG_50ohm.md`).
4. **Project → Component Links** → *Add Pairs Matched By Designator* để Altium nhận các linh kiện Nordic trên PCB là linh kiện trong schematic của mình.
5. **Design → Update PCB Document**: Altium thêm BME280, antenna, pin, SWD và cập nhật net; xóa những gì reference có mà mình không dùng.
6. Kiểm tra lại các ghi chú bắt buộc của Nordic (C6 chỉ nối GND tại chân 35 trên TOP, C9 GND trên BOTTOM, chân 35 nối pad giữa).

## 5. Board và rule

| Mục | Giá trị gợi ý |
|---|---|
| Kích thước | 25 × 35 mm, bo góc R1 |
| Antenna | Đặt ở cạnh/góc bo, keep-out không đồng ở **mọi lớp** theo datasheet Johanson |
| Clearance chung | 0,1 mm (JLCPCB 4 lớp cho phép 0,09 mm) |
| Track | Tín hiệu 0,15 mm, nguồn 0,3 mm, `RF_50R` 0,12 mm |
| Via | 0,45/0,25 mm mặc định; 0,3/0,15 mm chỉ gần QFN (kiểm tra bảng năng lực JLCPCB) |
| Polygon GND | Mọi lớp, nối trực tiếp (Direct) cho pad GND gần RF |

Sau đó làm theo `Design/04_Layout_Checklist.md`.

## 6. Output (dùng OutJob)
Gerber RS-274X + NC Drill, BOM (cột LCSC), Pick & Place, PDF schematic, ảnh 3D, báo cáo ERC/DRC → lưu trong `Output/`.

## 7. Git
`.gitignore` đã bỏ qua thư mục `History/`, `Project Outputs for */` và file preview. Commit sau mỗi bước lớn (schematic xong, đặt linh kiện xong, đi dây xong).
