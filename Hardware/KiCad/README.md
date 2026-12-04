# Project KiCad: BLE_EnvSensor

Schematic 3 sheet (nRF54L15 + BME280 + CR2032 + Tag-Connect) dựng theo `Hardware/SCHEMATIC_WIRING.md`,
và PCB 4 lớp 25 × 35 mm (`BLE_EnvSensor.kicad_pcb`).
File được sinh bằng script (`tools/gen_schematic.py`) theo định dạng KiCad 7, mở được bằng KiCad 7, 8 và 9.

## Mở project trên máy bạn

1. Cài **KiCad 9 hoặc 10** (https://www.kicad.org/download/windows/), cài đầy đủ thư viện symbol/footprint mặc định.
2. `git pull`, mở `Hardware/KiCad/BLE_EnvSensor.kicad_pro`.
3. Mở Schematic Editor. Nếu KiCad hỏi nâng cấp định dạng file, chọn **Yes**/**Save** (lưu sang định dạng KiCad 9).
4. **Inspect → Electrical Rules Checker → Run ERC**. Kết quả mong đợi: 0 error. Có thể có vài warning về
   "lib symbol mismatch" nếu thư viện KiCad 9 trên máy bạn khác bản 7 dùng để sinh file: bấm chuột phải
   symbol → *Update symbol from library*, hoặc bỏ qua (không ảnh hưởng netlist).
5. Thư viện project (`BLE_EnvSensor.kicad_sym`, `BLE_EnvSensor.pretty`) đã được khai báo trong
   `sym-lib-table` và `fp-lib-table` của project, không cần thêm tay.

## Cấu trúc

| File | Nội dung |
|---|---|
| `BLE_EnvSensor.kicad_sch` | Sheet gốc, chứa 3 sheet con |
| `01_MCU_RF.kicad_sch` | U1 nRF54L15-QGAA, decoupling, DC/DC (L1, FB1), X1/X2, matching Nordic L2-L4/C6/C9/C11, matching anten C20/L20/L21, ANT1 |
| `02_Sensor.kicad_sch` | U2 BME280 (I2C 0x76), C22/C23, pull-up R1/R2, LED D1 + R3 |
| `03_Power_Debug.kicad_sch` | BT1 CR2032, PWR_FLAG, J1 Tag-Connect TC2030-NL (DNP) |
| `BLE_EnvSensor.kicad_sym` | Symbol nRF54L15-QGAA (53 chân, theo datasheet bảng 80) |
| `BLE_EnvSensor.kicad_pcb` | PCB 4 lớp, stackup JLC04161H-1080 |
| `BLE_EnvSensor.pretty/` | Footprint lấy từ layout tham chiếu Nordic (QFN52, tụ/cuộn 0201, thạch anh) và đế pin BS-CR2032-8 |
| `fab/` | Gerber + khoan (`BLE_EnvSensor_gerber_JLC.zip`), file vị trí linh kiện, ảnh xem trước các lớp |
| `BLE_EnvSensor_schematic.pdf` | Bản in schematic |
| `tools/` | Script sinh schematic, footprint, PCB và kiểm tra netlist |

Net nối giữa các sheet bằng **global label** (`I2C_SCL`, `I2C_SDA`, `LED`, `SWDIO`, `SWDCLK`, `NRESET`, `SWO`)
và power symbol `VDD`/`GND`.

## Thư viện project

Ngoài nRF54L15, project giữ bản sao của `Crystal_GND24`, `LED`, `Battery_Cell`, `BME280` trong `BLE_EnvSensor.kicad_sym`
để ERC không báo "symbol doesn't match library" khi mở bằng phiên bản KiCad khác. Trong bản sao BME280, chân SDO
đặt kiểu *passive* (ở chế độ I2C nó chỉ là chân chọn địa chỉ nối GND), tránh cảnh báo bidirectional nối power output.
Chân nRESET/SWDCLK của nRF54L15 đặt kiểu *bidirectional* (có pull nội, J1 là DNP nên không có nguồn kéo ngoài).

## Đã kiểm tra

- Xuất netlist bằng `kicad-cli` và so với bảng net ở mục 4 của `SCHEMATIC_WIRING.md`:
  32 linh kiện, 23 net khớp 100 %, 29 chân GPIO không dùng có dấu no-connect.
- Bản `kicad-cli` 7 trên máy chủ chưa có lệnh ERC, nên **ERC cần chạy trên KiCad 9 của bạn** (bước 4 ở trên).

## PCB

| Mục | Giá trị |
|---|---|
| Kích thước | 25 × 35 mm, bo góc R1, dày 1,6 mm |
| Stackup | JLC04161H-1080: F.Cu / PP 1080 0,0764 mm / **In1 = GND** / core 1,265 mm / **In2 = VDD** / PP 1080 / B.Cu |
| F.Cu | Linh kiện + RF. Đổ GND |
| B.Cu | Đế pin CR2032 (BT1), vài đường nối tắt. Đổ GND |
| RF 50 Ω | CPWG trên F.Cu: W 0,12 mm, gap 0,15 mm (clearance của vùng đổ GND), mặt phẳng tham chiếu In1 |
| Rule | Track/clearance tối thiểu 0,125 mm, via 0,45/0,2 mm (netclass `RF_50R` clearance 0,15, `Power` 0,3 mm) |

Bố trí:
- **Khối nRF54L15** (U1, decoupling, DC/DC L1/FB1, X1, X2, matching L2–L4/C6/C9/C11) được nhập nguyên từ layout
  tham chiếu của Nordic (`nRF54L15_qgaa_4L_config1.PcbDoc`) rồi xoay 90°, giữ nguyên vị trí, đường và via.
- **Anten** ANT1 ở góc trên bên phải, vùng cấm đồng 6,5 × 6,5 mm trên cả 4 lớp (rule area: không đổ đồng, không via, không track).
  Mạch match chữ T C20 / L20 / L21 sát chân feed, hàng via GND khâu hai bên đường RF.
- **BME280** (U2) ở mép trái, xa U1 và xa đế pin để giảm ảnh hưởng nhiệt. R1/R2 pull-up, C22/C23 sát chân.
- **LED** D1 + R3 góc trên bên trái. **Tag-Connect J1** (TC2030-NL) bên phải U1, chỉ là pad, không hàn linh kiện.
- **CR2032** BT1 ở mặt dưới: cực + (pad 1) nối 3 via xuống mặt phẳng VDD (In2); cực − (pad 2) nối GND.
- Via GND khâu dọc viền board, quanh vùng anten và quanh đường RF.

Kết quả DRC trên máy chủ (`tools/finish_pcb.py`): **0 lỗi về clearance, track, via, cạnh board; 0 chân chưa nối**.
Chỉ còn 12 thông báo `lib_footprint_issues` do môi trường không có bảng thư viện KiCad toàn cục, trên máy bạn sẽ không có.

### Bạn cần kiểm tra trên máy

1. Mở `BLE_EnvSensor.kicad_pcb` bằng KiCad 10, **Inspect → Design Rules Checker → Run DRC**. Nếu có cảnh báo
   "footprint doesn't match library" thì bỏ qua hoặc *Update footprint from library*.
2. **Tools → Update PCB from Schematic (F8)**: phải báo không có thay đổi nào. Nếu có, chụp lại cho Claude.
3. **View → 3D Viewer**: xem tổng thể, nhất là đế pin ở mặt dưới (chưa có model 3D riêng cho BS-CR2032-8).
4. **Đế pin BT1**: đối chiếu cực tính và vị trí 2 chốt định vị với footprint EasyEDA của LCSC C7498149.
5. **Trở kháng**: nhập stackup vào JLCPCB Impedance Calculator (CPWG, W 0,12 / gap 0,15, lớp tham chiếu In1) để xác nhận ~50 Ω.
6. **Match anten** C20/L20/L21 lấy theo eval board Johanson; giá trị thật cần chỉnh bằng VNA sau khi có mạch.
7. Silkscreen: mọi ref cùng cỡ 0,7 mm, đặt sát linh kiện, không đè pad, via hay ref khác (DRC `silk_overlap`,
   `silk_over_copper` = 0). Các tụ/cuộn 0201 trong khối Nordic và mạch match anten không đủ chỗ nên ẩn ref trên
   silkscreen. Ref của chúng vẫn nằm trên lớp F.Fab: bật lớp F.Fab trong KiCad hoặc in bản vẽ lắp ráp để tra vị trí.
8. Khi đặt JLC: upload `fab/BLE_EnvSensor_gerber_JLC.zip`, chọn 4 layers, stackup **JLC04161H-1080**, 1,6 mm,
   bật *Impedance control*.

### Sinh lại PCB

```bash
cd Hardware/KiCad/tools
/usr/bin/python3 clean_lib_silk.py # (một lần) dọn silk các footprint lấy từ Nordic
/usr/bin/python3 build_pcb.py      # dựng board từ netlist.net + layout Nordic (tools/nordic_ref.kicad_pcb)
/usr/bin/python3 finish_pcb.py     # đổ đồng + chạy DRC -> ../drc_report.txt
```

`pcbnew` chỉ chạy với Python hệ thống (`/usr/bin/python3`). Giống schematic: sau khi bạn sửa tay PCB thì
**đừng chạy lại `build_pcb.py`**, nó sẽ ghi đè file.

## Việc còn lại

- [x] **Footprint BT1** (`BLE_EnvSensor:BatteryHolder_LianXin_BS-CR2032-8`) đã vẽ theo bản vẽ trong
  `Docs/05_Power_CR2032/BS-CR2032-8_LianXin_C7498149.pdf`. Cực tính suy ra từ bản vẽ (pad 1 = +, tab rộng 2,8 mm;
  pad 2 = −, tab hẹp 1,8 mm). **Cần đối chiếu** với footprint LCSC/EasyEDA của C7498149 trước khi đặt mạch.
- [x] Footprint QFN52 và khối RF lấy thẳng từ file PCB Nordic (`tools/export_nordic_fp.py`).
- [x] Layout 4 lớp (stackup JLC04161H-1080), xem mục PCB.
- [ ] Bạn chạy DRC trên KiCad 10 và kiểm tra các mục ở trên.

## Sinh lại file

```bash
cd Hardware/KiCad/tools
python3 gen_schematic.py          # cần thư viện symbol KiCad (mặc định /usr/share/kicad/symbols)
python3 gen_footprints.py
kicad-cli sch export netlist -o /tmp/out.net ../BLE_EnvSensor.kicad_sch && python3 check_netlist.py /tmp/out.net
```

Sau khi bạn bắt đầu sửa tay trong KiCad, **đừng chạy lại `gen_schematic.py`** vì nó ghi đè các file `.kicad_sch`.

## Nếu vẫn cần nộp bằng Altium
Altium 21 nhập được project KiCad: **File → Import Wizard → KiCad Design Files**, chọn `BLE_EnvSensor.kicad_pro`.
