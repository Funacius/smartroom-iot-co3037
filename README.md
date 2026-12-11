# SmartRoom — Đồ án Internet of Things (CO3037)

Giám sát nhiệt độ/độ ẩm phòng học, phát hiện bất thường trên máy tính và điều khiển quạt có xác nhận từ node.

[Báo cáo PDF](report/CO3037_CC01_IoTReport.pdf) · [Nguồn LaTeX](report/main.tex) · [Hướng dẫn CoreIOT](coreiot/README.md) · [Kịch bản demo](docs/DEMO.md)

[Video demo hoàn chỉnh — 5 phút 15 giây](https://drive.google.com/drive/folders/11nHd8mIG45gyFEw2oHpNTnxqlzwuu4ep?usp=sharing) · [Danh sách nộp bài](docs/SUBMISSION.md)

Dashboard đã có: [mở dashboard hiện tại](https://app.coreiot.io/dashboards/all/0ca724e0-e352-11f1-8cd8-29dc599bec29). Để thay hai nút bằng switch và giữ nguyên dashboard, xem [cập nhật tại chỗ](coreiot/UPDATE_EXISTING.md); không cần import thêm dashboard.

**Nhóm:** Bùi Quốc Thái — 2353086 — thai.bui1569@hcmut.edu.vn; Nguyễn Vinh Anh Quân — 2353007 — quan.nguyenvinhanh@hcmut.edu.vn.
**Giảng viên:** TS. Nguyễn Hòa Hưng. **Mã môn:** CO3037. **Lớp:** CC01.

Kiến trúc: `DHT20 (I2C) + driver/quạt (GPIO) ↔ 1 YoloUNO ↔ USB Serial ↔ PC gateway/AI ↔ MQTT ↔ CoreIOT`.
Máy tính có dashboard riêng tại `http://127.0.0.1:8080`; YoloUNO có web server tại `http://192.168.4.1` khi kết nối AP `SmartRoom-Node`. Script cloud dùng dashboard PC cổng 8081.

## Trạng thái thực tế

- Firmware `standalone` cho **một YoloUNO**, DHT20, quạt và LCD1602 đã build/nạp/chạy tại lab ngày 11/12. Log, mẫu hardware, ACK và xác nhận LCD/quạt nằm trong `evidence/hardware/`.
- Gateway, HTTP dashboard, journal, xử lý lệnh/ACK, outbox và adapter CoreIOT đã kiểm thử tự động. Xem `evidence/pytest.xml` và `evidence/verification.json`.
- AI Isolation Forest được train và đánh giá trên **dữ liệu sinh**, không phải số đo phòng học. Metrics/CSV có nguồn dữ liệu rõ ràng.
- Cập nhật 26/11: switch web ↔ CoreIOT đã đồng bộ hai chiều sau khi sửa phạm vi chống lặp RPC theo phiên MQTT. Người dùng thử dừng/chạy lại gateway: lệnh báo error khi dừng, đồng bộ lại khi chạy. Xem `evidence/fan_sync_live_check.json` và `evidence/gateway_recovery_user_check.json`.
- Đánh giá AI mở rộng dùng model cố định: bộ gốc, 5 seed mới (6.000 mẫu), normal dịch phân bố, lạnh khác train và bất thường hiếm. Luật ngưỡng tốt hơn AI trên bộ nóng/ẩm; AI có FPR 20,1% khi normal dịch phân bố và precision 59,70% ở tập bất thường hiếm. Đây là kết quả dữ liệu sinh, chưa phải hiệu quả thực địa. Xem `evidence/ai_evaluation.json` và Chương 4 của báo cáo.
- Đã kiểm tra ảnh/JSON dashboard mới ngày 26/11: 9 widget, hai biểu đồ aggregation NONE, các thẻ AI và switch đúng. `evidence/coreiot_dashboard_ai_check.json` có 15/15 kiểm tra cấu hình đạt. Bốn ảnh và ba JSON gốc ngày 18/11 vẫn được bảo toàn riêng.
- Báo cáo tiếng Anh theo cấu trúc template DOCX, chữ đen trên nền trắng, CO3037, CC01, phân công 50/50 và bảng kẻ kín từng ô. PDF có link GitHub, video Drive 5:15, dashboard và ảnh mạch/web/cloud/RuleChain; ngày nộp chỉ xuất hiện ở trang bìa.

## Chạy thử nhanh trên Windows

Mở PowerShell tại gốc repository:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python ai/train.py
.venv\Scripts\python -m gateway.main --simulate
```

Mở <http://127.0.0.1:8080>. Chu kỳ giả lập 60 giây: bình thường 20 giây → nóng 20 giây → hồi phục 20 giây. Bật/tắt quạt sẽ đi qua trạng thái pending rồi applied với ACK mô phỏng. Nhấn Ctrl+C để dừng.
Không bật `--cloud` thì không gửi gì tới CoreIOT; outbox sẽ tăng. Simulation dùng riêng `runtime/simulation.sqlite3`.

## Phần cứng và firmware

| Thành phần | Số lượng | Chức năng |
|---|---:|---|
| YoloUNO ESP32-S3 | 1 | DHT20, quạt và web cùng board; USB trực tiếp tới PC |
| DHT20 I2C | 1 | Nhiệt độ/độ ẩm |
| Quạt DC thấp áp + module driver tương thích logic 3,3 V | 1 bộ | Điều khiển qua GPIO, không cấp quạt trực tiếp từ GPIO |
| Cáp USB dữ liệu | 1 | Nạp/chạy và nối YoloUNO với PC |
| PC/laptop có Internet | 1 | Gateway Python |

Theo [pinout OhStem](https://wiki.ohstem.vn/images/yolo_uno/yolo_uno_khoi_lenh/images/so_do_chan.jpg): **SDA GPIO11, SCL GPIO12; driver input GPIO6 = D3**. Nhãn **D6 là GPIO9**, không cắm thay cho GPIO6. Đối chiếu revision và module trước khi cấp điện.
DHT20 gắn cổng I2C của YoloUNO theo tài liệu OhStem; đảm bảo I2C pull-up ở 3,3 V, nguồn và mass chung theo module.
Board definition trong dự án dùng flash 4 MB, DIO và không dùng PSRAM để tránh phụ thuộc các mô tả dung lượng khác nhau của YoloUNO; xác minh revision trước khi flash.

Cảm biến và quạt dùng I2C/GPIO riêng, loop lập lịch lấy mẫu 2 giây bằng `millis()` để vẫn xử lý web và lệnh. Đọc DHT20 vẫn đồng bộ, cần đo khi chạy thật. Đấu đúng nguồn, driver và mass mới tránh chập/nhiễu; số board không quyết định điều này. Đề không nêu rõ số board tối thiểu, nên báo cáo mô tả chính xác PC + YoloUNO + cảm biến + cơ cấu chấp hành để giảng viên đánh giá.

1. Copy `firmware/include/config.example.h` thành `firmware/include/config.local.h`. Kiểm tra chân, `FAN_ACTIVE_HIGH` theo driver, đổi password AP và Basic Auth. **Không cần peer MAC/key/channel** với standalone.
2. Nạp duy nhất environment `standalone`. COM5 chỉ là ví dụ; xem Device Manager hoặc `python -m serial.tools.list_ports` để chọn đúng board.

```powershell
$pioExe = "$env:USERPROFILE\.platformio\penv\Scripts\platformio.exe"
& $pioExe run -d firmware -e standalone
& $pioExe run -d firmware -e standalone -t upload --upload-port COM5
& $pioExe device monitor --port COM5 --baud 115200
```

Nếu đã có `pio` trong PATH có thể dùng trực tiếp `pio`. Cấu hình flash 4 MB/no PSRAM cần xác nhận phù hợp revision thực tế.

3. Trong monitor, kiểm tra boot báo `mode=standalone`, mỗi 2 giây có JSON telemetry với `data_source=hardware`. Nếu DHT20 lỗi, sửa nguồn/cổng I2C; không tạo dữ liệu thay thế.
4. Đóng Serial Monitor. Dừng gateway mô phỏng đang dùng cổng 8081. Sửa `serial_port` trong `runtime/coreiot_config.json` thành COM của YoloUNO, rồi chạy:

```powershell
python scripts/start_coreiot.py --hardware
```

Nhập token **smartroom-pc-gateway**. Mở <http://127.0.0.1:8081>, kiểm tra dữ liệu mới và CoreIOT Latest telemetry có `data_source=hardware`. Không cần tạo lại dashboard/RuleChain.

5. Điện thoại vào AP `SmartRoom-Node`, mở `192.168.4.1`, đăng nhập Basic Auth đã cấu hình. Web node xem trực tiếp DHT20; lệnh quạt từ trang này đi qua PC để cấp ID/ACK nên gateway phải chạy. PC giữ Internet bằng mạng riêng.
6. Nếu chỉ chạy local không cloud, copy `gateway/config.example.json` sang `runtime/config.json`, sửa COM rồi chạy `python -m gateway.main --config runtime/config.json` (cổng 8080). Khi ghi minh chứng hardware qua script, dùng `--url http://127.0.0.1:8080` hoặc cổng 8081 đúng dịch vụ đang chạy.

Các environment `sensor` và `bridge` cũ vẫn có thể build riêng bằng `-e sensor` / `-e bridge`, nhưng không dùng trong triển khai chính và không đăng ký điểm T06. Không nạp chúng lên board đang chạy standalone.

Quạt mặc định tắt; lệnh bật có lease 30 giây rồi tự tắt; cảm biến lỗi cũng đưa đầu ra về tắt. Đây là mô hình học tập, chưa có cảm biến tốc độ để xác nhận quạt thực sự quay.
Giữ DB gateway để ID lệnh không quay về đầu trong khi node lưu ID cũ ở NVS. Nếu bắt đầu một đợt triển khai mới và xóa DB, phải chủ ý đồng bộ/reset NVS node.

### LCD 1602 tùy chọn

LCD 1602 I2C của bộ kit dùng jack 4 chân: **cắm cổng ĐỎ I2C2**, không cắm cổng trắng D6–D5. DHT20 giữ ở I2C1, quạt giữ ở D4–D3. Rút nguồn trước khi chuyển dây. Các cổng I2C dùng chung bus GPIO11/12; LCD và DHT20 dùng địa chỉ khác nhau. Xem [hướng dẫn OhStem](https://docs.ohstem.vn/en/latest/yolo_uno/smart_home_uno/dht20.html).

Firmware `standalone` hiển thị nhiệt độ một chữ số thập phân, độ ẩm làm tròn và trạng thái đầu ra quạt, ví dụ:

```text
T: 30.6C RH: 55%
Fan: OFF
```

LCD đọc trực tiếp từ node, không cần gateway để xem số đo. Khi cảm biến lỗi, dòng đầu hiện `DHT20 ERROR`; quạt theo cùng cơ chế ACK/lease hiện có. Mỗi hàng được ghi đè có đệm khoảng trắng khi nội dung đổi, không clear màn hình liên tục. Độ ẩm trên telemetry vẫn giữ độ chính xác số thực, không bị làm tròn theo LCD.

Địa chỉ LCD OhStem mặc định là `0x21`; firmware cũng thử `0x27` và `0x3F`. Có thể đặt `LCD_I2C_ADDRESS` trong `config.local.h` hoặc `LCD_ENABLED=0` để bỏ màn hình. Log `# LCD1602 ready at ...` xác nhận thiết bị I2C phản hồi, cần quan sát màn hình để xác nhận chữ hiển thị đúng. Không tìm thấy hoặc mất LCD thì bỏ cập nhật màn hình, cảm biến/USB/quạt vẫn tiếp tục; sau nối lại cần restart board. Khi nạp firmware hoặc mở Serial Monitor, dừng gateway trước để giải phóng cổng COM.

## CoreIOT

Server của lớp: <https://app.coreiot.io/home>. Nếu chưa tạo gì, mở [hướng dẫn bắt đầu từ đầu](coreiot/README.md#bắt-đầu-ngay-trên-tài-khoản-của-bạn): tạo `smartroom-pc-gateway`, bật **Is gateway**, lấy token rồi chạy:

```powershell
python scripts/start_coreiot.py
```

Chương trình hỏi token kín, không lưu token; dùng profile `app.coreiot.io:1883` không TLS theo tài liệu CoreIOT và chạy dashboard mô phỏng tại <http://127.0.0.1:8081>. Child `room-node-01` được đăng ký khi kết nối; kiểm tra Latest telemetry trước khi import dashboard. Khi có board và đã sửa cổng Serial trong `runtime/coreiot_config.json`, chạy `python scripts/start_coreiot.py --hardware`.

Làm theo [coreiot/README.md](coreiot/README.md): tạo gateway, nhập token kín bằng `Read-Host`, đặt hostname/cổng, chạy `--cloud`, import dashboard, gắn RuleChain, tạo Notification rule và chụp bằng chứng.

RPC method `setFan`, params boolean `true` hoặc `false`. Không dùng chuỗi. TTL lệnh 5 giây; chỉ trả thành công sau ACK node. Khi timeout, trạng thái vật lý **chưa rõ**, không được kết luận chắc chắn quạt chưa bật.
CoreIOT adapter dùng API ThingsBoard chuẩn; cần kiểm chứng tương thích trên server lớp.

## Kiểm thử, đánh giá và dựng báo cáo

```powershell
.venv\Scripts\python -m pytest -q --junitxml=evidence/pytest.xml
.venv\Scripts\python scripts/evaluate.py
.venv\Scripts\python -m ai.evaluate
.venv\Scripts\python scripts/verify.py --firmware
.venv\Scripts\python scripts/build_report.py
```

XeLaTeX cần MiKTeX hoặc TeX Live và các font Times New Roman, Arial, Consolas. `report/metadata.json` chứa thông tin nhóm/link.
File xuất tại `report/CO3037_CC01_IoTReport.pdf`, ghép mã môn và mã lớp từ metadata.
Tất cả lệnh chạy ở **gốc repository**. Log và số đo gốc ở `evidence/`. `scripts/evaluate.py` đo xử lý SQLite trên PC, không đo độ trễ sensor→cloud.
Muốn train với dữ liệu thực: `.venv\Scripts\python ai/train.py --csv duong_dan.csv`; cột `temperature,humidity,label`, label=0 bình thường/1 bất thường, sắp xếp thời gian. 60% đầu dùng lấy mẫu normal train, 40% cuối test. Không tự gắn nhãn bằng ngưỡng rồi dùng accuracy đó để chứng minh AI vượt luật ngưỡng.

Kiểm tra switch và đồng bộ lệnh hai chiều bằng Chrome: `python scripts/check_fan_sync.py` (cần `playwright` và Chrome). Script dùng gateway trong RAM, sensor và MQTT giả lập; không gửi lên CoreIOT. Kết quả tại `evidence/fan_sync_check.json`, ảnh tại `evidence/fan_switch_desktop.png` và `evidence/fan_switch_mobile.png`.

`python -m ai.evaluate` không train hoặc ghi đè model. Module kiểm tra dự đoán gốc, so sánh luật `temperature >= 32 OR humidity >= 80` không có hysteresis, xuất dự đoán từng mẫu và các lỗi vào `evidence/ai_evaluation_trials.csv`, `evidence/ai_error_samples.csv`. Các test `tests/test_ai.py` dùng model thật và kiểm tra CSV sai nhãn/miền. Score âm nghĩa là khác phân bố huấn luyện, không phải xác suất hay mức nguy hiểm. Hướng dẫn hoàn thiện dashboard tại [Mục 6 của CoreIOT README](coreiot/README.md#6-hoàn-thiện-dashboard-hiện-tại-khi-chưa-có-mạch).

Thu thập từ phần cứng: `python scripts/record_hardware.py --url http://127.0.0.1:8081 --seconds 300`; script từ chối lưu simulation làm minh chứng phần cứng.
Hướng dẫn quay từng cảnh, timeline và câu hỏi bảo vệ: [docs/DEMO.md](docs/DEMO.md). Lời thuyết trình tiếng Việt chia cho hai thành viên: [docs/VIDEO_SCRIPT.md](docs/VIDEO_SCRIPT.md).

## Bám tiêu chí chấm điểm

| Mã | Điểm tối đa | Nội dung chuẩn bị | Tình trạng cần lưu ý |
|---|---:|---|---|
| T06 | 1,5 | Không đăng ký trong phương án USB một board | Mã ESP-NOW cũ chỉ giữ tùy chọn |
| T07 | 1 | Web server trên YoloUNO | Video điện thoại SmartRoom Node khoảng 02:02; PC gateway chạy để cấp ID/ACK |
| T08 | 1 | Gateway hai chiều, lưu bền, ACK | Có USB/ACK quạt thật và video cloud; benchmark lặp còn thiếu |
| T09 | 1 | Isolation Forest trên gateway | Model thật, baseline và stress test đã chạy; dữ liệu vẫn sinh |
| T10 | 1 | Giao diện giám sát/điều khiển PC | Đã chạy local |
| T11 | 1 | Template dashboard CoreIOT | Ảnh/JSON mới 9 widget, 15/15 kiểm tra đạt; switch hai chiều, AI và biểu đồ NONE |
| T12 | 1 | RuleChain cảnh báo với hysteresis | Ảnh alarm Major và thông báo tạo/xóa đã nhận trên CoreIOT |
| T13 | 0,5 | Notification khi tạo alarm | Có ảnh Web notification tạo/xóa cho room-node-01 |
| T15 | 2 | Child synchronization qua Gateway API | Telemetry và RPC hai chiều đã xác nhận; cần ảnh gateway-child và thử phần cứng |
| N06 | 1 | Dashboard riêng phát hiện/ghi sự kiện, CSV | Đã chạy local |

Tổng công nghệ **mục tiêu** T07–T13 và T15 là **8,5 điểm** trước trần → tối đa 8; báo cáo tối đa 2; bonus tối đa 1; tổng cuối vẫn tối đa 10. **Không phải điểm đã đạt**.
Không claim T01 (I2C không chạy Tasmota), T04/T05 (không TinyML), T06 (không dùng ESP-NOW trong phương án chính), T14 (không OTA), N07 (không dựng ThingsBoard local).

## Cấu trúc mã nguồn và nguyên lý

```text
firmware/       standalone USB mặc định; sensor/bridge ESP-NOW tùy chọn
gateway/        core xử lý, SQLite, Serial/MQTT, HTTP dashboard
ai/             train.py và model tạo cục bộ
coreiot/        template, dashboard, RuleChain, hướng dẫn CoreIOT
tests/          kiểm thử logic và giao thức ở mức phần mềm
scripts/        đo, kiểm tra, dựng báo cáo, thu thập phần cứng
report/         main.tex, metadata, kết quả PDF
docs/           kịch bản demo, nguồn đề bài/mẫu
evidence/       log build/test, CSV, biểu đồ và screenshot thật từ phần mềm
```

Luồng quan trọng: `Gateway.ingest` kiểm tra dữ liệu → loại trùng `(device,boot,seq)` → AI/ngưỡng → lưu reading + event + outbox trong giao dịch SQLite. `Gateway.flush` chỉ xóa bản tin khi MQTT báo PUBACK; ngữ nghĩa **at least once**, không phải exactly once.
`Gateway.command` tạo pending → `tick` gửi/retry → `ack` kiểm tra ID và giá trị → applied; hết TTL → failed. Không dùng `toggle` nên phát lại không đảo đầu ra ngoài ý muốn.

Web local dùng một switch, tự cập nhật từ telemetry/ACK của cả lệnh local và RPC CoreIOT. Switch tạm khóa khi chờ xác nhận hoặc dữ liệu đã cũ. RPC được chống lặp theo thiết bị, phiên MQTT và request ID; một phiên mới có thể dùng lại request ID mà không bị nhầm với lệnh cũ trong SQLite. ID lệnh gửi xuống board vẫn tăng và lưu bền. Sau khi cập nhật mã Python, khởi động lại gateway bằng `python scripts/start_coreiot.py`, nhập token **smartroom-pc-gateway**, rồi tải lại trang web. Log `CoreIOT setFan received` cho biết lệnh cloud đã vào gateway; cần thêm trạng thái `applied` để xác nhận node đã thực hiện.

## Phân công và sử dụng AI

Nhóm xác nhận chia đều công việc: **Bùi Quốc Thái 50%** (firmware USB/I2C/GPIO, web trên board, tích hợp phần cứng, quản lý mã nguồn); **Nguyễn Vinh Anh Quân 50%** (gateway, AI, CoreIOT, tổng hợp kết quả). Hai thành viên cùng kiểm thử, viết báo cáo và chuẩn bị demo.
Bùi Quốc Thái phụ trách tổng hợp mã nguồn và thực hiện commit/đẩy cập nhật GitHub cho nhóm. Mã nguồn, tài liệu và báo cáo có trợ giúp AI; hai thành viên cùng đọc, kiểm chứng và giải thích phần công việc của mình khi bảo vệ.
Tái sử dụng thư viện Arduino/ESP-IDF, DHT20, ArduinoJson, scikit-learn, Paho và widget template ThingsBoard; ghi nguồn trong báo cáo và `coreiot/templates/PROVENANCE.json`. Gateway/firmware điều phối/dashboard HTML/test/report được viết cho dự án này.
