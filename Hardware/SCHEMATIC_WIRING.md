# Bảng nối dây schematic BLE_EnvSensor (vẽ tay trên Altium 21)

Tài liệu này là "bản vẽ bằng chữ": làm theo từng bước là ra schematic hoàn chỉnh cho 3 sheet.
Nguồn đối chiếu: schematic Nordic `nRF54L15_qgaa_4L_config1` (Docs/01_nRF54L15/...), datasheet BME280 (Table 35),
datasheet Johanson 2450AT18A100 (trang 3), footprint TC2030-IDC-NL, `Design/01_PinAssignment_nRF54L15_QGAA.csv`.

> **Sửa so với BOM nháp:** linh kiện 3,9 nH là cuộn cảm, nên đặt tên **L21** (không phải C21).
> Mạng matching anten là **C20 1,0 pF (nối tiếp) → L20 2,7 nH (xuống GND) → L21 3,9 nH (nối tiếp)**, C20 ở phía đường 50 Ω, L21 ở phía anten (đúng hình bo đánh giá Johanson).

---

## 0. Chuẩn bị (làm một lần)

1. Mở `Hardware/BLE_EnvSensor.PrjPcb`. Nếu hiện popup *unsupported repository version 1*: bấm **Close**, bỏ qua (repo dùng SHA-256, Altium 21 không đọc được, không ảnh hưởng file).
2. **Project → Project Options → Options → Net Identifier Scope = Global (Net Labels and ports global)** → OK. Nhờ vậy net label cùng tên trên 3 sheet tự nối với nhau, không cần vẽ sheet symbol/port.
3. Tên net nguồn thống nhất: **`VDD`** và **`GND`** (dùng Power Port, kiểu GND là "Power Ground"). Khi copy từ Nordic, power port `VDD:nRF` phải đổi tên thành `VDD` (double-click → Name).
4. Thư viện:
   - Mở `nRF54L15_qgaa_4L_config1.SchDoc` → **Design → Make Schematic Library** → Save As `Hardware/Libraries/BLE_EnvSensor.SchLib`.
   - Mở `nRF54L15_qgaa_4L_config1.PcbDoc` → **Design → Make PCB Library** → Save As `Hardware/Libraries/BLE_EnvSensor.PcbLib`.
   - Add 2 file thư viện vào project (chuột phải project → Add Existing to Project).
   - BME280, 2450AT18A100, BS-CR2032-8: panel **Manufacturer Part Search** (View → Panels) → tìm MPN → kéo vào sheet. Nếu không có, tạo symbol theo bảng chân bên dưới.

Phím tắt hay dùng: **P W** vẽ dây, **P N** net label, **P O** power port, **P P** đặt linh kiện, **Space** xoay, **X / Y** lật, **P V N** No ERC, **Tab** khi đang đặt để sửa thuộc tính trước.

---

## 1. Sheet `01_MCU_RF.SchDoc`

### 1.1. Copy từ Nordic

1. Mở `nRF54L15_qgaa_4L_config1.SchDoc`, **Ctrl+A** → **Ctrl+C**.
2. Sang `01_MCU_RF.SchDoc` → **Edit → Paste** (không dùng Smart Paste). Altium có thể hỏi về designator: chọn giữ nguyên.
3. Xóa khung tiêu đề/khối text Nordic nếu không cần, nhưng **giữ** các ghi chú về C6/C9/pin 35.
4. Đổi `VDD:nRF` → `VDD` (mục 0.3).
5. Double-click từng linh kiện → mục Footprint → trỏ về `BLE_EnvSensor.PcbLib`.

Sau khi copy, sheet phải có đúng các kết nối sau (dùng bảng này để kiểm tra lại):

### 1.2. U1 nRF54L15-QGAA: nguồn, DC/DC, thạch anh

| Linh kiện | Giá trị / gói | Chân 1 nối | Chân 2 nối |
|---|---|---|---|
| U1 pin 11, 23, 39, 51, 52 (VDD) | | `VDD` | |
| C3 | 10 µF 0402 | `VDD` (gần pin 51/52) | `GND` |
| C10 | 100 nF 0201 | `VDD` (gần pin 51/52) | `GND` |
| C4 | 100 nF 0201 | `VDD` (gần pin 11) | `GND` |
| C7 | 100 nF 0201 | `VDD` (gần pin 23) | `GND` |
| C8 | 100 nF 0201 | `VDD` (gần pin 39) | `GND` |
| L1 | 4,7 µH 0603 | `DCC` (pin 50) | `DECD` (pin 49) |
| C1 | 2,2 µF 0201 | `DECD` | `GND` |
| FB1 | 120 Ω@100 MHz 0201 | `DECD` | `DECA` |
| U1 pin 47 (DECA) + pin 36 (DECRF) | | nối chung net `DECA` | |
| C12 | 2,2 µF 0201 | `DECA` | `GND` |
| C5 | 2,2 nF 0201 | `DECA` | `GND` |
| U1 pin 48, 53 (VSS, EP) | | `GND` | |
| X2 | 32 MHz 2016 (Kyocera CX2016DB32000D0FLJCC) | `XC1` (pin 37) | `XC2` (pin 38) |
| X1 | 32,768 kHz 2012 (TXC 9HT11) | `XL1` (pin 1, P1.00) | `XL2` (pin 2, P1.01) |

Nếu symbol X2 có 4 chân (2 chân vỏ), nối 2 chân vỏ vào `GND`.
Thêm text (**P T**): `Load caps: internal (INTCAP), CL = 8 pF (X2) / 9 pF (X1). No external caps.`

### 1.3. Mạng matching RF Nordic (giữ nguyên)

| Linh kiện | Giá trị (MPN) | Đầu A | Đầu B |
|---|---|---|---|
| L2 | 2,7 nH (LQP03HQ2N7B02) | `ANT` (pin 34) | net `RF_N1` |
| C6 | 1,5 pF (GJM0335C1E1R5WB01) | `RF_N1` | `VSS_PA` (pin 35) |
| L3 | 3,5 nH (LQP03HQ3N5B02) | `RF_N1` | net `RF_N2` |
| C9 | 2,0 pF (GJM0335C1E2R0WB01) | `RF_N2` | `GND` |
| L4 | 3,5 nH (LQP03HQ3N5B02) | `RF_N2` | net `RF_50R` |
| C11 | 0,3 pF (GRM0335C1HR30BA01) | `RF_50R` | `GND` |
| U1 pin 35 (VSS_PA) | | nối `GND` (như Nordic) và C6 | |

Trên bản Nordic net cuối tên là `RF`; đổi thành **`RF_50R`** cho rõ.
Giữ 3 ghi chú: *C6 GND chỉ nối pin 35 trên TOP; pin 35 chỉ nối pad giữa (pin 53) dưới IC; GND của C9 chỉ nối lớp BOTTOM.*

### 1.4. Mạng matching anten + anten (vẽ thêm)

Đặt 3 linh kiện 0402 và ANT1 ở bên phải mạng Nordic:

| Linh kiện | Giá trị ban đầu | Vị trí | Đầu A | Đầu B |
|---|---|---|---|---|
| C20 | 1,0 pF (tune) | nối tiếp | `RF_50R` | net `ANT_MATCH` |
| L20 | 2,7 nH (tune) | song song | `ANT_MATCH` | `GND` |
| L21 | 3,9 nH (tune) | nối tiếp | `ANT_MATCH` | net `ANT_FEED` |
| ANT1 pin 1 (Feed) | 2450AT18A100E | | `ANT_FEED` | |
| ANT1 pin 2 (NC) | | | **không nối**, đặt No ERC | |

Ghi chú text: `Antenna match C20/L20/L21: Johanson eval values, tune with VNA. ANT1 pin 2 = mechanical only, do NOT connect to GND.`

**Net class RF:** **Place → Directives → Parameter Set**, nhấn Tab → Rules/Classes → Add → **Net Class**, tên `RF_50R`. Đặt một directive lên mỗi dây: `ANT`, `RF_N1`, `RF_N2`, `RF_50R`, `ANT_MATCH`, `ANT_FEED`.

### 1.5. Chân tín hiệu của U1

Đặt net label (**P N**) ngay đầu dây của các chân:

| Pin | Tên chân | Net label | Sang sheet |
|---|---|---|---|
| 41 | P1.10 | `LED` | 02_Sensor |
| 42 | P1.11 | `I2C_SCL` | 02_Sensor |
| 43 | P1.12 | `I2C_SDA` | 02_Sensor |
| 27 | SWDIO | `SWDIO` | 03_Power_Debug |
| 28 | SWDCLK | `SWDCLK` | 03_Power_Debug |
| 33 | nRESET | `NRESET` | 03_Power_Debug |
| 19 | P2.07/SWO | `SWO` (tùy chọn) | 03_Power_Debug |

Bản Nordic có đặt dấu No ERC (X đỏ) trên dây SWDIO/SWDCLK/NRESET: **xóa** các dấu X đó vì giờ chúng đã được nối.

### 1.6. Chân để trống (đặt No ERC: **P V N**)

Nordic đã gắn net label `P0.00`... cho mọi GPIO. Với chân không dùng, **xóa net label** và đặt dấu No ERC ở đầu chân:

`P0.00–P0.06` (pin 25, 26, 29, 30, 31, 32, 24), `P1.02–P1.09` (pin 3, 4, 5, 7, 8, 9, 10, 40), `P1.13–P1.16` (pin 44, 45, 46, 6), `P2.00–P2.10` trừ P2.07 nếu dùng SWO (pin 12–18, 20–22).

---

## 2. Sheet `02_Sensor.SchDoc`

### 2.1. BME280 (U2, LGA-8 2,5 × 2,5)

| Chân U2 | Tên | Nối |
|---|---|---|
| 1 | GND | `GND` |
| 2 | CSB | `VDD` (chọn I²C) |
| 3 | SDI | `I2C_SDA` |
| 4 | SCK | `I2C_SCL` |
| 5 | SDO | `GND` (địa chỉ 0x76) |
| 6 | VDDIO | `VDD` |
| 7 | GND | `GND` |
| 8 | VDD | `VDD` |

### 2.2. Linh kiện phụ

| Linh kiện | Giá trị / gói | Đầu A | Đầu B | Ghi chú |
|---|---|---|---|---|
| C22 | 100 nF 0402 | `VDD` (sát U2 pin 8) | `GND` | decoupling VDD |
| C23 | 100 nF 0402 | `VDD` (sát U2 pin 6) | `GND` | decoupling VDDIO |
| R1 | 4,7 kΩ 0402 | `VDD` | `I2C_SCL` | pull-up |
| R2 | 4,7 kΩ 0402 | `VDD` | `I2C_SDA` | pull-up |
| R3 | 1 kΩ 0402 | `LED` | net `LED_A` | hạn dòng ≈ 1 mA |
| D1 | LED 0402 | Anode = `LED_A` | Cathode = `GND` | đèn trạng thái |

Ghi chú text: `BME280 I2C addr 0x76 (SDO = GND), CSB = VDDIO selects I2C. SCL must be a clock pin (P1.11, TWIM2x).`

---

## 3. Sheet `03_Power_Debug.SchDoc`

### 3.1. Pin CR2032 (BT1, BS-CR2032-8, LCSC C7498149)

| Chân | Nối |
|---|---|
| + (cực dương, 2 tab bên) | `VDD` |
| − (cực âm, pad giữa) | `GND` |

Nếu footprint có 2 pad dương, cả hai cùng nối `VDD`.
Ghi chú: `CR2032 3.0 V direct to VDD (nRF54L15 1.8–3.6 V, BME280 1.71–3.6 V). No regulator.`

### 3.2. Tag-Connect J1 (TC2030-IDC-NL, DNP)

| Pad J1 | Tín hiệu | Net | Chân U1 |
|---|---|---|---|
| 1 | VTref | `VDD` | |
| 2 | SWDIO | `SWDIO` | 27 |
| 3 | nRESET | `NRESET` | 33 |
| 4 | SWDCLK | `SWDCLK` | 28 |
| 5 | GND | `GND` | |
| 6 | SWO | `SWO` hoặc No ERC | 19 |

Không cần điện trở ngoài (SWDIO có pull-up nội, SWDCLK pull-down nội, nRESET pull-up nội).
Thêm tham số cho J1: `DNP = Yes` (hoặc **Project → Variants** → J1 Not Fitted). Ghi chú `J1: footprint only, no paste, specify DNL in BOM.`

---

## 4. Bảng net tổng hợp (để kiểm tra sau khi vẽ)

> Số chân tụ/cuộn trong khối Nordic theo đúng pad của layout Nordic (ví dụ C1 pad 1 = GND), nên một số tụ có chân 1 nối GND.
> Bảng này khớp với `KiCad/tools/check_netlist.py`.

| Net | Các chân trên net |
|---|---|
| `VDD` | U1.11, U1.23, U1.39, U1.51, U1.52, C3.2, C4.1, C7.1, C8.1, C10.1, U2.2, U2.6, U2.8, C22.1, C23.1, R1.1, R2.1, BT1.+, J1.1 |
| `GND` | U1.48, U1.53, U1.35*, C1.1, C3.1, C4.2, C5.1, C6.1, C7.2, C8.2, C9.1, C10.2, C11.1, C12.1, L20.2, U2.1, U2.5, U2.7, C22.2, C23.2, D1.K, BT1.−, J1.5, X2.2, X2.4 (vỏ) |
| `DCC` | U1.50, L1.1 |
| `DECD` | U1.49, L1.2, C1.2, FB1.1 |
| `DECA` | U1.47, U1.36, FB1.2, C12.2, C5.2 |
| `XC1` / `XC2` | U1.37–X2.1 / U1.38–X2.3 |
| `XL1` / `XL2` | U1.1–X1.2 / U1.2–X1.1 |
| `ANT` | U1.34, L2.1 |
| `RF_N1` | L2.2, C6.2, L3.1 |
| `VSS_PA` | U1.35, C6.1 (*cùng GND trên schematic, layout theo đúng file Nordic*) |
| `RF_N2` | L3.2, C9.2, L4.1 |
| `RF_50R` | L4.2, C11.2, C20.1 |
| `ANT_MATCH` | C20.2, L20.1, L21.1 |
| `ANT_FEED` | L21.2, ANT1.1 |
| `I2C_SCL` | U1.42, U2.4, R1.2 |
| `I2C_SDA` | U1.43, U2.3, R2.2 |
| `LED` / `LED_A` | U1.41, R3.1 / R3.2, D1.A |
| `SWDIO` / `SWDCLK` / `NRESET` | U1.27–J1.2 / U1.28–J1.4 / U1.33–J1.3 |
| `SWO` (tùy chọn) | U1.19, J1.6 |

Tổng số linh kiện: U1, U2, X1, X2, L1–L4, L20, L21, FB1, C1, C3–C12, C20, C22, C23, R1–R3, D1, ANT1, BT1, J1 (chú ý Nordic không có C2).

---

## 5. Annotate, compile, kiểm tra

1. **Tools → Annotation → Annotate Schematics**: bỏ chọn (khóa) toàn bộ linh kiện Nordic; chỉ annotate linh kiện mới nếu còn dấu `?`. Ưu tiên đặt tay đúng tên ở bảng trên.
2. **Project → Validate PCB Project BLE_EnvSensor.PrjPcb** → panel **Messages**.
3. Lỗi hay gặp:
   - *Net VDD:nRF has no driving source / duplicate net names*: chưa đổi `VDD:nRF` → `VDD`.
   - *Floating net label*: net label không chạm đầu dây; kéo lại cho chạm điểm nối.
   - *Unconnected pin*: chân không dùng chưa có No ERC.
   - *Nets with only one pin* cho `SWO`: nếu không nối J1.6 thì xóa net label và đặt No ERC.
4. Kiểm tra bằng **Design → Netlist For Project → Protel** rồi so với bảng mục 4.
5. Lưu PDF schematic (File → Smart PDF) vào `Output/`, commit.
