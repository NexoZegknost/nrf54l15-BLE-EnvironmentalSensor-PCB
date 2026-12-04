# Chương 07. Kiểm tra, lỗi thường gặp và hỏi đáp

## 7.1. Checklist review tổng hợp

Dùng checklist này khi tự review hoặc nhờ người khác review. Mỗi mục kèm lý do ngắn để nhớ.

### Schematic

| # | Kiểm tra | Vì sao |
|---|---|---|
| S1 | Cụm Nordic giữ nguyên giá trị, mã, designator | Matching và decoupling đã được Nordic đo kiểm |
| S2 | L1 4,7 µH ở DCC | Thiếu L1 thì DC/DC không chạy (firmware bật DC/DC sẽ treo nguồn) |
| S3 | Không có tụ tải ngoài cho X1, X2 | Dùng tụ nội, thêm tụ ngoài sẽ lệch tần số |
| S4 | SCL ở chân clock P1.11 | Yêu cầu bắt buộc của TWIM (datasheet 10.1.2) |
| S5 | Pull-up 4,7 kΩ trên SCL và SDA | I²C là open-drain |
| S6 | BME280 CSB = VDDIO, SDO = GND | Chọn I²C, địa chỉ 0x76 |
| S7 | J1 đúng sơ đồ chân TC2030 | Sai thứ tự là không nạp được, phải câu dây |
| S8 | Mạng T trước anten (C20, L20, C21) | Bù lệch trở kháng anten trên bo thật |
| S9 | ERC 0 lỗi | |

### Layout

| # | Kiểm tra | Vì sao |
|---|---|---|
| L1 | Stack-up JLC04161H-1080 đã nạp | Mọi tính toán trở kháng dựa trên nó |
| L2 | Đường RF 0,12 mm, khe 0,15 mm, trên TOP, không via | Z₀ = 50 Ω |
| L3 | Inner 1 GND liền mạch dưới đường RF và cụm Nordic | Mặt phẳng tham chiếu; khe làm vòng dòng dài, tăng phát xạ |
| L4 | Keep-out anten trống đồng trên **cả 4 lớp** | Đồng dưới anten làm lệch tần, giảm hiệu suất |
| L5 | Pin CR2032 xa anten | Khối kim loại lớn làm lệch anten |
| L6 | C6, C9, pin 35 nối GND đúng ghi chú Nordic | Đường hồi tiếp của PA, lọc hài |
| L7 | Thạch anh sát chân, không đường dây bên dưới | Ký sinh, nhiễu |
| L8 | L1 và tụ DC/DC sát chip, vòng nhỏ | Nhiễu chuyển mạch |
| L9 | Mảng via ở pad giữa U1 | Tản nhiệt, GND trở kháng thấp |
| L10 | Via stitching dọc RF ≤ 1,5 mm, toàn bo 2–3 mm | GND đồng thế ở 2,4 GHz |
| L11 | BME280 xa U1, L1 | Tránh tự nóng làm sai số nhiệt độ |
| L12 | Vùng TC2030 trống, pad không paste | Cáp ép được, không có thiếc trên pad |
| L13 | DRC 0 lỗi | |
| L14 | 3D không va chạm, chân 1 đúng | |

### Sản xuất

| # | Kiểm tra |
|---|---|
| M1 | Gerber mở lại được, đủ lớp, outline kín |
| M2 | Drill có lỗ mạ và không mạ |
| M3 | BOM có cột LCSC, J1 bị loại (DNP) |
| M4 | CPL xem trước trên JLCPCB, góc xoay đúng |
| M5 | Đặt hàng chọn Impedance Control + JLC04161H-1080 |

## 7.2. Lỗi thường gặp và cách sửa

| Hiện tượng | Nguyên nhân thường gặp | Cách sửa |
|---|---|---|
| ECO muốn xóa linh kiện Nordic trên PCB | Chưa ghép Component Links | Project → Component Links → Add Pairs Matched By Designator |
| Net giữa các sheet không nối | Net label chỉ có hiệu lực trong một sheet | Project Options → Net Identifier Scope = Global, hoặc dùng Port |
| Annotate đổi tên U1, C1… | Không khóa designator Nordic | Bật Lock Designator trước khi Annotate |
| Altium báo độ dày đồng khác sau khi chỉnh stack-up | Đã bấm vào ô Weight | Load lại file `.stackupx` |
| Polygon không đổ vào một số pad GND | Clearance hoặc pad nằm trong cutout | Kiểm tra luật Polygon Connect và vùng cutout |
| Polygon đổ vào vùng anten | Thiếu Polygon Pour Cutout trên lớp đó | Thêm cutout cho từng lớp, Repour |
| DRC báo "Un-Routed Net" ở GND | Đảo đồng bị cô lập | Thêm via, bật Remove Dead Copper, kiểm tra lại |
| DRC báo Silk to Solder Mask với 0201 | Footprint Nordic chặt | Chấp nhận hoặc tắt designator 0201 trên silkscreen, ghi lý do |
| JLCPCB hiển thị linh kiện xoay sai | Quy ước góc footprint khác | Sửa góc trên trang xem trước, ghi lại |
| Không nạp được qua TC2030 | Sai thứ tự pad, thiếu VTref | So sơ đồ chân cáp, đo VDD ở pad 1 |
| Phát BLE yếu, khoảng cách ngắn | Matching anten chưa chỉnh, đồng dưới anten, pin gần anten | Đo S11, chỉnh C20/L20/C21; kiểm tra keep-out |
| Nhiệt độ đo cao hơn thực tế 1–3 °C | BME280 gần nguồn nhiệt, firmware đo liên tục | Dời xa, rãnh cách nhiệt, dùng forced mode tần suất thấp |

## 7.3. Câu hỏi bảo vệ thường gặp và gợi ý trả lời

**1. Vì sao không dùng LDO?**
Pin CR2032 (2,0–3,0 V) nằm trong dải 1,7–3,6 V của nRF54L15 và 1,71–3,6 V của BME280. LDO ngoài chỉ tăng dòng tĩnh (thường 0,5–5 µA, tương đương dòng ngủ của cả hệ) và sụt áp, rút ngắn tuổi thọ pin. Hạ áp cho lõi đã có DC/DC nội hiệu suất cao.

**2. Vì sao bo 4 lớp cho một mạch đơn giản như vậy?**
Ghi chú Nordic yêu cầu điện môi TOP–Inner 1 ≤ 100 µm để layout RF đúng. Đường 50 Ω trên bo 2 lớp 1,6 mm rộng khoảng 3 mm, không nối vào QFN bước 0,4 mm được. Bo 4 lớp cũng có mặt phẳng GND liền mạch, giảm nhiễu.

**3. Đường RF 0,12 mm được tính thế nào?**
Từ stack-up JLC04161H-1080 (H = 76,4 µm, εr = 3,91, đồng 35 µm, solder mask 15 µm), dùng mô hình CPWG với khe 0,15 mm; tính bằng công thức giải tích và kiểm tra bằng bộ giải trường 2D, đối chiếu với Altium Impedance Calculator. Kết quả Z₀ ≈ 50 Ω (chi tiết `Calc/CPWG_50ohm.md`).

**4. Vì sao không có tụ tải cho thạch anh?**
nRF54L15 có tụ tải nội lập trình được (thanh ghi INTCAP), firmware đặt theo CL của thạch anh (8 pF, 9 pF). Bớt linh kiện, đúng reference BOM Nordic.

**5. Mạng matching anten có giá trị bao nhiêu?**
Giá trị khởi đầu theo bo đánh giá Johanson (1,0 pF, 2,7 nH, 3,9 nH). Giá trị cuối cùng phụ thuộc bo thật (kích thước GND, vỏ, pin), phải đo bằng VNA và chỉnh. Thiết kế chừa sẵn 3 vị trí 0402 cho việc này.

**6. Pin dùng được bao lâu?**
Phụ thuộc chủ yếu vào chu kỳ quảng bá. Với đo 1 lần/phút và quảng bá mỗi 1 s, ước khoảng 1,4 năm; quảng bá mỗi 2 s khoảng 2,4 năm (cách tính ở chương 01, mục 1.4).

**7. Vì sao I²C ở P1.11/P1.12?**
SCL của TWIM bắt buộc dùng chân clock chuyên dụng, P1.11 là chân clock; SDA ở chân kế bên theo khuyến nghị datasheet. TWIM ở port P1 thuộc miền nguồn thấp, phù hợp ứng dụng pin.

**8. Vì sao dùng Tag-Connect?**
Không tốn linh kiện (chỉ là pad), diện tích nhỏ, không tăng chiều cao. Chỉ dùng khi nạp/debug.

**9. Rủi ro lớn nhất của thiết kế là gì?**
Hiệu năng anten trên bo nhỏ (lệch tần do GND nhỏ và pin gần) và tự nóng ảnh hưởng số đo nhiệt độ. Cả hai đã có biện pháp giảm thiểu (mạng matching chỉnh được, keep-out, bố cục pin xa anten; đặt BME280 xa nguồn nhiệt, đo ở forced mode tần suất thấp).

**10. Nếu làm lại / hướng phát triển?**
Thêm tụ lớn bên pin để chịu dòng đỉnh khi pin yếu; thêm rãnh cách nhiệt cho BME280; đo S11 và tối ưu matching; thêm NFC (anten cuộn) để cấu hình bằng điện thoại; tối ưu firmware (quảng bá mở rộng, đo thích nghi).

## 7.4. Gợi ý cấu trúc báo cáo và slide

Các chương của tài liệu này tương ứng gần như 1–1 với cấu trúc báo cáo:

| Báo cáo | Nguồn |
|---|---|
| 1. Giới thiệu, yêu cầu | Chương 01 mục 1.1 |
| 2. Kiến trúc hệ thống | Chương 01 mục 1.2–1.3 |
| 3. Lựa chọn linh kiện | Chương 02 |
| 4. Thiết kế nguyên lý | Chương 03 + ảnh schematic |
| 5. Stack-up và thiết kế RF | Chương 04 + `Calc/CPWG_50ohm.md` |
| 6. Thiết kế layout | Chương 05 + ảnh từng lớp, ảnh 3D |
| 7. File sản xuất, BOM | Chương 06 + BOM |
| 8. Ngân sách năng lượng | Chương 01 mục 1.4 |
| 9. Kết luận, hướng phát triển | Chương 07 mục 7.3 câu 9–10 |

Slide (12–15 trang): bài toán → sơ đồ khối → linh kiện chính → schematic từng khối (3 slide) → stack-up và CPWG → layout (ảnh TOP, ảnh 3D) → anten và keep-out → tuổi thọ pin → kết luận.
