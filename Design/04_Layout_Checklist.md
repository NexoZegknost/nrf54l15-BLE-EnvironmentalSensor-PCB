# Checklist Layout

## Trước khi đi dây
- [ ] Nạp stack-up `Docs/07_Stackup_JLCPCB/*JLC04161H-1080.stackupx`
- [ ] Vẽ outline 25 × 35 mm, bo góc, lỗ (nếu có)
- [ ] Đặt antenna ở cạnh/góc bo, vẽ keep-out (không đồng mọi lớp) theo datasheet Johanson
- [ ] Copy cụm U1 + matching + thạch anh theo reference layout Nordic
- [ ] Rule: clearance, width, via (theo năng lực JLCPCB), rule riêng cho net RF

## Đi dây
- [ ] RF 50 Ω CPWG ngắn, thẳng, không via; via stitching 2 bên
- [ ] Tụ decoupling sát chân VDD, đi qua tụ rồi mới vào chân
- [ ] Thạch anh sát chân, GND bao quanh, không đi tín hiệu bên dưới
- [ ] Pad giữa U1: mảng via xuống GND
- [ ] Inner 1 = GND liền mạch, không cắt dưới đường RF
- [ ] Via stitching quanh viền bo

## Kiểm tra
- [ ] ERC sạch (lưu report vào Output/03_ERC_DRC_Reports)
- [ ] DRC sạch
- [ ] 3D: không va chạm, đế pin/antenna đúng chiều
- [ ] Xuất Gerber, Drill, BOM, Pick & Place qua OutJob
