# Chương 01. Tổng quan hệ thống

## 1.1. Bài toán

Thiết kế một **module cảm biến môi trường không dây**, nhỏ gọn (bo 25 × 35 mm), chạy bằng **một viên pin cúc áo CR2032**, đo **nhiệt độ, độ ẩm và áp suất không khí**, rồi phát dữ liệu qua **Bluetooth Low Energy (BLE)** đến điện thoại hoặc gateway.

Yêu cầu ngầm định của một thiết bị như vậy:

1. **Tiêu thụ rất thấp:** pin CR2032 chỉ có khoảng 220–240 mAh, nên dòng trung bình phải ở mức vài chục µA trở xuống để chạy được hàng năm.
2. **RF tốt:** anten nhỏ trên bo nhỏ dễ bị lệch tần (detune), nên đường truyền 50 Ω, mạng matching và vùng cấm đồng (keep-out) phải làm đúng.
3. **Sản xuất được ở JLCPCB:** linh kiện có sẵn trên LCSC, quy cách mạch in nằm trong năng lực của nhà sản xuất.
4. **Nạp và debug được:** có cổng SWD nhưng không tốn diện tích (dùng Tag-Connect, không hàn header).

## 1.2. Sơ đồ khối

```
                     +-------------------------------------------+
   CR2032 (3,0 V) -->|  VDD (1,7–3,6 V)                          |
   BT1               |                                           |
                     |   nRF54L15-QGAA (U1)                      |
                     |   - CPU Cortex-M33 128 MHz                |
   X2 32 MHz ------->|   - Radio 2,4 GHz (BLE)    ANT pin ------+---> Mạng matching Nordic --> 50 Ω CPWG --> Matching anten --> ANT1
   X1 32,768 kHz --->|   - DC/DC nội (cần L1 4,7 µH ở chân DCC)  |      (L2–L4, C6, C9, C11)                    (C20, L20, C21)    2450AT18A100
                     |   - TWIM (I²C master)                     |
                     |        P1.11 = SCL ---+---------------+   |
                     |        P1.12 = SDA ---+-------------+ |   |
   J1 TC2030 <------>|   SWDIO / SWDCLK / nRESET           | |   |
                     |   P1.10 --> LED (tùy chọn)          | |   |
                     +-------------------------------------|-|---+
                                                           | |
                                        R1, R2 4,7 kΩ kéo lên VDD
                                                           | |
                                                 +---------v-v--------+
                                                 | BME280 (U2), 0x76  |
                                                 | T / RH / P         |
                                                 +--------------------+
```

Toàn bộ mạch dùng **một đường nguồn duy nhất** là điện áp pin (net `VDD`). Không có LDO hay mạch buck ngoài: nRF54L15 có bộ DC/DC tích hợp, còn BME280 chạy trực tiếp từ 1,71–3,6 V.

## 1.3. Luồng hoạt động (firmware dự kiến)

Phần cứng được thiết kế để phục vụ chu trình sau. Hiểu chu trình này giúp bạn giải thích vì sao chọn linh kiện như vậy.

1. **Ngủ (System ON IDLE):** CPU tắt, chỉ bộ đếm thời gian GRTC chạy bằng thạch anh 32,768 kHz (X1). Dòng khoảng **2,9 µA** (giữ 256 KB RAM, datasheet nRF54L15, bảng "Power consumption highlights").
2. **Thức dậy định kỳ** (ví dụ mỗi 1 phút): CPU chạy bằng thạch anh 32 MHz (X2), gửi lệnh qua I²C cho BME280 đo **một lần** (forced mode), chờ khoảng 10 ms, đọc kết quả.
3. **Phát quảng bá BLE (advertising)** chứa số đo trên 3 kênh quảng bá (37, 38, 39). Mỗi lần phát, dòng đỉnh khoảng **4,8 mA ở 0 dBm** hoặc **9,8 mA ở +8 dBm**, nhưng chỉ kéo dài vài trăm µs mỗi kênh.
4. **Quay lại ngủ.**

Vì thời gian ngủ chiếm hơn 99,9 % nên **dòng trung bình** do dòng ngủ và điện tích mỗi lần phát quyết định, không phải dòng đỉnh.

## 1.4. Ngân sách năng lượng và thời lượng pin (ví dụ tính)

Phần này đưa thẳng vào báo cáo được. Các số có ghi "giả định" cần kiểm tra lại bằng công cụ **Nordic Online Power Profiler for Bluetooth LE** trước khi chốt.

| Thành phần | Giá trị | Nguồn |
|---|---|---|
| Dòng ngủ nRF54L15 (System ON IDLE, GRTC + XOSC, 256 KB RAM) | 2,9 µA | Datasheet nRF54L15, trang 1 |
| BME280 đo 1 lần/phút (weather monitoring) | 0,16 µA trung bình | Datasheet BME280, mục 3.5.1, bảng 7 |
| Điện tích mỗi sự kiện quảng bá (3 kênh, 0 dBm, gói ngắn) | khoảng 15 µC (**giả định**) | Ước lượng, kiểm tra bằng Online Power Profiler |
| Dòng rò pull-up I²C khi nghỉ | ≈ 0 (hai đường ở mức cao, không có dòng) | |
| Dung lượng CR2032 | khoảng 225 mAh (**giả định**, tùy hãng) | Datasheet pin |

**Cách tính:** dòng trung bình do quảng bá = điện tích mỗi lần / chu kỳ quảng bá.

- Quảng bá mỗi 1 s: 15 µC / 1 s = 15 µA. Tổng ≈ 2,9 + 0,16 + 15 ≈ **18 µA**. Thời lượng ≈ 225 mAh / 0,018 mA ≈ 12 500 giờ ≈ **1,4 năm**.
- Quảng bá mỗi 2 s: 7,5 µA. Tổng ≈ **10,6 µA**. Thời lượng ≈ 21 200 giờ ≈ **2,4 năm**.

**Kết luận dùng cho báo cáo:** chu kỳ quảng bá là "núm vặn" lớn nhất quyết định tuổi thọ pin. Phần cứng không làm tăng dòng ngủ (không có LDO, không có LED sáng liên tục, pull-up không tiêu thụ khi bus rảnh).

> **Lưu ý thực tế về CR2032:** pin cúc áo có **nội trở lớn** (khoảng 10–30 Ω khi mới, tăng khi cạn). Dòng đỉnh 5–10 mA khi phát sẽ làm sụt áp vài chục đến vài trăm mV. Tụ 10 µF (C3) ở đầu vào giúp cấp dòng đỉnh. Nếu còn chỗ, có thể thêm một tụ 47–100 µF (MLCC hoặc tantalum dòng rò thấp) cạnh đế pin để kéo dài tuổi thọ pin khi pin đã yếu. Đây là cải tiến tùy chọn, ghi vào phần "Hướng phát triển" của báo cáo nếu không làm.

## 1.5. Phân chia công việc thiết kế

| Giai đoạn | Đầu ra | File trong repo |
|---|---|---|
| Chọn linh kiện, gán chân | BOM, bảng gán chân | `Design/` |
| Tính toán | Kích thước CPWG 50 Ω, thời lượng pin | `Calc/` |
| Schematic | `.SchDoc`, ERC report | `Hardware/`, `Output/` |
| Layout | `.PcbDoc`, DRC report | `Hardware/`, `Output/` |
| Sản xuất | Gerber, Drill, BOM, CPL | `Output/` |
| Báo cáo, slide | `.docx/.pdf`, `.pptx` | `Report/`, `Slides/` |

Chương tiếp theo đi vào từng linh kiện.
