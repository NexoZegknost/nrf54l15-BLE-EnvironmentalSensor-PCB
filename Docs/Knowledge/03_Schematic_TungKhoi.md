# Chương 03. Thiết kế schematic từng khối

Schematic là bản "nối dây logic": linh kiện nào nối chân nào. Nó chưa quan tâm vị trí hay độ dài đường. Nhưng ở dự án RF, schematic còn phải **ghi lại ý đồ layout** (net class RF, ghi chú nối GND đặc biệt) để khi layout không quên.

Hướng dẫn dựng project và thư viện ngắn gọn có ở `Hardware/ALTIUM_SETUP.md`. Chương này giải thích **từng khối mạch** và đi chi tiết hơn vào thao tác.

Cấu trúc sheet (thống nhất với `Hardware/ALTIUM_SETUP.md`):

| Sheet | Nội dung |
|---|---|
| `01_MCU_RF.SchDoc` | nRF54L15, decoupling, DC/DC, thạch anh, matching Nordic, matching anten, anten |
| `02_Sensor.SchDoc` | BME280, pull-up I²C, LED |
| `03_Power_Debug.SchDoc` | CR2032, Tag-Connect TC2030 |

---

## 3.1. Khối nguồn và DC/DC

### Bạn cần hiểu

**Cấu hình mạch số 1 của Nordic (Circuit configuration 1):** VDD lấy trực tiếp từ pin hoặc nguồn ngoài 1,8–3,6 V, **bộ DC/DC nội bật**, không dùng NFC. Đây là cấu hình của reference layout `nRF54L15_qgaa_4L_config1` (tiêu đề bản vẽ: "VDD:nRF supplied by 1.8 V to 3.6 V, DC/DC Enabled").

**Vì sao bật DC/DC:** bên trong chip, lõi số và radio chạy ở điện áp thấp (khoảng 1 V hoặc thấp hơn). Nếu hạ từ 3 V xuống bằng bộ ổn áp tuyến tính (LDO nội), phần chênh áp biến thành nhiệt, hiệu suất chỉ khoảng 1/3. Bộ DC/DC (buck) chuyển mạch đạt hiệu suất cao hơn nhiều, nên khi phát/thu dòng lấy từ pin giảm rõ rệt. Cái giá là cần thêm **cuộn cảm L1 4,7 µH** ở chân DCC (pin 50) và có thể tạo nhiễu chuyển mạch, nên cần **FB1** và tụ lọc đúng chỗ.

**Các chân nguồn của nRF54L15-QGAA (xem `Design/01_PinAssignment_nRF54L15_QGAA.csv`):**

| Chân | Tên | Nối |
|---|---|---|
| 11, 23, 39, 51, 52 | VDD | Nguồn pin, mỗi nhóm chân có tụ decoupling riêng |
| 50 | DCC | Đầu ra chuyển mạch DC/DC → L1 |
| 49 | DECD | Tụ decoupling nguồn số nội |
| 36, 47 | DECRF, DECA | Nối với nhau + tụ decoupling (nguồn nội cho RF/analog) |
| 35 | VSS_PA | GND của bộ khuếch đại công suất, **nối đặc biệt** (mục 3.4) |
| 48, 53 (pad giữa) | VSS | GND |

**Vì sao mỗi chân VDD cần tụ riêng (decoupling):** khi mạch số chuyển trạng thái, nó hút dòng xung rất ngắn. Đường dây từ pin có cảm kháng, không cấp kịp. Tụ đặt sát chân đóng vai "kho điện tích tại chỗ", giữ điện áp chân ổn định. Tụ nhỏ (100 nF) phản ứng tốt ở tần số cao, tụ lớn (2,2 µF, 10 µF) giữ điện áp khi dòng thay đổi chậm hơn.

**Chân DEC (decoupling):** là đầu ra của các bộ ổn áp nội. Không được lấy điện từ các chân này cấp cho mạch ngoài. Chỉ nối tụ theo đúng reference.

### Các bước thực hiện

1. Mở `Docs/01_nRF54L15/Reference_Layout_QFN52/.../nRF54L15_qgaa_4L_config1.SchDoc` trong Altium.
2. Chọn toàn bộ khối U1 và các linh kiện xung quanh (C1–C12, L1–L4, FB1, X1, X2), **Ctrl+C**, rồi **Ctrl+V** vào `01_MCU_RF.SchDoc`.
3. **Không đổi designator** của các linh kiện này. Bước layout sẽ ghép linh kiện schematic với layout Nordic theo designator (Component Links).
4. Kiểm tra mỗi linh kiện đã trỏ đến footprint trong thư viện của mình (`Hardware/Libraries/BLE_EnvSensor.PcbLib`): double-click linh kiện → mục Footprint.
5. Đặt power port `VDD` và `GND` cho khối nguồn. Dùng **cùng một tên net** cho nguồn trên cả 3 sheet (ví dụ `VDD`) để Altium tự nối giữa các sheet.

> Nếu schematic Nordic dùng tên net khác (ví dụ `VDD_nRF`), đổi tên cho thống nhất, hoặc giữ tên đó và dùng nó cho mọi sheet. Điều quan trọng là **chỉ có một tên**.

---

## 3.2. Khối thạch anh

### Bạn cần hiểu

Thạch anh là một bộ cộng hưởng cơ học, cần mạch dao động bên trong chip (chân XC1/XC2 cho 32 MHz, XL1/XL2 cho 32,768 kHz) để duy trì dao động. Tần số dao động chỉ đúng khi **tổng điện dung mà thạch anh "nhìn thấy"** bằng giá trị CL ghi trong datasheet thạch anh.

Với tụ nội nRF54L15 (datasheet mục 5.5.1):

```
CL = (CINT + Cpcb1 + Cpin) / 2      (gần đúng, hai nhánh nối tiếp)
```

Firmware đặt `INTCAP` sao cho CL đạt 8 pF (X2) và 9 pF (X1). Vì thế trên schematic **không có tụ tải ngoài**. Điện dung ký sinh của PCB (Cpcb) nhỏ và được tính đến khi đường từ thạch anh đến chân ngắn, đó là lý do thạch anh phải đặt sát chân.

### Các bước thực hiện

1. X1 nối XL1 (pin 1) và XL2 (pin 2). X2 nối XC1 (pin 37) và XC2 (pin 38). Đã có sẵn khi copy từ Nordic.
2. Kiểm tra chân GND của vỏ thạch anh (gói 4 chân 2016 có 2 chân GND) nối GND.
3. Thêm ghi chú text trên sheet: *"Load caps: internal, INTCAP for CL = 8 pF (X2) / 9 pF (X1)"* để người viết firmware biết.

---

## 3.3. Khối RF: matching Nordic, đường 50 Ω, matching anten

### Bạn cần hiểu

Chân ANT (pin 34) **không phải 50 Ω**. Trở kháng đầu ra của bộ khuếch đại công suất là một giá trị phức. Nordic thiết kế mạng L2, L3, L4, C6, C9, C11 để:

1. **Biến đổi trở kháng** chân ANT về 50 Ω (truyền công suất tối đa).
2. **Lọc hài bậc cao** (2,4 GHz × 2, × 3…) để đạt chuẩn phát xạ (ETSI/FCC).

Sau mạng này là đường truyền 50 Ω. Anten Johanson danh định 50 Ω, nhưng khi gắn trên bo của mình, trở kháng thực sẽ lệch (do kích thước GND, vỏ hộp…). Do đó thêm mạng **C20 (nối tiếp) – L20 (song song xuống GND) – C21 (nối tiếp)** ngay trước anten. Lúc đầu có thể lắp giá trị theo bo đánh giá Johanson (1,0 pF / 2,7 nH / 3,9 nH), hoặc lắp **0 Ω cho phần tử nối tiếp và bỏ trống phần tử song song** rồi chỉnh sau khi đo bằng máy phân tích mạng (VNA).

> **Chú ý về thứ tự linh kiện matching anten:** trên bo đánh giá Johanson, 1,0 pF và 3,9 nH nằm trên đường nối tiếp, 2,7 nH nối xuống GND. Hãy kiểm tra lại hình ở trang 3 datasheet `Docs/03_Antenna_2450AT18A100/` và vẽ đúng loại linh kiện (tụ hay cuộn) cho từng vị trí. Footprint 0402 dùng chung cho cả tụ và cuộn nên đổi giá trị sau này không cần sửa layout.

### Các bước thực hiện

1. Giữ nguyên mạng matching Nordic đã copy.
2. Từ đầu ra 50 Ω của mạng Nordic (sau L4/C11, xem schematic Nordic), đặt net label `RF_50R`, nối đến C20.
3. Vẽ C20 → nút giữa → C21 → chân 1 (Feed) của ANT1. Nút giữa có L20 xuống GND.
4. Chân 2 (NC) của ANT1: theo datasheet chỉ cần hàn để giữ cơ khí. Để **không nối** (đặt No-ERC) hoặc nối vào một pad riêng không nối mạch, **không nối GND** (nối GND sẽ làm thay đổi cấu trúc anten so với bo đánh giá).
5. Tạo **net class `RF_50R`** cho các net từ chân ANT tới anten: **Place → Directives → Parameter Set**, đặt lên dây, thêm tham số Net Class Name = `RF_50R`. Khi cập nhật sang PCB, Altium tạo net class này để gán luật riêng (độ rộng 0,12 mm).
6. Thêm ghi chú text (copy từ bản vẽ Nordic):
   - *C6 GND chỉ nối với pin 35 (VSS_PA) trên lớp TOP.*
   - *Pin 35 chỉ nối với pin 53 (pad giữa) bên dưới IC.*
   - *GND của C9 cách ly khỏi mọi lớp GND trừ lớp GND dưới cùng (BOTTOM).*

---

## 3.4. Ghi chú đặc biệt về GND của bộ khuếch đại (VSS_PA, C6, C9)

Đây là phần dễ sai nhất và cũng là câu hỏi hay được hỏi.

**Vì sao C6 chỉ nối GND tại pin 35:** dòng hồi tiếp (return current) tần số cao của bộ khuếch đại công suất đi qua C6 về VSS_PA. Nếu cho dòng này đổ thẳng vào mặt phẳng GND chung, nó sẽ lan ra toàn bo và đi qua các đường không mong muốn, gây phát xạ hài và nhiễu vào thạch anh hay mạch số. Buộc nó đi một vòng ngắn, cục bộ trên TOP thì vòng dòng nhỏ nhất.

**Vì sao C9 chỉ nối GND ở BOTTOM:** C9 là một phần của bộ lọc hài. Nordic muốn đường về GND của nó đi qua một đường dẫn có cảm kháng xác định (qua via xuống BOTTOM). Trên lớp GND bên trong, via của C9 phải có **vùng trống (anti-pad)** quanh nó để không chạm GND Inner 1.

**Trên schematic:** cả ba vẫn là net GND (Altium không phân biệt được "GND nối kiểu gì"). Ý đồ được thực hiện ở layout. Vì vậy ta copy nguyên layout Nordic cho cụm này (chương 05), và ghi chú trên schematic để người review biết.

---

## 3.5. Khối cảm biến BME280 và I²C

### Bạn cần hiểu

**Bus I²C:** 2 dây SCL (xung nhịp, do master tạo) và SDA (dữ liệu, hai chiều). Mỗi thiết bị chỉ **kéo dây xuống thấp** (open-drain), không bao giờ đẩy lên cao. Mức cao do **điện trở pull-up** tạo ra. Vì vậy thiếu pull-up thì bus không chạy.

**Chọn giá trị pull-up:** điện trở nhỏ thì cạnh lên nhanh nhưng tốn dòng khi dây ở mức thấp (3 V / 4,7 kΩ ≈ 0,64 mA trong lúc truyền). Điện trở lớn thì tiết kiệm nhưng cạnh lên chậm (hằng số thời gian R × C_bus). Với bus ngắn vài cm, điện dung vài chục pF, 4,7 kΩ là giá trị chuẩn cho 100–400 kHz. Khi bus rảnh, cả hai dây ở mức cao nên **không có dòng** qua pull-up.

**Vì sao SCL phải là P1.11:** nRF54L15 có **chân clock chuyên dụng** (datasheet mục 10.1.2, bảng 77): tín hiệu SCL của TWIM bắt buộc dùng chân clock, và SDA nên đặt ở chân gần đó. P1.11 là chân clock. TWIM ở port P1 là TWIM20/21/22 (ngoại vi miền nguồn thấp), phù hợp cho thiết bị tiết kiệm pin.

**Cấu hình chân BME280:**

| Chân BME280 | Nối | Lý do |
|---|---|---|
| VDD | VDD + C22 100 nF | Nguồn analog |
| VDDIO | VDD + C23 100 nF | Nguồn giao tiếp, cùng mức logic với nRF54L15 |
| GND, GND | GND | |
| CSB | VDDIO | Chọn I²C |
| SDI | SDA (P1.12) | Dữ liệu I²C |
| SCK | SCL (P1.11) | Xung nhịp I²C |
| SDO | GND | Địa chỉ 0x76 |

**Lưu ý từ datasheet BME280 (mục 3.2 Power management):** không được giữ chân giao tiếp ở mức cao khi VDDIO bị tắt. Vì BME280 và pull-up dùng chung nguồn VDD nên điều kiện này luôn được đảm bảo.

### Các bước thực hiện

1. Trong `02_Sensor.SchDoc`, đặt U2 (BME280), C22, C23, R1, R2.
2. Nối theo bảng trên. Dùng net label `I2C_SCL` và `I2C_SDA`.
3. Trong `01_MCU_RF.SchDoc`, đặt net label `I2C_SCL` ở P1.11 (pin 42) và `I2C_SDA` ở P1.12 (pin 43).
4. Vì net label chỉ có tác dụng trong một sheet, để nối giữa các sheet dùng **Port** (Place → Port) cùng tên, hoặc đặt **Net Identifier Scope = Global** trong **Project → Project Options → Options**. Cách đơn giản cho người mới: chọn **Global (Net Labels and Ports global)**.
5. Ghi chú trên sheet: *"BME280 I2C address 0x76 (SDO = GND), CSB = VDDIO selects I2C."*

---

## 3.6. Khối debug SWD (Tag-Connect TC2030-NL)

### Bạn cần hiểu

**SWD (Serial Wire Debug)** là giao tiếp 2 dây của Arm dùng để nạp và gỡ lỗi: SWDIO (dữ liệu) và SWDCLK (xung nhịp). Thêm nRESET để reset chip, VTref để bộ nạp biết mức điện áp, GND chung.

nRF54L15 có sẵn pull-up trên SWDIO và pull-down trên SWDCLK (cột ghi chú trong bảng gán chân), nên **không cần điện trở ngoài**.

**Sơ đồ chân TC2030 chuẩn cho Cortex (TC2030-CTX, tương thích J-Link/nRF DK):**

| Pad TC2030 | Tín hiệu | Chân nRF54L15 |
|---|---|---|
| 1 | VCC (VTref) | VDD |
| 2 | SWDIO | 27 |
| 3 | nRESET | 33 |
| 4 | SWDCLK | 28 |
| 5 | GND | GND |
| 6 | SWO (tùy chọn) | 19 (P2.07) hoặc để trống |

> Kiểm tra lại sơ đồ chân với tài liệu cáp bạn sẽ dùng (`Docs/06_Debug_SWD/`) và với bộ nạp (nRF54L15 DK có cổng "Debug out"). Thứ tự pad trên footprint phải khớp với thứ tự trên cáp.

### Các bước thực hiện

1. Trong `03_Power_Debug.SchDoc`, đặt J1 (symbol 6 chân), nối theo bảng.
2. Trong thuộc tính J1, đặt tham số để BOM ghi **DNP** (Do Not Populate). Cách chuẩn trong Altium: dùng **Variant** (Project → Variants) và đánh dấu J1 "Not Fitted", hoặc đơn giản thêm tham số `DNP = Yes` và lọc khi xuất BOM.

---

## 3.7. Khối pin CR2032 và LED

1. Đặt BT1 (đế pin): cực + nối `VDD`, cực − nối `GND`.
2. Đặt C3 10 µF gần đế pin (hoặc theo vị trí trong layout Nordic).
3. LED (tùy chọn): P1.10 (pin 41) → R3 1 kΩ → D1 → GND. Dòng LED ≈ (3,0 − 1,9) / 1 kΩ ≈ 1 mA, chỉ bật vài ms mỗi lần.

---

## 3.8. Chân không dùng

Các chân GPIO không dùng (cột "Du phong" trong bảng gán chân) **để hở** trên schematic, nhưng đặt **No ERC** (dấu X: Place → Directives → Generic No ERC) để ERC không báo lỗi. Firmware mặc định để chân ở trạng thái ngắt kết nối input buffer nên không tốn dòng.

Không dùng NFC: chân P1.02/NFC1 và P1.03/NFC2 để hở.

---

## 3.9. Biên dịch và kiểm tra ERC

1. **Project → Project Options → Error Reporting:** kiểm tra các mục "Floating net labels", "Unconnected pin", "Nets with only one pin" đặt mức Warning hoặc Error.
2. **Tools → Annotation → Annotate Schematics:** đánh số lại **chỉ các linh kiện mới** (BME280, pull-up, anten, pin, J1, LED). **Khóa** designator của linh kiện Nordic (tích "Lock Designator" hoặc bỏ chọn chúng trong hộp thoại Annotate) để không bị đổi.
3. **Project → Validate PCB Project** (bản cũ: Compile PCB Project). Mở panel **Messages**.
4. Sửa đến khi **không còn Error**. Warning phải đọc từng cái và hiểu vì sao chấp nhận được.
5. Lưu báo cáo: **Reports → Electrical Rules Check** (hoặc từ OutJob) vào `Output/03_ERC_DRC_Reports/`.

### Checklist schematic trước khi sang layout

- [ ] Một tên net nguồn duy nhất (`VDD`) và GND trên mọi sheet
- [ ] Mọi chân VDD có tụ decoupling như reference
- [ ] L1 nối DCC, FB1 và các tụ DEC đúng reference
- [ ] X1, X2 nối đúng chân, không tụ ngoài, có ghi chú INTCAP
- [ ] Mạng matching Nordic giữ nguyên giá trị và mã
- [ ] Mạng C20/L20/C21 trước anten, chân 2 anten không nối GND
- [ ] Net class `RF_50R` đã gán
- [ ] SCL = P1.11, SDA = P1.12, pull-up 4,7 kΩ, CSB = VDDIO, SDO = GND
- [ ] J1 nối đúng sơ đồ chân TC2030, đánh dấu DNP
- [ ] Chân không dùng có No ERC
- [ ] Mỗi linh kiện có Footprint, MPN, LCSC
- [ ] ERC không còn Error
