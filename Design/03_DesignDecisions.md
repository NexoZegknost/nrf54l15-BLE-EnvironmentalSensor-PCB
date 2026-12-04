# Quyết định thiết kế (ghi lại để đưa vào báo cáo)

## 1. Cấu hình nguồn
- Nordic Circuit Configuration 1: VDD 1,8–3,6 V, DC/DC bật (L1 4,7 µH nối DCC).
- CR2032 (3,0 V danh định, ~2,0 V khi cạn) nối thẳng VDD → không cần LDO/Buck ngoài.
- BME280: VDD và VDDIO cùng nối VDD (1,71–3,6 V).

## 2. Thạch anh
- HFXO 32 MHz (X2, 2016, Cl = 8 pF), LFXO 32,768 kHz (X1, 2012, Cl = 9 pF).
- Dùng tụ tải nội của nRF54L15 (không có tụ ngoài trong reference BOM).
- Đặt sát XC1/XC2 và XL1/XL2, không đi tín hiệu khác dưới thạch anh.

## 3. Giao tiếp cảm biến
- I²C qua TWIM2x (port P1): SCL = P1.11, SDA = P1.12 (SCL bắt buộc là chân clock – Datasheet mục 10.1.2).
- BME280: CSB → VDDIO (chọn I²C), SDO → GND (địa chỉ 0x76).

## 4. RF & antenna
- Giữ nguyên mạng matching của Nordic (L2–L4, C6, C9, C11) → đầu ra 50 Ω.
- Đường 50 Ω CPWG trên TOP, tham chiếu GND ở Inner 1 (prepreg 1080, 76 µm, εr 3,91).
- Chừa vị trí 3 linh kiện (series–shunt–series) trước antenna để tinh chỉnh.
- Ghi chú bắt buộc của Nordic: C6 chỉ nối GND tại chân 35 trên lớp TOP; C9 chỉ nối GND lớp BOTTOM; chân 35 chỉ nối pad giữa dưới IC.

## 5. Stack-up
- JLCPCB JLC04161H-1080, 4 lớp 1,6 mm: TOP (sig/RF) – GND – PWR/sig – BOTTOM.

## 6. Các điểm còn mở
- [ ] Xác nhận tồn kho nRF54L15-QGAA, thạch anh 32,768 kHz, đế pin
- [ ] Chiều rộng/khe CPWG sau khi tính Saturn
- [ ] Vị trí antenna (góc/cạnh bo) và kích thước keep-out
