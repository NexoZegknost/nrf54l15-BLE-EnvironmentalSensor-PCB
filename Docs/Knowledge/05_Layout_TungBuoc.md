# Chương 05. Layout PCB từng bước trong Altium

Thứ tự trong chương này là thứ tự thao tác thật. Tên menu theo Altium Designer 23/24/25; bản cũ hơn có thể khác một chút (ví dụ "Compile" thay cho "Validate").

> **Phím tắt hay dùng:** `L` bảng lớp (View Configuration), `Q` đổi đơn vị mm/mil, `G` đổi bước lưới, `Ctrl+M` đo khoảng cách, `Shift+S` xem từng lớp riêng (single layer mode), `Space` xoay linh kiện khi đang kéo, `Tab` mở thuộc tính khi đang đặt/đi dây, `*` (bàn phím số) đổi lớp khi đang đi dây, `3` / `2` xem 3D / 2D.

---

## Bước 1. Tạo file PCB từ layout Nordic

**Vì sao không vẽ từ đầu:** cụm nRF54L15 + DC/DC + thạch anh + matching là phần RF khó nhất, đã được Nordic tối ưu và đo kiểm. Giữ nguyên vị trí và đường dây của cụm này là cách an toàn nhất.

1. Copy `Docs/01_nRF54L15/.../Altium Designer files/nRF54L15_qgaa_4L_config1.PcbDoc` vào `Hardware/`, đổi tên `BLE_EnvSensor.PcbDoc`.
2. Trong panel **Projects**, chuột phải project → **Add Existing to Project** → chọn file vừa copy.
3. Mở PCB, nhìn tổng thể: bo reference khoảng 13 × 15 mm, gồm U1, L1, FB1, C1–C12, L2–L4, X1, X2 và đường RF.
4. Ghép linh kiện PCB với schematic của mình: **Project → Component Links…** → **Add Pairs Matched By** → chọn **Designator** → **Perform Update**. Sau bước này Altium hiểu U1 trên PCB chính là U1 trong schematic.
5. **Design → Update PCB Document BLE_EnvSensor.PcbDoc** → hộp thoại Engineering Change Order (ECO):
   - **Validate Changes**: kiểm tra tất cả có dấu tích xanh.
   - **Execute Changes**: Altium thêm BME280, anten, pin, J1, LED, pull-up… vào PCB (đặt bên ngoài bo, trong một "Room").
   - Nếu ECO muốn **xóa** linh kiện Nordic (do chưa ghép được), dừng lại, quay về bước 4.
6. Xóa Room tự tạo nếu không dùng (chọn Room → Delete) để tránh luật Room ràng buộc vị trí.

---

## Bước 2. Nạp stack-up JLC04161H-1080

1. **Design → Layer Stack Manager**.
2. **File → Load Stackup from File** (tùy bản: biểu tượng menu hoặc chuột phải) → chọn `Docs/07_Stackup_JLCPCB/_full_repo/altium_stackups/jlcpcb_4L_1.6mm_outer1oz_inner0.5oz_JLC04161H-1080.stackupx`.
3. Kiểm tra bảng: Top 0,035 / Dielectric 1 0,0764 (εr 3,91) / Inner 1 0,0152 / Dielectric 2 1,265 / Inner 2 0,0152 / Dielectric 3 0,0764 / Bottom 0,035 mm. Tổng ≈ 1,6 mm.
4. Đặt tên lớp cho dễ đọc: Inner Layer 1 → `GND`, Inner Layer 2 → `PWR`.
5. **Không bấm vào ô Weight của lớp đồng** (Altium sẽ đổi độ dày về giá trị danh định, sai lệch với dữ liệu JLCPCB).
6. **Tab Impedance → Add Impedance Profile:**
   - Type: Single-Ended, **Coplanar** (bật tùy chọn coplanar).
   - Target Impedance: 50 Ω.
   - Top Layer: Ref Layer = Inner Layer 1 (`GND`). Gap = 0,15 mm.
   - Đọc Width Altium tính ra. Kỳ vọng **0,11–0,13 mm**, khớp với `Calc/CPWG_50ohm.md` (W = 0,12 mm). Nếu lệch nhiều, kiểm tra lại εr và độ dày solder mask trong stack-up.
   - Đặt tên profile `RF_50R_CPWG`.
7. Lưu, đóng Layer Stack Manager.

**Lưu ý:** layout Nordic có thể được vẽ cho stack-up khác. Sau khi nạp stack-up mới, **đường RF trong cụm Nordic vẫn giữ độ rộng cũ**. Đoạn RF của mình (từ đầu ra matching Nordic đến anten) phải vẽ lại theo W = 0,12 mm. Với đoạn rất ngắn bên trong cụm matching (vài trăm µm giữa các linh kiện 0201), ảnh hưởng không đáng kể.

---

## Bước 3. Vẽ hình dạng bo

1. Chọn lớp **Mechanical 1** (hoặc lớp "Board Outline" nếu có).
2. **Place → Line**, vẽ hình chữ nhật 25 × 35 mm. Mẹo: đặt gốc tọa độ tại góc dưới trái (**Edit → Origin → Set**), dùng `J, L` (Jump to Location) để nhập tọa độ chính xác.
3. Bo góc bán kính 1 mm: **Place → Arc** ở 4 góc, hoặc vẽ outline với **Fillet**.
4. Chọn toàn bộ outline → **Design → Board Shape → Define Board Shape from Selected Objects**.
5. (Tùy chọn) Lỗ bắt vít: **Place → Pad**, đặt kích thước lỗ, bỏ "Plated" nếu là lỗ không mạ. Bo 25 × 35 mm thường không cần lỗ vít; có thể giữ bằng keo hoặc khe.

**Quyết định bố cục trước khi đặt linh kiện:**

```
  ┌──────────────── 25 mm ────────────────┐
  │ [ANT1] ░░ vùng keep-out ░░            │  ← đầu bo phía anten (góc)
  │ ░░░░░░░░░░░░░                         │
  │──── mép GND, hàng via ────            │
  │ C20 L20 C21  ── RF 50 Ω ──┐            │
  │                    [cụm Nordic: U1,   │ 35 mm
  │                     X1, X2, L1, ...]  │
  │   (BME280 ở mép,           [J1 TC2030]│
  │    xa U1/L1)                          │
  │                    (đế CR2032 ở BOTTOM │
  │                     chiếm phần còn lại)│
  └───────────────────────────────────────┘
```

Đế CR2032 có đường kính khoảng 20 mm, đặt ở **mặt dưới**, **xa anten nhất có thể**. Các linh kiện còn lại ở **mặt trên** (JLCPCB lắp ráp một mặt rẻ hơn hai mặt; đế pin có thể hàn tay).

---

## Bước 4. Thiết lập luật thiết kế (Design Rules)

**Design → Rules…** Luật là "hợp đồng" giữa bạn và nhà sản xuất. DRC chỉ có ý nghĩa khi luật đúng với năng lực của nhà sản xuất.

> Kiểm tra lại năng lực hiện tại trên trang **JLCPCB Capabilities** (mục "Multi-layer"). Giá trị dưới đây là giá trị an toàn, không phải giới hạn tối thiểu.

| Luật (mục trong Rules) | Phạm vi | Giá trị | Lý do |
|---|---|---|---|
| Electrical → Clearance | All – All | 0,1 mm | JLCPCB 4 lớp cho phép ≈ 0,09 mm, để dư |
| Electrical → Clearance | InNetClass('RF_50R') – All | 0,15 mm | Khe G của CPWG |
| Routing → Width | All | min 0,1 / pref 0,15 / max 1 mm | |
| Routing → Width | InNet('VDD') hoặc net class nguồn | pref 0,3 mm | Dòng đỉnh vài mA, rộng để giảm cảm kháng |
| Routing → Width | InNetClass('RF_50R') | min = pref = max = **0,12 mm** | Khóa đúng W để không vẽ nhầm |
| Routing → Routing Via Style | All | đường kính 0,45 mm / lỗ 0,25 mm | |
| Routing → Routing Via Style | gần U1 (nếu cần) | 0,3 / 0,15 mm | Chỉ khi reference Nordic dùng; kiểm tra phí phát sinh |
| Manufacturing → Hole Size | All | 0,15–6,3 mm | |
| Manufacturing → Minimum Annular Ring | All | 0,1 mm | |
| Manufacturing → Silk to Solder Mask Clearance | All | 0,05 mm | |
| Plane → Polygon Connect Style | All | Relief, 2 nhánh, 0,2 mm | Dễ hàn |
| Plane → Polygon Connect Style | Pad GND của cụm RF và tụ decoupling | **Direct Connect** | Giảm cảm kháng nối GND |

**Cách tạo luật có phạm vi riêng:** chuột phải nhóm luật → **New Rule** → ở "Where The First Object Matches" chọn **Net Class** → `RF_50R`. Luật cụ thể hơn phải có **Priority** cao hơn luật chung (nút Priorities ở góc dưới).

**Vùng cấm anten:** dùng **Place → Keepout → Solid Region** trên lớp **Keep-Out** (hoặc trên từng lớp đồng với tùy chọn keepout) phủ toàn vùng clearance của anten. Sau đó tạo **Polygon Pour Cutout** (Place → Polygon Pour Cutout) trên **từng lớp** TOP, GND, PWR, BOTTOM để chắc chắn không đổ đồng vào. Pad anten thì nằm trong vùng này nên đặt keepout sao cho không chặn pad (hoặc chỉ dùng polygon cutout).

---

## Bước 5. Đặt linh kiện (placement)

Thứ tự ưu tiên: **cố định trước, nhạy cảm trước, còn lại sau**.

1. **Anten ANT1:** đặt ở góc đã chọn, đúng hướng như bo đánh giá Johanson (chân Feed hướng vào vùng GND). Khóa vị trí (thuộc tính **Locked**).
2. **Cụm Nordic:** chọn toàn bộ cụm (U1 và linh kiện xung quanh cùng đường dây, via) → kéo **cả cụm** đến vị trí sao cho đầu ra RF hướng về anten, khoảng cách ngắn nhất. **Không di chuyển từng linh kiện trong cụm.** Khóa lại.
3. **C20, L20, C21:** đặt sát mép vùng GND, ngay trước chân Feed anten, theo bố cục bo đánh giá Johanson.
4. **Đế pin BT1:** đổi sang mặt dưới (khi đang kéo, nhấn `L` để lật sang Bottom). Đặt ở đầu bo xa anten.
5. **C3 10 µF (nếu không nằm trong cụm Nordic):** đặt giữa đế pin và cụm nRF.
6. **BME280 U2 + C22, C23:** đặt gần mép bo, xa U1 và L1 (≥ 8–10 mm nếu được). Tụ C22, C23 sát chân VDD/VDDIO.
7. **R1, R2 (pull-up I²C):** đặt giữa U1 và U2, ở đâu cũng được.
8. **J1 TC2030:** đặt ở vị trí dễ ép cáp, trên mặt TOP, xung quanh trống (không linh kiện trong vùng keep-out của footprint, kể cả mặt sau nếu cáp có chốt). Đặt gần U1 để đường SWD ngắn.
9. **LED D1, R3:** gần mép để nhìn thấy.
10. Xem **3D** (`3`): kiểm tra không có linh kiện chồng nhau, đế pin không đè lên linh kiện mặt dưới.

---

## Bước 6. Đi dây (routing)

### 6.1. Đường RF 50 Ω (đi đầu tiên)

1. Bắt đầu từ đầu ra mạng matching Nordic. **Route → Interactive Routing** (`Ctrl+W`), nhấn `Tab` kiểm tra Width = 0,12 mm (luật đã khóa).
2. Đi thẳng đến C20, rồi C21, rồi pad Feed anten. **Không via, không đổi lớp, không nhánh rẽ.**
3. Góc rẽ dùng 45° hoặc cung (nhấn `Shift+Space` để đổi kiểu góc khi đi dây). Tránh góc 90°.
4. Đổ đồng GND trên TOP (bước 7) với clearance 0,15 mm sẽ tự tạo GND đồng phẳng hai bên.
5. Kiểm tra: Inner 1 (`GND`) **liền mạch** bên dưới toàn bộ đường RF, không có khe, không có đường nào cắt qua.

### 6.2. Nguồn

1. Inner 2 (`PWR`): đổ polygon net `VDD` cho cả bo (trừ vùng anten).
2. Từ đế pin (BOTTOM): nối cực + vào `VDD` bằng 2–3 via (giảm điện trở/cảm kháng), cực − vào `GND`.
3. **Thứ tự dòng điện qua tụ decoupling:** nguồn đi đến tụ trước rồi mới vào chân IC. Nếu cụm Nordic đã có sẵn thì giữ nguyên.
4. BME280: via từ `VDD` (Inner 2) lên pad tụ C22/C23, rồi đến chân VDD/VDDIO.

### 6.3. Tín hiệu I²C, SWD, LED

1. Đi dây trên TOP; nếu phải đổi lớp, dùng BOTTOM. **Không đi trên Inner 1** (để GND liền mạch).
2. SCL, SDA đi song song, độ rộng 0,15 mm, tránh xa thạch anh và vùng RF.
3. SWDIO, SWDCLK, nRESET từ U1 đến J1, ngắn, không đi bên dưới thạch anh.

### 6.4. GND

1. Mỗi pad GND của linh kiện có **via GND riêng** đặt sát pad (đường về GND ngắn nhất qua Inner 1).
2. Pad giữa U1 (pin 53): mảng via xuống GND (như reference Nordic, thường 9 via trở lên).
3. **C9:** via GND xuống BOTTOM, trên Inner 1 có **vùng trống** quanh via (Nordic note). Nếu copy từ layout Nordic, kiểm tra vùng này vẫn còn sau khi đổ polygon (xem bước 7).
4. **C6:** GND chỉ nối với pin 35 trên TOP, pin 35 chỉ nối pad giữa. Không để polygon TOP nối trực tiếp vào pad GND của C6 (dùng Polygon Pour Cutout nhỏ quanh pad nếu cần, giống reference).

---

## Bước 7. Đổ đồng (polygon pour)

1. **Place → Polygon Pour**, trên từng lớp:
   - TOP: net `GND`, bao toàn bo, Pour Over All Same Net Objects, **Remove Dead Copper** bật.
   - Inner 1: net `GND`, toàn bo.
   - Inner 2: net `VDD`, toàn bo. (Hoặc GND nếu muốn hai mặt phẳng GND; nhưng VDD ở đây giúp đi nguồn dễ.)
   - BOTTOM: net `GND`, toàn bo.
2. Mọi polygon **trừ vùng keep-out anten** (đã có Polygon Pour Cutout).
3. Thứ tự đổ: **Tools → Polygon Pours → Polygon Manager** → chỉnh "Pour Order", rồi **Repour All**.
4. Kiểm tra trên Inner 1: không có "đảo" bị cắt rời, không có khe dưới đường RF.

---

## Bước 8. Via stitching

**Vì sao:** các mảng đồng GND ở các lớp chỉ cùng điện thế ở tần số thấp. Ở 2,4 GHz, nếu chỉ nối ở vài điểm, giữa các điểm nối xuất hiện điện áp và đồng GND trở thành anten phụ. Via đặt dày giữ các lớp GND cùng điện thế.

**Khoảng cách:** ≤ λ/20. Với εeff ≈ 2,8: λ ≈ 73 mm → λ/20 ≈ 3,6 mm. Dự án chọn **≤ 1,5 mm** dọc đường RF (theo `Calc/CPWG_50ohm.md`) và khoảng 2–3 mm trên phần còn lại.

1. **Dọc đường RF:** **Tools → Via Stitching/Shielding → Add Shielding to Net** chọn net RF, hoặc đặt via tay hai bên, cách mép đồng GND khoảng 0,3–0,5 mm, bước ≤ 1,5 mm.
2. **Toàn bo:** **Tools → Via Stitching/Shielding → Add Stitching to Net** → net `GND`, Grid 2–3 mm, via 0,45/0,25 mm.
3. **Dọc mép GND phía anten:** hàng via dày (như bo đánh giá Johanson).
4. **Viền bo:** một hàng via quanh mép bo.
5. Xóa via stitching rơi vào vùng anten, pad J1, dưới thạch anh (nếu có).

---

## Bước 9. Silkscreen

1. Designator đặt gần linh kiện, không đè lên pad (cỡ chữ 0,6–0,8 mm, nét 0,1–0,15 mm). Linh kiện 0201 quá nhỏ có thể bỏ designator, chỉ ghi trên bản vẽ lắp ráp.
2. Ghi: tên dự án, phiên bản (v1.0), ngày, dấu cực **+** cạnh đế pin, chiều chân 1 của U1, U2, J1.
3. Ghi chú "J1 SWD (TC2030)" cạnh J1.
4. **Không có silkscreen trong vùng anten** (mực in cũng là điện môi, ảnh hưởng nhỏ nhưng nên tránh).

---

## Bước 10. DRC và kiểm tra cuối

1. **Tools → Design Rule Check** → **Run Design Rule Check**. Đọc báo cáo.
2. Sửa đến khi **0 vi phạm**, hoặc mỗi vi phạm còn lại có lý do chính đáng (ví dụ luật silkscreen với linh kiện 0201 của Nordic) và ghi vào báo cáo.
3. Lưu báo cáo DRC vào `Output/03_ERC_DRC_Reports/`.
4. Kiểm tra bằng mắt theo `Design/04_Layout_Checklist.md` và checklist trong chương 07.
5. **Commit** lên Git sau khi DRC sạch.
