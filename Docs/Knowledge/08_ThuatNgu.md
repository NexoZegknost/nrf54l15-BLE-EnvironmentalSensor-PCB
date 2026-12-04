# Chương 08. Thuật ngữ và viết tắt

| Thuật ngữ | Giải thích |
|---|---|
| **BLE** (Bluetooth Low Energy) | Chuẩn Bluetooth tiêu thụ thấp, băng 2,4 GHz, 40 kênh (3 kênh quảng bá 37/38/39) |
| **Advertising** (quảng bá) | Thiết bị BLE phát gói tin định kỳ để thiết bị khác thấy; có thể chứa dữ liệu cảm biến mà không cần kết nối |
| **SoC** (System on Chip) | Chip tích hợp CPU, bộ nhớ, radio, ngoại vi |
| **QFN** (Quad Flat No-lead) | Gói chip không chân, pad ở mép và pad giữa bên dưới |
| **EP / pad giữa** (Exposed Pad) | Pad lớn dưới chip QFN, nối GND, tản nhiệt |
| **DC/DC (buck)** | Bộ chuyển đổi hạ áp dùng chuyển mạch + cuộn cảm, hiệu suất cao |
| **LDO** (Low Dropout regulator) | Bộ ổn áp tuyến tính, đơn giản nhưng tiêu hao chênh lệch điện áp thành nhiệt |
| **Decoupling capacitor** | Tụ đặt sát chân nguồn IC, cấp dòng tức thời và lọc nhiễu |
| **Ferrite bead** (hạt ferit) | Linh kiện có trở kháng cao ở tần số cao, dùng chặn nhiễu trên đường nguồn |
| **HFXO / LFXO** | Bộ dao động thạch anh tần số cao (32 MHz) / tần số thấp (32,768 kHz) |
| **CL** (load capacitance) | Tụ tải mà thạch anh cần "nhìn thấy" để dao động đúng tần số danh định |
| **ESR** | Điện trở nối tiếp tương đương của thạch anh; ESR lớn khó khởi động dao động |
| **ppm** (parts per million) | Sai số tần số tương đối; 10 ppm ở 32 MHz = 320 Hz |
| **INTCAP** | Thanh ghi đặt tụ tải nội của nRF54L15 |
| **GRTC** | Global Real-Time Counter, bộ đếm thời gian chạy cả khi ngủ |
| **I²C / TWI / TWIM** | Bus nối tiếp 2 dây (SCL, SDA). Nordic gọi là TWI; TWIM = TWI Master có EasyDMA |
| **Open-drain** | Ngõ ra chỉ kéo xuống thấp; mức cao do điện trở pull-up |
| **Pull-up** | Điện trở nối tín hiệu lên nguồn để có mức mặc định cao |
| **Forced mode** | Chế độ BME280 đo một lần rồi ngủ, tiết kiệm nhất |
| **SWD** (Serial Wire Debug) | Giao tiếp nạp/debug 2 dây của Arm: SWDIO, SWDCLK |
| **Tag-Connect TC2030** | Cáp nạp có chân lò xo ép vào pad trên bo, không cần hàn header |
| **DNP** (Do Not Populate) | Có footprint nhưng không lắp linh kiện |
| **Stack-up** | Cấu trúc các lớp đồng và điện môi của mạch in |
| **Prepreg / Core** | Prepreg: lớp sợi thủy tinh tẩm nhựa dán các lớp; Core: lõi cứng có đồng hai mặt |
| **εr / Dk** | Hằng số điện môi tương đối của vật liệu |
| **εeff** | Hằng số điện môi hiệu dụng mà sóng "thấy" (một phần trong điện môi, một phần trong không khí) |
| **Z₀** (trở kháng đặc tính) | Tỉ số điện áp/dòng điện của sóng chạy trên đường truyền; với RF thường là 50 Ω |
| **Microstrip** | Đường truyền trên lớp ngoài, GND ở lớp dưới |
| **CPWG / GCPW** | Coplanar Waveguide with Ground: microstrip có thêm GND đồng phẳng hai bên |
| **Matching network** | Mạng L/C biến đổi trở kháng để truyền công suất tối đa |
| **Mạng T / Pi** | Cấu trúc matching 3 phần tử: nối tiếp–song song–nối tiếp (T) hoặc ngược lại (Pi) |
| **S11 / Return loss** | Tỉ số sóng phản xạ tại cổng; S11 < −10 dB nghĩa là phản xạ < 10 % công suất |
| **VNA** (Vector Network Analyzer) | Máy đo tham số S, dùng chỉnh matching |
| **Smith chart** | Giản đồ biểu diễn trở kháng phức, dùng thiết kế matching |
| **dBm / dBi** | Công suất so với 1 mW / độ lợi anten so với anten đẳng hướng |
| **Keep-out** | Vùng cấm đồng, dây hoặc linh kiện |
| **Via stitching** | Nhiều via nối các lớp GND với nhau |
| **Anti-pad** | Vùng trống quanh via trên một lớp đồng để via không chạm lớp đó |
| **Polygon pour** | Mảng đồng đổ tự động theo net |
| **ERC / DRC** | Kiểm tra luật điện (schematic) / luật thiết kế (PCB) |
| **ECO** | Engineering Change Order: danh sách thay đổi Altium áp từ schematic sang PCB |
| **Component Links** | Bảng ghép linh kiện schematic với linh kiện PCB trong Altium |
| **OutJob** | File cấu hình xuất toàn bộ file đầu ra trong Altium |
| **Gerber RS-274X** | Định dạng file chuẩn mô tả từng lớp mạch in |
| **Excellon / NC Drill** | Định dạng file khoan |
| **BOM** | Danh sách linh kiện |
| **CPL / Pick & Place** | File tọa độ và góc xoay linh kiện cho máy gắp đặt |
| **ENIG / HASL** | Lớp hoàn thiện bề mặt: mạ niken-vàng (phẳng) / phủ thiếc nóng (rẻ, kém phẳng) |
| **LCSC** | Nhà phân phối linh kiện liên kết với JLCPCB; mã `Cxxxxx` dùng trong BOM |
