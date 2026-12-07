# Hướng dẫn hàn chân, nối mạch và chạy demo ESP32 + AD8232 ECG

Tài liệu này bám đúng danh sách 7 món trong [DANH_SACH_LINH_KIEN_TIEP_KIEM_DEMO_ESP32_ECG.md](DANH_SACH_LINH_KIEN_TIEP_KIEM_DEMO_ESP32_ECG.md) và định nghĩa chân của firmware hiện tại tại [esp32_ecg_dwcnn.ino](esp32_deployment/esp32_ecg_dwcnn/esp32_ecg_dwcnn.ino).

---

## 0. Mở nhanh các file sơ đồ

| Mục đích | File PNG (xem ngay) | File SVG (zoom không vỡ nét) | File sửa được (draw.io) |
|---|---|---|---|
| **Sơ đồ chính (Kiểu A — khuyên dùng)** | [esp32_ad8232_wiring_main.png](esp32_deployment/wiring_diagrams/esp32_ad8232_wiring_main.png) | [esp32_ad8232_wiring_main.svg](esp32_deployment/wiring_diagrams/esp32_ad8232_wiring_main.svg) | [esp32_ad8232_wiring.drawio](esp32_deployment/wiring_diagrams/esp32_ad8232_wiring.drawio) |
| **Kiểu B (cắm chung board trắng) & Hàn Header** | [esp32_ad8232_breadboard_alt_and_solder.png](esp32_deployment/wiring_diagrams/esp32_ad8232_breadboard_alt_and_solder.png) | [esp32_ad8232_breadboard_alt_and_solder.svg](esp32_deployment/wiring_diagrams/esp32_ad8232_breadboard_alt_and_solder.svg) | *(Tab 2 trong file `.drawio` trên)* |

> **Mẹo xem rõ nhất trên máy tính:** Kéo thả file `.svg` vào Chrome/Edge rồi nhấn `Ctrl +` để phóng to tới từng lỗ trên board trắng mà chữ vẫn sắc nét.

---

## 1. Kiểm tra đủ 7 món trên bàn trước khi làm

1. **ESP32 DevKit V1** (bản ESP32-WROOM-32, Flash 4 MB).
2. **Module ECG AD8232** (có 6 chân/lỗ ghi `GND`, `3.3V`, `OUTPUT`, `LO-`, `LO+`, `SDN` và jack 3.5 mm).
3. **Cáp điện cực 3 cực** (1 đầu jack 3.5 mm, đầu kia ra 3 nút bấm Snap 4 mm).
4. **Điện cực gel ướt Ag/AgCl** (lấy 3 miếng mới mỗi lần đo).
5. **Board trắng (Breadboard)** loại 400 lỗ hoặc 830 lỗ.
6. **Bộ dây jumper Dupont** (có sẵn dây Cái–Đực và Đực–Đực).
7. **Cáp USB truyền dữ liệu** (Micro-USB hoặc USB-C đúng loại cổng của bo ESP32).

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
| Nguồn dương | `3V3` / `3.3V` | `3.3V` | **Chỉ dùng 3.3V — Cấm nối `VIN` hoặc `5V`** |
| Mass chung | `GND` / `G` | `GND` | Bo ESP32 có 2–3 chân `GND`, chọn chân nào cũng được |
| Tín hiệu ECG | `D34` / `IO34` / `GPIO34` / `34` | `OUTPUT` | Chân chỉ nhận vào (`ADC1_CH6`), hay nằm cạnh `VN` và `D35` |
| Báo tuột cực + | `D2` / `IO2` / `GPIO2` / `2` | `LO+` | Hay nối sẵn LED xanh trên bo; xem mẹo nạp code ở Mục 7 |
| Báo tuột cực - | `D4` / `IO4` / `GPIO4` / `4` | `LO-` | Nằm sát `D2` / `D15` ở phía gần cổng USB |
| Ngắt nguồn chip | *(không nối)* | `SDN` | **Để trống hoàn toàn** |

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

---

## 6. Bước 4 — Kiểm tra nguội 5 điểm TRƯỚC KHI CẮM USB

Dừng lại 15 giây rà đúng 5 điểm sau:
1. Nhìn kỹ chỗ hàn chân AD8232 / ESP32: không có mối hàn nào bắc cầu dính sang chân bên cạnh.
2. Dây Đỏ của AD8232 (`3.3V`) phải nằm đúng chân **`3V3`** trên ESP32 — **tuyệt đối không nằm ở `VIN` hay `5V`**.
3. Dây Đen nối đúng **`GND`** hai bên.
4. Ba dây tín hiệu khớp đúng chữ in: `OUTPUT → D34`, `LO+ → D2`, `LO- → D4`; chân `SDN` trống.
5. Nếu có đồng hồ vạn năng: đo thông mạch giữa chân `3.3V` và `GND` — **không được kêu tít thông mạch**.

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
   - **Dán 3 miếng điện cực Ag/AgCl mới** (lau sạch mồ hôi/dầu trên da trước khi dán):
     - **`RA`:** dưới xương đòn bên **PHẢI** của người đo *(màu phổ biến: Đỏ hoặc Đen)*.
     - **`LA`:** dưới xương đòn bên **TRÁI** của người đo *(màu phổ biến: Vàng hoặc Đỏ)*.
     - **`RL`:** vùng bụng dưới / hạ sườn bên **PHẢI** *(màu phổ biến: Xanh lá hoặc Xanh dương)*.
     - *Luôn ưu tiên chữ `RA / LA / RL` dập trên đầu bấm Snap nếu có.*
   - **An toàn điện & chống nhiễu 50 Hz:** Nếu dùng laptop, hãy **rút sạc adapter 220 V (chạy hoàn toàn bằng pin laptop)** trước khi cắm USB vào ESP32 để đo trên người.
   - Cắm USB, ngồi yên thả lỏng cơ ngực, mở **Serial Plotter (`115200 baud`)** hoặc chạy script vẽ đồ thị đi kèm:
     ```bash
     python3 esp32_deployment/plot_ecg_serial.py --baud 115200
     ```
     *(Đóng Serial Monitor/Plotter của Arduino trước khi chạy script Python vì một cổng serial chỉ mở được bởi một chương trình).* Sau khoảng `1.42 giây` (đủ 512 mẫu @ 360 Hz), màn hình sẽ vẽ 2 đường: tín hiệu thô (`raw`) và tín hiệu sau khử nhiễu DW-CNN (`denoised`).

---

## 8. Bảng xử lý nhanh các lỗi hay gặp

| Hiện tượng | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| Arduino báo `Failed to connect` / `Wrong boot mode` khi Upload | Dây `LO+` từ AD8232 đang kéo `GPIO2` lên `3.3V` | Rút tạm dây ở `D2 (GPIO2)` khi bấm Upload, nạp xong rút USB rồi cắm lại |
| Serial Monitor in liên tục `LEAD_OFF` | Tuột miếng dán, dùng điện cực khô, jack 3.5 mm chưa cắm hết nấc, hoặc nhầm chân `LO+`/`LO-` | Ấn jack 3.5 mm kêu tách hết nấc; thay 3 miếng gel ướt Ag/AgCl mới; kiểm tra 2 dây `D2` và `D4` |
| Sóng ECG phẳng lì hoặc nhảy loạn ngẫu nhiên | Dây `OUTPUT` cắm nhầm chân, tiếp xúc board trắng lỏng, hoặc mối hàn chân header chưa ngấu | Kiểm tra lại chữ `D34` và `OUTPUT`; lắc nhẹ xem dây có lỏng không; soi lại 6 mối hàn trên AD8232 |
| Sóng nhiễu răng cưa đều 50 Hz rất mạnh | Laptop đang cắm sạc lưới 220 V, người đo gồng tay/ngực, hoặc dán điện cực lên vùng da nhiều dầu | Rút sạc 220 V của laptop (chạy pin); lau cồn/khô vùng da dán; ngồi tựa lưng yên lặng khi đo |
| Sóng QRS bị chổng ngược xuống dưới | Gắn nhầm 2 điện cực `RA` và `LA` (trái/phải) | Hoán đổi 2 đầu bấm `RA` và `LA` trên ngực |
| Không thấy cổng COM / `/dev/ttyUSB*` | Dùng nhầm cáp USB chỉ sạc (không có lõi data) hoặc thiếu driver CP2102/CH340 | Thay sợi cáp truyền dữ liệu đúng chuẩn; kiểm tra chip USB-UART trên bo ESP32 |
