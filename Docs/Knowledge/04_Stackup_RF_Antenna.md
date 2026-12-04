# Chương 04. Stack-up, đường truyền 50 Ω và anten

Đây là chương lý thuyết nặng nhất, nhưng cũng là phần giúp bài của bạn khác một bài "nối dây cho chạy". Đọc kỹ để trả lời được câu hỏi "vì sao đường này rộng 0,12 mm?".

## 4.1. Stack-up là gì và vì sao chọn 4 lớp

**Stack-up** là cấu trúc xếp lớp của mạch in: lớp đồng nào, dày bao nhiêu, cách nhau bởi lớp điện môi gì, dày bao nhiêu, hằng số điện môi εr bao nhiêu.

**Stack-up dự án: JLCPCB JLC04161H-1080** (4 lớp, dày 1,6 mm, đồng ngoài 1 oz, đồng trong 0,5 oz):

| Lớp | Vật liệu | Độ dày | Vai trò trong dự án |
|---|---|---|---|
| Top Layer | Đồng 1 oz | 0,035 mm | Linh kiện, đường RF 50 Ω, tín hiệu |
| Dielectric 1 | Prepreg 1080 | **0,0764 mm**, εr 3,91 | Điện môi quyết định trở kháng đường RF |
| Inner Layer 1 | Đồng 0,5 oz | ≈ 0,015 mm | **GND liền mạch** (mặt phẳng tham chiếu) |
| Dielectric 2 | Core | ≈ 1,26 mm | Lõi cứng |
| Inner Layer 2 | Đồng 0,5 oz | ≈ 0,015 mm | Nguồn VDD + vài tín hiệu |
| Dielectric 3 | Prepreg 1080 | 0,0764 mm | |
| Bottom Layer | Đồng 1 oz | 0,035 mm | Đế pin, GND, tín hiệu phụ, GND của C9 |

(Giá trị lấy từ file `Docs/07_Stackup_JLCPCB/.../jlcpcb_4L_1.6mm_outer1oz_inner0.5oz_JLC04161H-1080.stackupx` và `Calc/CPWG_50ohm.md`. File stack-up được sinh tự động từ dữ liệu JLCPCB, nên đối chiếu lại với trang Impedance của JLCPCB khi đặt hàng.)

**Vì sao 4 lớp mà không 2 lớp:**
1. **Ghi chú bắt buộc của Nordic:** *"Prepreg thickness between TOP and Mid-Layer 1 shall be ≤ 100 µm"* (bản vẽ `nRF54L15_qgaa_4L_config1_pcb.pdf`). Bo 2 lớp 1,6 mm có khoảng cách TOP–BOTTOM là 1,5 mm, không thể thỏa mãn.
2. GND gần lớp TOP (76 µm) cho phép đường 50 Ω **rất mảnh** (≈ 0,12 mm). Trên bo 2 lớp 1,6 mm, đường 50 Ω microstrip rộng khoảng 3 mm, không thể nối vào chân QFN bước 0,4 mm.
3. Mặt phẳng GND liền mạch giảm vòng dòng hồi tiếp, giảm nhiễu và phát xạ.
4. Reference layout của Nordic là 4 lớp. Dùng đúng cấu trúc thì sao chép được layout.

**Vì sao chọn biến thể 1080 trong các stack-up 4 lớp của JLCPCB:** "1080" là loại sợi thủy tinh của lớp prepreg ngoài. Biến thể 1080 có prepreg mỏng nhất (≈ 76 µm), thỏa ≤ 100 µm của Nordic. Biến thể mặc định 7628 có prepreg ≈ 0,2 mm, **vi phạm** ghi chú Nordic.

**Khi đặt hàng:** trên trang JLCPCB, mục "Impedance Control" chọn **Yes** và chọn đúng stack-up **JLC04161H-1080**. Nếu chọn sai, bo vẫn được sản xuất nhưng đường RF không còn 50 Ω.

## 4.2. Đường truyền và trở kháng đặc tính

### Vì sao cần quan tâm ở 2,4 GHz

Bước sóng trong chân không ở 2,45 GHz: λ₀ = c / f = 3×10⁸ / 2,45×10⁹ ≈ **122 mm**. Trên mạch in với hằng số điện môi hiệu dụng εeff ≈ 2,8, bước sóng còn λ = λ₀ / √εeff ≈ **73 mm**.

Quy tắc kinh nghiệm: khi đường dài hơn khoảng **λ/10** (≈ 7 mm), không thể coi nó là "dây nối" nữa, mà phải coi là **đường truyền** có trở kháng đặc tính Z₀. Nếu Z₀ khác trở kháng nguồn và tải (50 Ω), một phần năng lượng phản xạ ngược lại, công suất phát ra anten giảm.

### Trở kháng đặc tính phụ thuộc gì

Z₀ = √(L/C) trên mỗi đơn vị chiều dài. Do đó:
- **Đường rộng hơn (W tăng)** → điện dung với GND tăng → Z₀ **giảm**.
- **Điện môi dày hơn (H tăng)** → điện dung giảm → Z₀ **tăng**.
- **εr lớn hơn** → điện dung tăng → Z₀ **giảm**.
- **Khe tới GND đồng phẳng hẹp hơn (G giảm)** → thêm điện dung → Z₀ **giảm**.
- **Solder mask phủ lên** → εeff tăng một chút → Z₀ giảm vài Ω.

### Microstrip và CPWG

```
   Microstrip                          CPWG (Coplanar Waveguide with Ground)

        W                                GND    G   W   G    GND
      ┌───┐                          ████████   ┌───┐   ████████   ← TOP
  ────┘   └────  (không có gì)       ░░░░░░░░░░░░░░░░░░░░░░░░░░░░   ← prepreg H
  ░░░░░░░░░░░░░  prepreg H           ████████████████████████████   ← Inner 1 GND
  █████████████  GND
```

- **Microstrip:** đường trên TOP, GND chỉ ở lớp dưới.
- **CPWG:** như microstrip nhưng thêm **đồng GND hai bên trên cùng lớp TOP**, cách đường một khe G, và nối xuống GND dưới bằng nhiều via.

**Vì sao dùng CPWG:**
1. Trên bo nhỏ, đồng GND đổ khắp TOP. CPWG cho phép đổ GND sát đường RF mà vẫn kiểm soát được Z₀ (vì đã tính G vào).
2. Trường điện từ bị "nhốt" giữa đường và GND hai bên, ít bức xạ ra ngoài và ít ghép nhiễu với các đường khác.
3. Reference Nordic và bo đánh giá Johanson đều dùng CPWG ("50Ω GCPW" trên bản vẽ Johanson).

### Kết quả tính của dự án

Theo `Calc/CPWG_50ohm.md`: **W = 0,12 mm, G = 0,15 mm, Z₀ ≈ 50 Ω** (có solder mask, εeff ≈ 2,8), lớp TOP tham chiếu GND Inner 1. File đó trình bày phương pháp (công thức giải tích + bộ giải trường 2D `Calc/cpwg_fd_solver.py`) và bảng so sánh các phương án.

**Ý nghĩa của G = 0,15 mm:** khi G lớn hơn khoảng 2H (≈ 0,15 mm), Z₀ gần như không phụ thuộc G nữa (đường hoạt động gần như microstrip). Chọn G này giúp Z₀ ít nhạy với sai số khắc của nhà sản xuất.

**Để trình bày trong báo cáo:** nêu thông số đầu vào (H, εr, t, mask), phương pháp, kết quả, và so sánh với giá trị Altium Impedance Calculator tính (chương 05).

## 4.3. Mạng matching và lọc hài

### Ý tưởng matching

Truyền công suất tối đa khi trở kháng tải bằng **liên hợp phức** của trở kháng nguồn. Cuộn cảm và tụ điện có trở kháng thuần ảo (jωL và 1/jωC), không tiêu tán năng lượng, nên dùng chúng để "xoay" trở kháng trên giản đồ Smith về điểm 50 Ω.

**Mạng chữ T / chữ Pi:** cấu trúc nối tiếp – song song – nối tiếp (T) hoặc song song – nối tiếp – song song (Pi) cho phép biến đổi gần như mọi trở kháng về 50 Ω. Johanson khuyên chừa sẵn mạng T trước anten (ghi chú 4 trong datasheet).

### Hai mạng matching trong dự án

| Mạng | Vị trí | Mục đích | Giá trị |
|---|---|---|---|
| Nordic (L2, L3, L4, C6, C9, C11) | Sát chân ANT (pin 34) | Biến trở kháng chân ANT về 50 Ω, lọc hài | **Cố định**, theo reference |
| Anten (C20, L20, C21) | Sát anten | Bù lệch trở kháng anten trên bo của mình | Khởi đầu theo bo đánh giá Johanson, **chỉnh sau khi đo** |

### Quy trình chỉnh matching anten (khi có bo thật và VNA)

Phần này đưa vào báo cáo như "quy trình kiểm chứng", không bắt buộc làm trong hạn môn học.

1. Lắp 0 Ω ở C20, bỏ trống L20, lắp 0 Ω ở C21 (hoặc giá trị Johanson).
2. Cắt đường RF sau mạng Nordic, hàn một cáp đồng trục nhỏ (pigtail) vào điểm 50 Ω, hiệu chuẩn VNA tại đầu cáp (port extension).
3. Đo S11 của anten trên toàn bo (có pin, có vỏ nếu có). Đọc trở kháng trên giản đồ Smith tại 2,44 GHz.
4. Dùng công cụ (ví dụ trang tuning của Johanson, hoặc phần mềm Smith chart) tính giá trị L/C đưa điểm này về 50 Ω.
5. Lắp, đo lại, mục tiêu S11 < −10 dB trên toàn dải 2,40–2,48 GHz.

## 4.4. Anten và vùng cấm đồng (keep-out)

### Vì sao anten cần vùng không đồng

Anten chip là một cấu trúc cộng hưởng. Mặt phẳng GND của bo là "nửa kia" của anten (anten dạng monopole dùng GND làm đối trọng). Nhưng nếu có đồng **ngay dưới hoặc sát** thân anten, đồng đó hấp thụ và làm lệch tần cộng hưởng, hiệu suất giảm mạnh.

Do đó:
- Dưới thân anten và vùng quanh nó: **không đồng trên mọi lớp** (TOP, Inner 1, Inner 2, BOTTOM), không via, không linh kiện, không đường dây.
- GND của bo kết thúc ở một mép rõ ràng, có **hàng via GND** dọc mép (bản vẽ Johanson: "Ground Vias are highly recommended to have better antenna efficiency").

### Kích thước tham khảo từ bo đánh giá Johanson

Bản vẽ trang 3 của datasheet (`Docs/03_Antenna_2450AT18A100/Antenna-2450AT18A0100001E-Rev4.0.pdf`, mục "Evaluation Board and Recommended Mounting Configuration") cho thấy anten đặt ở **góc bo**, trong một vùng không đồng ở đầu bo, đường cấp 50 Ω GCPW đi vào từ vùng GND, mạng matching nằm ngay mép vùng GND.

> **Việc phải làm khi layout:** mở bản vẽ trang 3, đo lại các kích thước vùng clearance (các số 13,5 / 6,5 / 4 / 2,6 / 1,6 / 4,2 / 1,9 / 0,4 mm trên hình) và kích thước pad, rồi vẽ đúng tỉ lệ trên bo của mình. Bo của mình (25 × 35 mm) nhỏ hơn bo đánh giá (dài 39,5 mm), nên tần số cộng hưởng sẽ lệch, đây là lý do phải có mạng matching chỉnh được.

### Quy tắc đặt anten

1. Đặt ở **góc bo**, thân anten song song với mép bo, phía chân Feed hướng về vùng GND.
2. Không đặt pin CR2032 (kim loại lớn), đế pin, hoặc linh kiện cao gần anten. Pin là khối kim loại lớn nhất trên bo: đặt ở **đầu bo đối diện** với anten.
3. Không có vỏ kim loại bao quanh. Vỏ nhựa cũng làm lệch tần nhẹ, cần đo khi có vỏ.
4. Đường RF từ mạng Nordic đến anten **ngắn và thẳng**, không đổi lớp.

## 4.5. Thạch anh và nhiễu

**Vì sao thạch anh phải sát chân và có GND bao quanh:**
- Đường dài thêm điện dung ký sinh (làm lệch tần số) và thành anten nhỏ thu nhiễu.
- Thạch anh 32 MHz có hài ở 2,4 GHz (32 × 75 = 2400 MHz), có thể gây nhiễu kênh BLE. GND bao quanh và không có đường tín hiệu bên dưới giảm ghép nhiễu.
- Không đi đường số tốc độ cao (I²C, SWD) bên dưới hoặc cạnh thạch anh.

## 4.6. Nguồn, DC/DC và nhiễu

- Vòng dòng chuyển mạch DC/DC: DCC (pin 50) → L1 → tụ → GND → chip. Vòng này mang dòng xung và phát nhiễu. **Giữ vòng nhỏ nhất**: L1 và tụ đặt sát chip, đúng như reference Nordic.
- Không đi đường RF hoặc thạch anh gần L1.
- FB1 chặn nhiễu tần số cao từ phần DC/DC đi vào nguồn RF.

## 4.7. BME280 và nhiệt

BME280 đo nhiệt độ **của chính nó**. Nếu đặt gần nguồn nhiệt (chip nRF54L15 khi phát, cuộn L1), số đo bị lệch lên.

1. Đặt BME280 **xa U1 và L1**, gần mép bo, ở phía có không khí lưu thông.
2. Có thể cắt **rãnh cách nhiệt** (slot phay xuyên bo, vẽ trên lớp Mechanical/Board cutout) quanh BME280 để giảm dẫn nhiệt qua bo. Tùy chọn, ghi vào báo cáo.
3. Không đổ đồng dày ngay dưới BME280 trên mọi lớp nếu có thể (đồng dẫn nhiệt rất tốt). Giữ một đường GND đủ cho chân GND.
4. Lỗ thông khí của BME280 (trên nắp vỏ) không bị che.
