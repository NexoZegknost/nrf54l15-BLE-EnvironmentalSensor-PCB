# Tính đường truyền RF 50 Ω (CPWG – Coplanar Waveguide with Ground)

## Thông số đầu vào (stack-up JLC04161H-1080)
| Thông số | Giá trị |
|---|---|
| Lớp tín hiệu | TOP (đồng 1 oz, t = 0,035 mm) |
| Lớp tham chiếu | Inner 1 = GND |
| Chiều dày điện môi H (prepreg 1080) | 0,0764 mm |
| εr | 3,91 |
| Solder mask | ~0,015 mm, εr ≈ 3,8 |
| Tần số | 2,45 GHz |

## Kết quả (điền sau khi tính trên Saturn PCB Toolkit → Conductor Impedance → CPWG)
| Trace width W (mm) | Gap G (mm) | Z0 (Ω) | Ghi chú |
|---|---|---|---|
| | | | |

- Đối chiếu thêm bằng JLCPCB Impedance Calculator (Coplanar Single-ended, có GND).
- Ảnh chụp màn hình lưu ở `Calc/Saturn_Screenshots/`.
- Nhập W/G vào Altium: Layer Stack Manager → Impedance → thêm profile 50 Ω CPWG.
