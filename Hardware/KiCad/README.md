# Project KiCad: BLE_EnvSensor

Schematic 3 sheet (nRF54L15 + BME280 + CR2032 + Tag-Connect) dựng theo `Hardware/SCHEMATIC_WIRING.md`.
File được sinh bằng script (`tools/gen_schematic.py`) theo định dạng KiCad 7, mở được bằng KiCad 7, 8 và 9.

## Mở project trên máy bạn

1. Cài **KiCad 9** (https://www.kicad.org/download/windows/), cài đầy đủ thư viện symbol/footprint mặc định.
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
| `BLE_EnvSensor.pretty/` | Footprint QFN52 6x6 mm, pitch 0,4 mm, EP 4,7 mm (datasheet bảng 84) |
| `BLE_EnvSensor_schematic.pdf` | Bản in schematic |
| `tools/` | Script sinh schematic, footprint, và kiểm tra netlist |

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

## Việc còn lại

- [x] **Footprint BT1** (`BLE_EnvSensor:BatteryHolder_LianXin_BS-CR2032-8`) đã vẽ theo bản vẽ trong
  `Docs/05_Power_CR2032/BS-CR2032-8_LianXin_C7498149.pdf`. Cực tính suy ra từ bản vẽ (pad 1 = +, tab rộng 2,8 mm;
  pad 2 = −, tab hẹp 1,8 mm). **Cần đối chiếu** với footprint LCSC/EasyEDA của C7498149 trước khi đặt mạch.
- [ ] Kiểm tra lại footprint QFN52 với file PCB Nordic (`Docs/01_nRF54L15/.../nRF54L15_qgaa_4L_config1.PcbDoc`)
  trước khi layout, đặc biệt kích thước pad và via trong pad giữa.
- [ ] Layout 4 lớp theo `Design/04_Layout_Checklist.md` (stackup JLC04161H-1080).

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
