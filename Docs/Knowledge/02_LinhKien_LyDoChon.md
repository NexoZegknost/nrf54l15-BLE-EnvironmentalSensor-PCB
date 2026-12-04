# Chương 02. Linh kiện và lý do chọn

Chương này đi qua từng dòng trong `Design/02_BOM_draft.csv`. Với mỗi linh kiện: **nó làm gì, thông số nào quan trọng, vì sao chọn mã này, nếu hết hàng thì thay bằng gì.**

## 2.1. Vi điều khiển BLE: Nordic nRF54L15-QGAA (U1)

**Chức năng:** bộ não của module. Gồm CPU Arm Cortex-M33 128 MHz, 1,5 MB bộ nhớ không bay hơi (RRAM), 256 KB RAM, bộ radio 2,4 GHz hỗ trợ BLE, các ngoại vi (I²C/TWIM, SPI, ADC…), bộ DC/DC tích hợp.

**Thông số quan trọng (datasheet v1.0):**

| Thông số | Giá trị | Ý nghĩa cho dự án |
|---|---|---|
| Điện áp nguồn | 1,7–3,6 V | Chạy thẳng từ CR2032 (3,0 V, cạn ≈ 2,0 V) |
| Công suất phát tối đa (QFN) | +7 dBm | Thừa cho khoảng cách trong nhà |
| Độ nhạy thu BLE 1 Mbps | −96 dBm | |
| Dòng TX 0 dBm / RX | 4,8 mA / 3,4 mA @ 3 V | Dòng đỉnh mà pin phải cấp |
| Dòng ngủ System ON IDLE | 2,9 µA | Quyết định tuổi thọ pin |
| Gói | QFN52, 6 × 6 mm, pad giữa (pin 53) | Hàn được bằng reflow ở JLCPCB |

**Vì sao chọn:**
- Thế hệ mới của Nordic, dòng thấp hơn nRF52 rất nhiều trong khi CPU mạnh hơn.
- **Có reference layout Altium chính thức** cho gói QFN52 4 lớp (`Docs/01_nRF54L15/Reference_Layout_QFN52/`). Đây là lý do quan trọng nhất: phần khó nhất của một thiết kế RF (matching, decoupling, thạch anh) đã được Nordic thiết kế và đo kiểm, ta chỉ cần sao chép đúng.
- DC/DC tích hợp giúp giảm dòng khi phát mà không cần IC nguồn ngoài.

**Vì sao chọn QFN52 (QGAA) thay vì CSP:** CSP (chip-scale package) cần via-in-pad, đường mảnh, khó hàn và đắt. QFN52 hàn được ở dịch vụ lắp ráp thông thường.

## 2.2. Cảm biến: Bosch BME280 (U2)

**Chức năng:** đo nhiệt độ (±1 °C), độ ẩm tương đối (±3 % RH) và áp suất (±1 hPa) trong một gói LGA-8 2,5 × 2,5 mm.

**Thông số quan trọng:**

| Thông số | Giá trị |
|---|---|
| VDD / VDDIO | 1,71–3,6 V / 1,2–3,6 V |
| Giao tiếp | I²C (tới 3,4 MHz) hoặc SPI |
| Địa chỉ I²C | 0x76 khi SDO nối GND, 0x77 khi SDO nối VDDIO (datasheet mục 6.2) |
| Dòng 1 Hz forced mode (T+RH+P) | 3,6 µA |
| Dòng ngủ | 0,1 µA |

**Vì sao chọn:** một con đo được cả 3 đại lượng, dòng cực thấp, có driver sẵn trong Zephyr/nRF Connect SDK, rất phổ biến (dễ tìm tài liệu tham khảo).

**Vì sao I²C mà không SPI:** I²C chỉ cần 2 dây (SPI cần 4), đủ nhanh cho một phép đo mỗi phút. Chân CSB của BME280 nối lên VDDIO để chip **khóa vào chế độ I²C** (datasheet mục 6: CSB bị kéo xuống thấp sẽ chuyển sang SPI).

**Vì sao địa chỉ 0x76:** SDO nối GND cho 0x76. Đây là lựa chọn tùy ý, chỉ cần firmware khai báo đúng. Ghi rõ trong schematic để người viết firmware biết.

## 2.3. Anten: Johanson 2450AT18A100 (ANT1)

**Chức năng:** anten gốm (chip antenna) 2,4–2,5 GHz, kích thước 3,2 × 1,6 mm (gói 1206).

**Thông số (datasheet Rev 4.0):** trở kháng 50 Ω, return loss tối thiểu 9,5 dB, độ lợi đỉnh 1,5 dBi, hiệu suất bức xạ trung bình 74 %. Chân 1 là Feed (cấp tín hiệu), chân 2 là NC nhưng **vẫn phải hàn** để giữ cơ khí.

**Vì sao chọn anten gốm thay vì anten mạch in (PCB trace antenna):**
- Bo chỉ 25 × 35 mm. Anten mạch in kiểu inverted-F cần khoảng 15 × 6 mm vùng không đồng; anten gốm cần vùng nhỏ hơn và ít nhạy với sai số chế tạo.
- Johanson cung cấp kích thước bo đánh giá (evaluation board) và giá trị matching tham khảo, giúp có điểm xuất phát rõ ràng.
- Có trên LCSC (C89334), lắp ráp được ở JLCPCB.

**Đánh đổi:** anten gốm vẫn bị lệch tần theo kích thước mặt phẳng GND. Vì vậy phải chừa sẵn 3 vị trí linh kiện matching (series–shunt–series, C20/L20/C21) để chỉnh sau khi đo (xem chương 04).

## 2.4. Thạch anh

nRF54L15 cần hai nguồn xung:

| | X2: HFXO 32 MHz | X1: LFXO 32,768 kHz |
|---|---|---|
| Dùng cho | Radio (bắt buộc, cần sai số nhỏ để đúng kênh BLE), CPU tốc độ cao | Đồng hồ thời gian thực GRTC khi ngủ |
| Mã chọn | Kyocera **CX2016DB32000D0FLJCC** (LCSC C1985268) | TXC **9HT11-32.768KDZC-T** (LCSC C2450167) |
| Gói | 2016 (2,0 × 1,6 mm) | 2012 (2,0 × 1,2 mm) |
| Tụ tải CL | 8 pF | 9 pF |
| Sai số | ±10 ppm (25 °C), ±15 ppm theo nhiệt độ | ±20 ppm |
| ESR | ≤ 60 Ω | ≤ 90 kΩ |

**Vì sao cần sai số nhỏ cho 32 MHz:** BLE yêu cầu tổng sai số tần số sóng mang không quá ±50 ppm. Thạch anh ±10/±15 ppm để lại nhiều biên an toàn.

**Vì sao không có tụ tải ngoài:** nRF54L15 có **tụ tải nội lập trình được** cho cả XC1/XC2 và XL1/XL2 (datasheet mục 5.5.1, thanh ghi `OSCILLATORS.XOSC32M.CONFIG.INTCAP` và `OSCILLATORS.XOSC32KI.INTCAP`). Firmware đặt giá trị tương ứng với CL của thạch anh (8 pF và 9 pF). Bỏ tụ ngoài giúp ít linh kiện hơn và đúng như reference BOM của Nordic.

**Vì sao chọn đúng mã này:** cùng dòng, cùng gói, cùng CL với mã trong reference BOM của Nordic, nên dùng lại nguyên footprint và layout. Bản Abracon ABM12W bị loại vì là gói 1612, không khớp footprint.

**Lưu ý khi thay mã 32,768 kHz:** chữ cái thứ 2 sau "K" mã hóa CL. Bản **KDZF** là 12,5 pF, **không dùng được**. Giữ CL 9 pF, gói 2012, ESR ≤ 90 kΩ.

## 2.5. Nguồn: pin CR2032 và đế BS-CR2032-8 (BT1)

- **CR2032:** pin lithium 3,0 V danh định, dung lượng khoảng 220–240 mAh, điện áp giảm dần đến khoảng 2,0 V khi cạn. Toàn dải này nằm trong 1,7–3,6 V của nRF54L15 và 1,71–3,6 V của BME280, nên **không cần mạch ổn áp**.
- **Đế pin SMD Lian Xin BS-CR2032-8** (LCSC C7498149): đế dán bề mặt, đặt ở mặt dưới bo (BOTTOM) để mặt trên dành cho mạch. Thay thế: MYOUNG BS-2032-8 (C964777), kiểm tra footprint có giống không trước khi đổi.

**Vì sao không cần diode chống ngược cực:** đế pin cơ khí chỉ cho lắp một chiều. Diode nối tiếp sẽ gây sụt áp 0,2–0,6 V, làm mất một phần lớn dung lượng pin.

## 2.6. Linh kiện thụ động cụm nRF54L15 (theo reference BOM Nordic)

**Nguyên tắc:** giữ **đúng mã, đúng giá trị, đúng kích thước 0201** như reference BOM. Các linh kiện RF (L2–L4, C6, C9, C11) có dung sai rất chặt (±0,05 pF, ±0,1 nH) và hệ số Q cao. Thay bằng linh kiện thường cùng giá trị có thể làm lệch matching.

| Ký hiệu | Giá trị | Vai trò |
|---|---|---|
| L1 | 4,7 µH, TDK MLZ1608M4R7WT000 (0603) | Cuộn cảm của bộ DC/DC, nối chân DCC |
| C1, C12 | 2,2 µF | Tụ lọc nguồn (DECD, đầu ra DC/DC…) |
| C3 | 10 µF (0402) | Tụ đầu vào VDD, cấp dòng đỉnh |
| C4, C7, C8, C10 | 100 nF | Tụ decoupling tần số cao cho các chân VDD |
| C5 | 2,2 nF | Decoupling cho DECRF/DECA |
| FB1 | 120 Ω @ 100 MHz, BLM03AG121SN1D | Hạt ferit lọc nhiễu DC/DC khỏi nguồn RF |
| L2, L3, L4, C6, C9, C11 | 2,7 nH, 3,5 nH ×2, 1,5 pF, 2,0 pF, 0,3 pF | Mạng matching + lọc hài từ chân ANT ra 50 Ω |

> Vai trò chính xác của từng tụ (tụ nào nối chân nào) phải đọc từ `nRF54L15_qgaa_4L_config1_schematic.pdf`. Khi vẽ schematic, **copy nguyên khối từ schematic Nordic** (xem chương 03) thay vì tự nối lại.

**Vì sao dùng 0201 dù khó hàn tay:** reference layout của Nordic được tối ưu với linh kiện 0201. Kích thước pad ảnh hưởng ký sinh ở 2,4 GHz. JLCPCB lắp được 0201. Các linh kiện ngoài cụm RF (pull-up, tụ BME280, matching anten) dùng 0402 để dễ sửa tay.

## 2.7. Linh kiện phụ trợ

| Ký hiệu | Linh kiện | Lý do |
|---|---|---|
| R1, R2 | 4,7 kΩ (0402) | Điện trở kéo lên cho SCL, SDA. I²C là bus cực máng hở (open-drain), cần pull-up để có mức cao. 4,7 kΩ đủ cho tốc độ 100–400 kHz với tải nhỏ trên bo |
| C22, C23 | 100 nF (0402) | Decoupling cho VDD và VDDIO của BME280, đặt sát chân |
| C20, L20, C21 | TBD (0402) | Mạng matching anten, giá trị khởi đầu theo bo đánh giá Johanson (1,0 pF / 2,7 nH / 3,9 nH), chỉnh sau khi đo |
| J1 | Tag-Connect TC2030-NL | Chỉ là footprint (pad trên bo), không lắp linh kiện. Ghi **DNP** trong BOM |
| D1, R3 | LED + 1 kΩ | Báo trạng thái, tùy chọn. Firmware chỉ nháy vài ms để không tốn pin |

**Vì sao Tag-Connect:** chỉ tốn một vùng pad nhỏ trên bo, không cần hàn header, cáp có chân lò xo ép vào pad khi nạp. Bản **NL** (No Legs) không cần lỗ giữ cáp lớn, phù hợp bo nhỏ, nhưng khi nạp phải giữ tay cáp (hoặc dùng kẹp giữ).

## 2.8. Kiểm tra tồn kho (việc phải làm trước khi đặt)

1. Mở trang **JLCPCB Parts** hoặc **LCSC**, tra từng mã LCSC trong BOM.
2. Ghi lại: số lượng tồn, loại linh kiện (Basic hay Extended; Extended tốn thêm phí nạp linh kiện mỗi loại).
3. Linh kiện hết hàng: tìm mã thay thế **cùng gói, cùng giá trị, cùng dung sai** (với RF), cập nhật BOM và ghi lý do vào `Design/03_DesignDecisions.md`.
4. nRF54L15-QGAA: nếu JLCPCB không có sẵn, có thể dùng dịch vụ "Global Sourcing" hoặc gửi linh kiện (consignment). Với bài nộp lớp học chỉ cần file thiết kế, có thể ghi chú điều này trong báo cáo.
