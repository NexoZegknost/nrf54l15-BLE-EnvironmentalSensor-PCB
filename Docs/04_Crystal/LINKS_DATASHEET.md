# Datasheet thạch anh (tải về thư mục này)

Theo Reference Layout nRF54L15-QGAA của Nordic: X1 32,768 kHz gói 2012, CL 9 pF, ±20 ppm; X2 32 MHz gói 2016, CL 8 pF, ±40 ppm.

| Vị trí | Mã đề xuất | Ghi chú | Datasheet |
|---|---|---|---|
| X1 32,768 kHz | TXC **9HT11-32.768KDZC-T** | 2,0×1,2 mm, CL 9 pF (chữ C), ±20 ppm (chữ D), ESR ≤ 90 kΩ. Không dùng bản KDZF (12,5 pF) | https://www.mouser.com/datasheet/2/417/9ht11-5889.pdf |
| X2 32 MHz (**đã chọn**) | Kyocera **CX2016DB32000D0FLJCC** (LCSC C1985268) | Cùng dòng CX2016DB với reference BOM Nordic (CX2016DB32000D0WZRC1): gói 2016, CL 8 pF, ESR ≤ 60 Ω, ±10 ppm + ±15 ppm (–30…+85 °C), tốt hơn mức ±40 ppm của reference | https://www.mouser.com/datasheet/2/40/cx2016db_e-1153960.pdf |
| X2 (không dùng) | Abracon ABM12W-32.0000MHZ-8-J1Z-T3 | Gói 1612 (1,6×1,2 mm), không khớp footprint XTAL_2016 của reference layout | |

Nguồn mã: https://devzone.nordicsemi.com/f/nordic-q-a/125379/request-for-crystal-part-numbers-for-nrf54l15---reference-layout
Việc còn lại: kiểm tra tồn kho trên LCSC/JLCPCB, đổi mã tương đương nếu hết (giữ gói, CL, ESR, drive level).
