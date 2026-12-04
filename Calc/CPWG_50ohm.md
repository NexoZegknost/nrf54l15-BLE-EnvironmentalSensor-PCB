# Tính đường truyền RF 50 Ω (CPWG – Coplanar Waveguide with Ground)

## Thông số đầu vào (lấy từ file stack-up `JLC04161H-1080.stackupx`)
| Thông số | Giá trị |
|---|---|
| Lớp tín hiệu | TOP (đồng 1 oz, t = 0,035 mm) |
| Lớp tham chiếu | Inner 1 = GND |
| Chiều dày điện môi H (prepreg 1080) | 0,0764 mm |
| εr prepreg | 3,91 (tan δ 0,02) |
| Solder mask | 0,0152 mm, εr 3,8 |
| Tần số | 2,45 GHz |

## Kết quả

**Chọn: W = 0,12 mm, G = 0,15 mm → Z0 ≈ 50 Ω** (có solder mask, εeff ≈ 2,8).

| W (mm) | G (mm) | Công thức (t = 0, không mask) | Mô phỏng 2D, không mask | Mô phỏng 2D, có mask |
|---|---|---|---|---|
| 0,11 | 0,15 | – | ≈ 55 Ω | ≈ 52 Ω |
| **0,12** | **0,15** | – | ≈ 53 Ω | **≈ 49–50 Ω** |
| 0,12 | 0,10 | – | ≈ 51 Ω | ≈ 48 Ω |
| 0,13 | 0,10 | 55,7 Ω | 50,6 Ω | 47,8 Ω |
| Microstrip 0,14 | (không có GND đồng phẳng) | – | 51,9 Ω | 49,6 Ω |

Phương pháp:
1. Công thức giải tích CPWG (conformal mapping, Wadell) – bỏ qua độ dày đồng và solder mask nên cho Z0 cao hơn thực tế khoảng 4–6 Ω.
2. Bộ giải trường tĩnh 2D sai phân hữu hạn (`Calc/cpwg_fd_solver.py`), có tính độ dày đồng 35 µm và lớp solder mask. Lưới 0,8–2,5 µm; sai số hội tụ lưới khoảng ±1,5 Ω.

Lý do chọn G = 0,15 mm: lớn hơn nhiều so với khoảng cách tối thiểu 0,09–0,1 mm của JLCPCB 4 lớp, nên Z0 ít nhạy với sai số chế tạo; khi G ≥ ~2H thì Z0 gần như không đổi theo G.

## Kiểm tra lại trong Altium
Layer Stack Manager → Impedance → Add → Single-ended, chọn **Coplanar** (Top Layer, Ref: Inner Layer 1), Target 50 Ω, Gap 0,15 mm → đọc W Altium tính ra (kỳ vọng 0,11–0,13 mm). Có thể đối chiếu thêm bằng JLCPCB Impedance Calculator (JLC04161H-1080, Coplanar Single-ended).

## Quy tắc layout cho đường RF
- Đường RF trên TOP, không đổi lớp, không via; ngắn nhất có thể (từ matching Nordic đến cụm matching antenna).
- GND đồng phẳng hai bên cách đều G = 0,15 mm, Inner 1 GND liền mạch dưới đường.
- Via stitching hai bên đường, bước ≤ 1,5 mm (λ/20 ở 2,45 GHz với εeff 2,8 ≈ 3,6 mm).
- Bo cong 45° hoặc cung tròn, không góc 90°.
