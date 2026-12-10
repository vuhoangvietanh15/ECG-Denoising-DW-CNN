# Hướng dẫn hàn chân, nối mạch và chạy demo ESP32 + AD8232 ECG

Tài liệu này bám đúng danh sách 7 món trong [DANH_SACH_LINH_KIEN_TIEP_KIEM_DEMO_ESP32_ECG.md](DANH_SACH_LINH_KIEN_TIEP_KIEM_DEMO_ESP32_ECG.md) và định nghĩa chân của firmware hiện tại tại [esp32_ecg_dwcnn.ino](esp32_deployment/esp32_ecg_dwcnn/esp32_ecg_dwcnn.ino).

---

## 0. Mở nhanh các file sơ đồ

| Mục đích | File PNG (xem ngay) | File SVG (zoom không vỡ nét) | File sửa được (draw.io) |
|---|---|---|---|
| **Sơ đồ chính (Kiểu A — khuyên dùng)** | [esp32_ad8232_wiring_main.png](esp32_deployment/wiring_diagrams/esp32_ad8232_wiring_main.png) | [esp32_ad8232_wiring_main.svg](esp32_deployment/wiring_diagrams/esp32_ad8232_wiring_main.svg) | [esp32_ad8232_wiring.drawio](esp32_deployment/wiring_diagrams/esp32_ad8232_wiring.drawio) |
| **Kiểu B (cắm chung board trắng) & Hàn Header** | [esp32_ad8232_breadboard_alt_and_solder.png](esp32_deployment/wiring_diagrams/esp32_ad8232_breadboard_alt_and_solder.png) | [esp32_ad8232_breadboard_alt_and_solder.svg](esp32_deployment/wiring_diagrams/esp32_ad8232_breadboard_alt_and_solder.svg) | *(Tab 2 trong file `.drawio` trên)* |
| **Cách 3 (Chạy Pin + TP4056 + Boost 5V + INA219 + BLE/Wi-Fi)** | [esp32_battery_ina219_wiring.png](esp32_deployment/wiring_diagrams/esp32_battery_ina219_wiring.png) | *(Xem ảnh PNG 220 DPI)* | *(Sơ đồ khối mở rộng)* |

> **Mẹo xem rõ nhất trên máy tính:** Kéo thả file `.svg` vào Chrome/Edge rồi nhấn `Ctrl +` để phóng to tới từng lỗ trên board trắng mà chữ vẫn sắc nét.

---

## 1. Kiểm tra vật tư cho thử nghiệm trên bàn

1. **ESP32 DevKit V1** (bản ESP32-WROOM-32, Flash 4 MB).
2. **Module ECG AD8232** (có 6 chân/lỗ ghi `GND`, `3.3V`, `OUTPUT`, `LO-`, `LO+`, `SDN` và jack 3.5 mm).
3. **Board trắng (Breadboard)** loại 400 lỗ hoặc 830 lỗ.
4. **Bộ dây jumper Dupont** (có sẵn dây Cái–Đực và Đực–Đực).
5. **Cáp USB truyền dữ liệu** (Micro-USB hoặc USB-C đúng loại cổng của bo ESP32, chỉ dùng khi nạp code hoặc test mô phỏng không gắn người).
6. **Gói nâng cấp chạy pin cách ly, đo năng lượng và gửi không dây về Laptop (khi chuyển sang đo độc lập trên pin):**
   - **Pin Li-Po 3.7V (`1000–1200 mAh`)** (hoặc cell 18650 + đế) có mạch bảo vệ PCM.
   - **Module sạc TP4056 loại có bảo vệ DW01A + FS8205A** (bản 6 chân / 3 IC, có ngõ ra `OUT+ / OUT-`).
   - **Module Boost 5V (MT3608)** cấp vào `VIN` (chỉnh đúng `5.0V` trước khi nối ESP32) **hoặc LDO Low-Dropout 3.3V** (`< 0.3V` dropout) cấp vào `3V3`.
   - **Module đo dòng/áp I2C INA219** (địa chỉ mặc định `0x40`) để đo trực tiếp `V_bat`, `mA`, `mW` và tính `mWh/giờ`.
   - **Công tắc gạt nguồn** + **Tụ Tantalum `220 µF` // gốm `100 nF`** đặt sát `3V3–GND`.
   - *(Không cần MicroSD: truyền dữ liệu không dây trực tiếp về Laptop qua BLE/Wi-Fi tích hợp sẵn trên ESP32).*
7. **Nguồn ECG giả lập analog phù hợp** nếu cần kiểm tra đường analog AD8232 trên bàn. Tự kiểm tra MIT-BIH trong firmware không cần nguồn phát ngoài.

Không cần cáp điện cực hoặc miếng dán để chạy self-test hay thử mạch hở. Không gắn điện cực lên người với mạch tự ráp này. Analog Devices khuyên đánh giá AD8232 bằng nguồn ECG giả lập; pin hoặc laptop rút sạc không tự xác nhận an toàn điện cho người. Xem [hướng dẫn AD8232-EVALZ](https://www.analog.com/media/en/technical-documentation/user-guides/ad8232-evalz_ug-514.pdf).

*Nếu module chưa hàn sẵn chân đực thì chuẩn bị thêm mỏ hàn, thiếc hàn và nhựa thông (hoặc lõi nhựa thông sẵn trong dây thiếc).*

---

## 2. Hiểu board trắng trong 30 giây (để không cắm nhầm lỗ)

Nhìn lên mặt board trắng 400 lỗ:
- **2 vùng lỗ giữa (`a–e` và `f–j`, cột `1–30`):** 5 lỗ cùng một cột ở nửa trên (`a–e`) **thông mạch với nhau theo chiều dọc** (ví dụ `a20, b20, c20, d20, e20` là cùng 1 dây). Tương tự, `f20..j20` thông nhau ở nửa dưới.
- **Rãnh giữa (`e` cách `f`):** cách điện hoàn toàn, `e20` **không** nối sang `f20`.
- **2 thanh nguồn mép trên và mép dưới (`+` đỏ, `-` xanh):** các lỗ trên cùng một hàng ngang `+` thông suốt dọc theo chiều dài board (tương tự với hàng `-`). Trên loại 400 lỗ, thanh `+`/`-` thường thông liền một mạch từ trái sang phải; riêng loại 830 lỗ có loại chia đôi ở giữa (cột 30–35) — nếu dùng bản 830 lỗ chỉ cần cắm hết trong cùng nửa bên trái hoặc nửa bên phải.

---

## 3. Bước 1 — Kiểm tra và hàn chân Header (cho cả 2 trường hợp)

### Trường hợp A: Cả ESP32 và AD8232 đều ĐÃ hàn sẵn chân đực hướng xuống
Bạn **không cần dùng mỏ hàn**. Chỉ kiểm tra bằng mắt:
- Các hàng chân đực thẳng, không bị cong dính vào nhau.
- Mặt dưới chỗ các mối hàn chân đực không có cục thiếc nối cầu giữa 2 chân cạnh nhau (đặc biệt giữa `3.3V` và `GND`).
- Xong bước này thì chuyển thẳng sang **Bước 2**.

### Trường hợp B: AD8232 (hoặc ESP32) CÒN ĐỂ LỖ TRỐNG, kèm thanh header đực rời
Làm theo 4 bước ở nửa phải hình dưới đây để hàn thẳng hàng, không bị chập chân:

![Kiểu B cắm chung board trắng và hướng dẫn hàn chân header](esp32_deployment/wiring_diagrams/esp32_ad8232_breadboard_alt_and_solder.png)

1. **Bẻ đúng số chân:** Bẻ một đoạn **6 chân** từ thanh pin header thẳng cho AD8232 (nếu ESP32 cũng chưa hàn thì bẻ 2 thanh **15 chân** hoặc **19 chân** đúng số lỗ mỗi hàng).
2. **Đặt đúng chiều:** Thanh header có 1 đầu **ngắn (~3 mm)** và 1 đầu **dài (~6–7 mm)**. Phần nhựa đen và **đầu dài** hướng **xuống dưới** để cắm vào board trắng; **đầu ngắn** chui qua lỗ mạch lên trên để hàn.
3. **Dùng board trắng làm khuôn giữ thẳng:**
   - Cắm phần chân dài vào 6 lỗ liền nhau trên board trắng (ví dụ `e5–e10`).
   - Đặt bo AD8232 trùm lên 6 đầu ngắn nhô lên, sao cho **mặt có chữ `GND / 3.3V / OUTPUT / LO- / LO+ / SDN` hướng lên trên**.
4. **Chấm thiếc nhanh (< 3 giây mỗi chân ở ~320–350 °C):**
   - Đặt đầu mũi hàn chạm đồng thời vào **vòng đồng (pad)** và **chân kim loại** khoảng 1 giây cho nóng đều.
   - Đẩy dây thiếc vào góc đối diện khoảng 1 giây để thiếc chảy bao tròn chân tạo thành **hình nón lõm bóng mượt**.
   - Rút dây thiếc ra trước, nhấc mỏ hàn sau, giữ nguyên tay 2 giây cho mối hàn nguội cứng.
   - *Lưu ý:* Không tì đầu mỏ hàn xuống nhựa board trắng và không giữ quá 3 giây mỗi chân để tránh chảy lỗ cắm.
5. **Soi lỗi mối hàn bằng mắt:**
   - **Đạt:** thiếc bóng, ôm gọn hình nón, phủ kín vòng đồng.
   - **Lỗi phải sửa trước khi cấp điện:**
     - *Hàn lạnh / thiếu thiếc* (thiếc vo tròn như giọt nước hoặc hở vòng đồng) → chấm thêm chút nhựa thông và nung lại 1–2 giây cho chảy mượt.
     - *Chập cầu thiếc* (thiếc dính bắc cầu 2 chân sát nhau) → dùng mũi hàn sạch vuốt dọc theo chân hướng ra ngoài (hoặc dùng dây hút thiếc) tách sạch hoàn toàn trước khi cắm điện.

---

## 4. Bước 2 — Đọc chữ in trên bo thực tế trước khi cắm dây

**Tuyệt đối không đếm thứ tự chân theo trí nhớ** vì các shop bán nhiều bản mạch khác nhau:

| Cần nối gì | Chữ in trên **ESP32** (bản 30 hoặc 38 chân) | Chữ in trên **AD8232** | Ghi chú bắt buộc |
|---|---|---|---|
| Nguồn dương (chế độ USB bàn thử) | `3V3` / `3.3V` | `3.3V` | **Chỉ dùng 3.3V — Cấm nối `VIN` hoặc `5V`** |
| Mass chung | `GND` / `G` | `GND` | Bo ESP32 có 2–3 chân `GND`, chọn chân nào cũng được |
| Tín hiệu ECG | `D34` / `IO34` / `GPIO34` / `34` | `OUTPUT` | Chân chỉ nhận vào (`ADC1_CH6`), hay nằm cạnh `VN` và `D35` |
| Báo tuột cực + | `D2` / `IO2` / `GPIO2` / `2` | `LO+` | Hay nối sẵn LED xanh trên bo; xem mẹo nạp code ở Mục 7 |
| Báo tuột cực - | `D4` / `IO4` / `GPIO4` / `4` | `LO-` | Nằm sát `D2` / `D15` ở phía gần cổng USB |
| Ngắt nguồn chip | *(không nối)* | `SDN` | **Để trống hoàn toàn** |
| **INA219 (Mở rộng đo pin)** | `D21 (SDA)` / `D22 (SCL)` | *(nối với ESP32)* | Cấp nguồn `INA219 VCC` bằng `3V3`; nối nối tiếp `VIN+ / VIN-` trên đường dương từ pin |

> Trên đa số bo ESP32 DevKit V1 30 chân phổ biến: khi quay đầu **cổng USB về bên phải** (anten Wi-Fi bên trái), `3V3, GND, D2, D4` đều nằm ở hàng trên cùng phía gần USB; chỉ có `D34` nằm ở hàng dưới phía gần anten.

---

## 5. Bước 3 — Cắm dây mạch nối

> **Trước khi cắm hoặc rút bất kỳ sợi dây jumper nào, rút cáp USB khỏi ESP32.**

### Cách 1 (Kiểu A — Khuyên dùng, dễ cắm và thoáng nhất)

![Sơ đồ đấu nối mạch demo ESP32 + AD8232 kiểu A khuyên dùng](esp32_deployment/wiring_diagrams/esp32_ad8232_wiring_main.png)

Lý do nên chọn Kiểu A: ESP32 DevKit V1 khá rộng (~25.4 mm), nếu cắm lên board trắng chuẩn thường bị kín hết lỗ một bên. Cắm **AD8232 lên board trắng**, còn **ESP32 để bên cạnh** rồi nối bằng dây Dupont **Cái–Đực** sẽ không bao giờ bị kẹt lỗ hay cong chân ESP32.

**Trình tự cắm từng sợi dây (giả sử AD8232 cắm vào hàng `e20–e25` với thứ tự `e20=GND, e21=3.3V, e22=OUTPUT, e23=LO-, e24=LO+, e25=SDN`):**

1. **Cắm AD8232 lên board trắng:** cắm 6 chân đực của AD8232 vào **`e20–e25`** (hướng mặt PCB ra phía rãnh giữa/hàng `f–j` để các lỗ **`a–d`** ở cột `20–25` còn trống 4 lỗ/chân).
   - *Nếu thứ tự chữ trên bo AD8232 của bạn khác ví dụ trên, cứ nhìn đúng chữ in tại cột lỗ tương ứng ở hàng `c` hoặc `b` để cắm dây.*
2. **Dây Đỏ — Nguồn 3.3V (`3V3` ↔ `3.3V`):**
   - Dùng 1 dây **Cái–Đực**: đầu Cái cắm chân **`3V3`** trên ESP32, đầu Đực cắm vào lỗ trên **thanh nguồn `+` (viền đỏ)** (ví dụ `+28`).
   - Dùng 1 dây ngắn **Đực–Đực** nối từ thanh `+` (lỗ `+21`) xuống lỗ **`b21`** (cùng cột `3.3V` của AD8232).
3. **Dây Đen — Mass (`GND` ↔ `GND`):**
   - Dùng 1 dây **Cái–Đực**: đầu Cái cắm chân **`GND`** trên ESP32, đầu Đực cắm vào **thanh nguồn `-` (viền xanh)** (ví dụ `-27`).
   - Dùng 1 dây ngắn **Đực–Đực** nối từ thanh `-` (lỗ `-20`) xuống lỗ **`b20`** (cùng cột `GND` của AD8232).
   - *(Mẹo rút gọn: Nếu muốn dùng đúng 5 sợi dây cho nhanh, bạn có thể cắm thẳng dây Cái–Đực từ `3V3` vào `b21` và từ `GND` vào `b20`, bỏ qua 2 thanh nguồn `+`/`-`).*
4. **Dây Cam — Tín hiệu ECG (`GPIO34` ← `OUTPUT`):**
   - Dùng 1 dây **Cái–Đực**: đầu Cái cắm chân **`D34`** trên ESP32, đầu Đực cắm lỗ **`c22`** (cột `OUTPUT` của AD8232).
5. **Dây Xanh lá — Báo tuột cực + (`GPIO2` ← `LO+`):**
   - Dùng 1 dây **Cái–Đực**: đầu Cái cắm chân **`D2`** trên ESP32, đầu Đực cắm lỗ **`c24`** (cột `LO+` của AD8232).
6. **Dây Xanh dương — Báo tuột cực - (`GPIO4` ← `LO-`):**
   - Dùng 1 dây **Cái–Đực**: đầu Cái cắm chân **`D4`** trên ESP32, đầu Đực cắm lỗ **`c23`** (cột `LO-` của AD8232).
7. **Chân `SDN` (cột `25`):** để trống, không cắm dây nào.

### Cách 2 (Kiểu B — Nếu bạn muốn cắm cả ESP32 lẫn AD8232 lên cùng 1 board trắng)

Xem nửa trái của hình **Kiểu B** phía trên:
- Cắm ESP32 vắt ngang rãnh giữa tại cột `2–16` sao cho hàng chân có `3V3, GND, D2, D4` nằm ở **hàng `b`** (chừa trống **hàng `a`** phía trên), còn hàng chân kia có `D34` nằm ở **hàng `j`** (`j5`).
- Cắm AD8232 ở cột **`e22–e27`**.
- Nối 4 dây **Đực–Đực** từ hàng `a` sang AD8232:
  - `a16 (3V3)` → thanh `+` → `b23 (3.3V)`
  - `a15 (GND)` → thanh `-` → `b22 (GND)`
  - `a13 (D2)` → `c26 (LO+)`
  - `a12 (D4)` → `c25 (LO-)`
- Riêng chân **`D34` ở `j5`** bị sát mép hết lỗ trống: cắm 1 sợi **Cái–Đực** trực tiếp lên đầu chân đực `D34` (nếu bo còn chừa đầu chân phía trên, hoặc luồn dưới gầm), đầu Đực còn lại cắm vào `c24 (OUTPUT)`.

### Cách 3 (Mở rộng — Đấu nối Pin Li-Po + TP4056 + Boost 5V + INA219 truyền không dây về Laptop)

![Sơ đồ nối dây cấu hình chạy pin cách ly, đo năng lượng INA219 và truyền không dây về Laptop](esp32_deployment/wiring_diagrams/esp32_battery_ina219_wiring.png)

Khi chuyển từ thử nghiệm USB sang cấu hình chạy pin cách ly (không dùng thẻ nhớ MicroSD, truyền dữ liệu không dây BLE/Wi-Fi về Laptop):

```text
Pin Li-Po (+/-) ──> TP4056 (B+ / B-)
TP4056 (OUT+)   ──> Công tắc gạt nguồn ──> INA219 (VIN+)
INA219 (VIN-)   ──> Module Boost 5V (MT3608) ──> ESP32 VIN (5V)
ESP32 3V3       ──> AD8232 (3.3V) & INA219 (VCC)  [gắn tụ Tantalum 220 µF // gốm 100 nF sát 3V3-GND]
TP4056 (OUT-)   ──> Nối chung GND (ESP32 GND, AD8232 GND, Boost GND, INA219 GND)
INA219 SDA      ──> ESP32 D21 (GPIO21)
INA219 SCL      ──> ESP32 D22 (GPIO22)
```

> **Cảnh báo bắt buộc khi dùng Boost MT3608 và Pin Li-Po:**
> 1. **Phải đo chỉnh đầu ra Boost MT3608 về đúng `5.0V` bằng đồng hồ vạn năng TRƯỚC khi cắm vào chân `VIN` của ESP32** (module mới mua từ shop thường để áp cao hơn 5V).
> 2. Nếu dùng **LDO Low-Dropout 3.3V** thay cho Boost 5V: nối đầu ra `3.3V` của LDO vào chân `3V3` của ESP32/AD8232/INA219 và **không cấp vào `VIN`**.
> 3. **Tuyệt đối gạt công tắc ngắt nguồn** (ngắt mạch đo) mỗi khi cắm cáp USB sạc cho TP4056, và **rút hoàn toàn cáp USB khỏi ESP32** khi đo không dây trên người thật.

---

## 6. Bước 4 — Kiểm tra nguội 5 điểm TRƯỚC KHI CẮM USB

Dừng lại 15 giây rà đúng 5 điểm sau:
1. Nhìn kỹ chỗ hàn chân AD8232 / ESP32: không có mối hàn nào bắc cầu dính sang chân bên cạnh.
2. Dây Đỏ của AD8232 (`3.3V`) phải nằm đúng chân **`3V3`** trên ESP32 — **tuyệt đối không nằm ở `VIN` hay `5V`**.
3. Dây Đen nối đúng **`GND`** hai bên.
4. Ba dây tín hiệu khớp đúng chữ in: `OUTPUT → D34`, `LO+ → D2`, `LO- → D4`; chân `SDN` trống.
5. Nếu có đồng hồ vạn năng: đo thông mạch giữa chân `3.3V` và `GND` — **không được kêu tít thông mạch**.
6. *(Nếu chạy mạch pin mở rộng)*: kiểm tra điện áp ngõ ra Boost MT3608 đúng **`5.0V`** (hoặc LDO đúng `3.3V`) trước khi nối vào ESP32, và đảm bảo công tắc gạt đang ở vị trí **OFF** trước khi lắp pin.

---

## 7. Bước 5 — Nạp code và chạy thử đúng trình tự (tránh lỗi `GPIO2`)

### Lưu ý cực quan trọng với `GPIO2` lúc Upload code
Trên ESP32, chân **`GPIO2` (`D2`)** là chân strapping quy định chế độ nạp code qua USB. Khi chưa dán điện cực lên người, chân `LO+` của AD8232 xuất ra mức **`3.3V` (`HIGH`)**. Nếu bạn cắm sẵn dây `LO+ → D2` rồi bấm Upload trên Arduino IDE, ESP32 rất dễ báo lỗi `Failed to connect to ESP32: Wrong boot mode detected` hoặc treo ở `Connecting...`.

**Cách xử lý rất đơn giản:** mỗi lần bấm **Upload** code, hãy **rút tạm đầu dây `D2` (`LO+`) ra khỏi ESP32** (hoặc rút nguồn `3.3V`), nạp xong rồi cắm lại!

### Trình tự chạy demo từ đầu

1. **Test 1 — Chạy tự kiểm tra model (`RUN_MODE 0`, chưa cần nối AD8232):**
   - Mở [esp32_ecg_dwcnn.ino](esp32_deployment/esp32_ecg_dwcnn/esp32_ecg_dwcnn.ino) bằng Arduino IDE.
   - Kiểm tra dòng 43 đang là `#define RUN_MODE 0`.
   - Trong menu **Tools**:
     - **Board:** `ESP32 Dev Module`
     - **Partition Scheme:** **`Huge APP (3MB No OTA/1MB SPIFFS)`** *(bắt buộc để chứa vừa model ~445 KB)*
     - **Upload Speed:** `115200` hoặc `921600`
     - **Port:** chọn cổng COM / `/dev/ttyUSB0` của ESP32.
   - Bấm **Upload**, xong mở **Tools → Serial Plotter** ở **`115200 baud`** để xác nhận ESP32 chạy suy luận và xuất 3 đường sóng mẫu bình thường.

2. **Test 2 — Đo tín hiệu từ AD8232 (`RUN_MODE 1`):**
   - **Rút USB khỏi ESP32**, kiểm tra đã cắm đủ 5 dây theo Bước 3, riêng **chân `D2 (GPIO2)` để rút hờ ra ngoài** để chuẩn bị nạp code.
   - Đổi dòng 43 trong [esp32_ecg_dwcnn.ino](esp32_deployment/esp32_ecg_dwcnn/esp32_ecg_dwcnn.ino) thành `#define RUN_MODE 1`.
   - Cắm USB và bấm **Upload**.
   - Nạp xong (`Hard resetting via RTS pin...`), **rút USB**, cắm lại dây `LO+` vào chân **`D2`**, cắm chặt jack **3.5 mm** vào AD8232 hết nấc.
   - **Không gắn điện cực lên người.** Chỉ dùng nguồn ECG giả lập phù hợp đã đấu vào đầu vào AD8232 hoặc kiểm tra phần mềm bằng dữ liệu mẫu. Không nối người vào mạch đang cấp USB.
   - Mở **Serial Monitor / Plotter (`921600 baud`)** hoặc chạy script thu thập và vẽ đồ thị đi kèm:
     ```bash
     python3 esp32_deployment/plot_ecg_serial.py --baud 921600
     ```
     *(Đóng Serial Monitor/Plotter của Arduino trước khi chạy script Python vì một cổng serial chỉ mở được bởi một chương trình).* Sau khoảng `0.71 giây` (đủ 256 mẫu @ 360 Hz), màn hình sẽ vẽ 3 đường: tín hiệu thô (`raw`), sóng lọc IIR độ trễ `< 1 ms` (`iir`) và tín hiệu sau khử nhiễu DW-CNN (`dwcnn`).
     *(Lưu ý: khi nâng cấp lên truyền không dây BLE/Wi-Fi bằng nguồn pin ở bước sau, tháo hoàn toàn cáp USB khỏi ESP32 và giữ công tắc nguồn pin ở trạng thái bật).*

---

## 8. Bảng xử lý nhanh các lỗi hay gặp

| Hiện tượng | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| Arduino báo `Failed to connect` / `Wrong boot mode` khi Upload | Dây `LO+` từ AD8232 đang kéo `GPIO2` lên `3.3V` | Rút tạm dây ở `D2 (GPIO2)` khi bấm Upload, nạp xong rút USB rồi cắm lại |
| Serial Monitor báo `LEAD_OFF` | Nguồn ECG giả lập chưa đấu đủ đầu vào hoặc nhầm chân `LO+`/`LO-` | Kiểm tra sơ đồ module và nguồn giả lập; không dùng cơ thể người để khắc phục |
| Sóng phẳng hoặc nhảy loạn | Dây `OUTPUT` cắm nhầm chân, breadboard lỏng, mass nguồn giả lập chưa nối đúng hoặc mức tín hiệu không phù hợp | Kiểm tra `GPIO34`/`OUTPUT`, mass và mức tín hiệu theo thông số module |
| Nhiễu lưới 50 Hz | Nguồn giả lập, dây tín hiệu hoặc cách bố trí bàn thử bắt nhiễu | Rút kết nối không cần thiết, giữ dây ngắn và kiểm tra cách nối nguồn giả lập; không nối người vào mạch để thử |
| Không thấy cổng COM / `/dev/ttyUSB*` | Dùng nhầm cáp USB chỉ sạc (không có lõi data) hoặc thiếu driver CP2102/CH340 | Thay sợi cáp truyền dữ liệu đúng chuẩn; kiểm tra chip USB-UART trên bo ESP32 |
