# Thiết lập CoreIOT theo thứ tự (T11, T12, T13, T15)

## Tiến độ đã xác nhận bằng ảnh

Người dùng đã chọn sửa switch thủ công trên dashboard đang mở. Ảnh mới cho thấy alarm **SmartRoom Environment**, mức **Major**, originator **room-node-01**; danh sách Notification có cả **New alarm** và **Alarm cleared**, lặp qua nhiều đợt dữ liệu mô phỏng. T12 và T13 đã có minh chứng chức năng qua ảnh. Cơ chế thông báo sẵn có trên tài khoản đang hoạt động; không tạo thêm notification rule trùng lặp. Chưa xác định chính xác tên notification rule/template vì chưa có export của riêng các cấu hình thông báo này.

Đã nhận đủ 4 PNG và 3 JSON export thực trong `evidence/coreiot/`; ảnh được chèn vào PDF. Kiểm tra bằng `python scripts/check_coreiot_exports.py`: switch lấy telemetry `fan` và gửi đúng boolean; đơn vị độ ẩm %, Root lọc đúng thiết bị và giữ RPC; nhánh tạo/xóa alarm đúng. Các tệp nguồn được giữ nguyên, có SHA-256 trong `evidence/coreiot_export_check.json`.

Ảnh và JSON mới ngày 26/11 đã lưu riêng trong `evidence/coreiot/`. Export có 9 widget; hai biểu đồ dùng **Aggregation=None**, cửa sổ riêng 1 giờ. `evidence/coreiot_dashboard_ai_check.json` ghi 15/15 kiểm tra cấu hình đạt. Các bản ngày 18/11 giữ nguyên để đối chiếu lịch sử. Người dùng đã thử dừng/chạy lại gateway; ngày 09/12 đã tiếp cận thiết bị tại lab và chọn một YoloUNO nối USB trực tiếp với PC. Firmware standalone đã build; chưa có minh chứng phần cứng mới.

## Công cụ tùy chọn: cập nhật tại chỗ qua REST

URL người dùng đã cung cấp trước đây: <https://app.coreiot.io/dashboards/all/0ca724e0-e352-11f1-8cd8-29dc599bec29>. Sau đó người dùng chọn dashboard khác và tự cấu hình switch. Cần đối chiếu ID với export bản đang dùng nếu muốn dùng công cụ REST; không cần chạy công cụ này trong luồng sửa thủ công hiện tại.

Chạy `python scripts/update_coreiot_dashboard.py --apply --remember-session` trong terminal khác, nhập kín tài khoản CoreIOT, rồi refresh tab hiện tại. Script sao lưu trước khi ghi; tùy chọn remember lưu phiên được Windows mã hóa để các lần cập nhật sau có thể thực hiện trực tiếp, không import lại. Xem [hướng dẫn cập nhật tại chỗ](UPDATE_EXISTING.md). Hiện script đã được kiểm thử cục bộ; chưa lưu switch lên cloud vì cần đăng nhập người dùng một lần.

## Trạng thái và bước tiếp theo

**Cập nhật 26/11/2026:** switch local và CoreIOT đã đồng bộ hai chiều, các RPC mới có ACK `applied`. Người dùng thử dừng gateway: switch báo error; chạy lại thì đồng bộ bình thường. Nguồn cảm biến vẫn mô phỏng. Xem `evidence/fan_sync_live_check.json` và `evidence/gateway_recovery_user_check.json`. Để bổ sung các ô AI trên dashboard hiện có, làm theo **Mục 6** ở cuối tài liệu; không import lại dashboard.

Ngày 18/11/2026, người dùng xác nhận Latest telemetry và các nút RPC chạy. API gateway local cổng 8081 ghi nguồn `simulation`, dữ liệu mới, outbox bằng 0 và các lệnh có RPC ID ở trạng thái applied. Đây là kiểm chứng với node mô phỏng, chưa phải quạt phần cứng.

Giữ terminal `start_coreiot.py` đang chạy. Mở **Dashboards → + → Import dashboard**, chọn `coreiot/smartroom_dashboard.json` rồi Import. Nếu nút Import nằm riêng ở thanh công cụ, chọn nút đó. Mở dashboard **SmartRoom CO3037**, vào Edit → Entity aliases và kiểm tra alias **SmartRoom sensor** trỏ đến `room-node-01`. Nếu alias không resolve, đổi thành **Single entity → Device → room-node-01** và Save.

Các file gốc có hai biểu đồ, lịch sử alarm và Single Switch; độ ẩm dùng %. Bản ngày 26/11 bổ sung năm thẻ AI/nguồn và đã sửa aggregation hai biểu đồ thành NONE; xem ảnh/JSON có hậu tố `20261126`.

### Hướng dẫn khởi tạo bản RPC trước đây

1. Giữ terminal gateway cổng 8081 đang chạy. Từ trang Dashboards, import `coreiot/smartroom_dashboard_rpc.json`. File này có tên **SmartRoom CO3037 RPC**, giữ dashboard bạn đã tạo để đối chiếu.
2. Mở dashboard mới, kiểm tra alias **SmartRoom sensor** trỏ đúng `room-node-01`. Có hai biểu đồ, hai nút **Bật quạt / Tắt quạt** và bảng alarm. Đơn vị độ ẩm đã sửa thành %, hai biểu đồ dùng chung cửa sổ 10 phút, không lấy trung bình để che đỉnh nóng ngắn.
3. Nhấn **Bật quạt** một lần; đợi phản hồi rồi mở Latest telemetry của child và kiểm tra `fan=true`. Trong dashboard local <http://127.0.0.1:8081>, lệnh mới phải chuyển `pending → applied`.
4. Nhấn **Tắt quạt**, kiểm tra `fan=false` và một lệnh applied mới. Lần thử này là RPC CoreIOT ↔ gateway ↔ node mô phỏng; chưa phải điều khiển quạt phần cứng.
5. Nếu báo thiếu widget **RPC Button**, dùng **Edit mode → Add widget → Control widgets → RPC Button**. Target là `room-node-01`, method `setFan`, params `true`/`false` (boolean), tắt **Is one way command**, timeout 10000 ms, bật hiển thị lỗi. Hướng dẫn RPC Button: <https://thingsboard.io/iot-hub/widgets/rpc-button/>.

Bản RPC đã được người dùng xác nhận chạy; các lệnh có RPC ID đã xuất hiện ở trạng thái applied trong gateway. Các bước import ở phần này chỉ dành cho khởi tạo, không cần lặp lại với dashboard hiện tại. Dùng luồng cập nhật tại chỗ ở đầu tài liệu. Bảng alarm chưa có dòng là bình thường trước khi gắn RuleChain.

## Bắt đầu ngay trên tài khoản của bạn

Trang của lớp: <https://app.coreiot.io/home>. Bạn chưa cần tạo cảm biến, dashboard hay RuleChain trước.

1. Đăng nhập, chọn **Entities → Devices** ở menu trái.
2. Nhấn **+ → Add new device** (hoặc **Add device**). Điền **Name** là `smartroom-pc-gateway`. Giữ Device profile mặc định cho lần thử đầu, bật **Is gateway**, rồi nhấn **Add**. Nếu không thấy ô gateway trong hộp tạo, mở thiết bị vừa thêm → chỉnh sửa chi tiết để bật **Is gateway** và Save.
3. Mở `smartroom-pc-gateway` → **Manage credentials**; chọn loại **Access token** nếu cần và copy token. Có phiên bản đặt nút **Copy access token** ngay trong chi tiết thiết bị. Giữ token trên máy bạn; không gửi trong cuộc trò chuyện.
4. Mở terminal VS Code ở gốc dự án và chạy `python scripts/start_coreiot.py`. Nếu bạn dùng môi trường ảo của README, chạy `.venv\Scripts\python scripts/start_coreiot.py`. Dán token khi chương trình hỏi; ký tự sẽ không hiện. Script dùng cổng dashboard **8081** để không trùng demo local 8080.
5. Mở <http://127.0.0.1:8081>. Quay lại **Entities → Devices**, tìm child **`room-node-01`**, mở tab **Latest telemetry**. Sau khoảng vài giây phải có `temperature`, `humidity`, `fan`, `seq` và `data_source=simulation`. Khi chưa thấy, đợi tải lại danh sách và kiểm tra gateway đã bật Is gateway.

Script tự tạo `runtime/coreiot_config.json`, không lưu token. Mặc định chạy mô phỏng và gửi dữ liệu sinh lên tài khoản của bạn; dùng database riêng `runtime/coreiot_simulation.sqlite3` để không phát lại lịch sử demo local trước đó. **Không cần tạo child bằng tay trong lần thử đầu**: gateway gửi connect để CoreIOT tạo/đăng ký child. Nếu server báo không đủ quyền, ghi lại thông báo để xử lý quyền hoặc tạo child theo chính sách của lớp.

Theo [tài liệu kết nối chính thức CoreIOT](https://coreiot.io/docs/ket-noi-va-gui-du-lieu/), MQTT dùng hostname **`app.coreiot.io`**, cổng **1883**. Profile riêng `gateway/config.coreiot.example.json` đặt `mqtt_tls=false`; kênh MQTT này không mã hóa. Kiểm tra endpoint ngày 18/11: TCP 1883 truy cập được, TCP 8883 bị từ chối. Ngày 26/11, telemetry và switch/RPC hai chiều đã được xác nhận với node mô phỏng. Nếu quản trị lớp cấp endpoint TLS, cập nhật hostname/cổng/TLS trong cấu hình runtime tương ứng.

Sau khi child có telemetry, mới làm các mục dashboard, RPC và RuleChain bên dưới. Khi có board, sửa `serial_port` trong runtime config rồi chạy `python scripts/start_coreiot.py --hardware`.

Dashboard, switch hai chiều, RuleChain và Web notification đã được xác nhận trên tài khoản với nguồn sensor mô phỏng. Các bước khởi tạo ở trên được giữ cho lần cài mới.
Gateway dùng MQTT Gateway API theo tài liệu ThingsBoard; telemetry và RPC mô phỏng đã chạy trên CoreIOT.
Không cần gửi mật khẩu đăng nhập hay token cho người khác. Bạn tự nhập token vào terminal trên máy mình.

## 1. Tạo gateway và child device — T08, T15

1. Đăng nhập <https://app.coreiot.io/home>. Mở **Entities → Devices** (tên menu có thể khác theo phiên bản).
2. Tạo thiết bị `smartroom-pc-gateway`, bật **Is gateway**. Nếu có lựa chọn **Overwrite activity time**, giữ thiết lập mặc định của lớp.
3. Lấy **Access token của gateway**, không phải token child device.
4. Với `app.coreiot.io`, dùng profile `gateway/config.coreiot.example.json` hoặc script bắt đầu ở trên. Nếu tự cấu hình, copy profile này thành `runtime/config.json`: `mqtt_host=app.coreiot.io`, `mqtt_port=1883`, `mqtt_tls=false`. Hostname không có `https://` hoặc `/home`. `gateway/config.example.json` là profile chung cho endpoint TLS, không phải cấu hình đã xác minh của server này.
5. Trong PowerShell tại gốc dự án, nhập kín token rồi chạy:

```powershell
$secret = Read-Host 'Gateway access token' -AsSecureString
$env:COREIOT_TOKEN = [System.Net.NetworkCredential]::new('', $secret).Password
python -m gateway.main --config runtime/config.json --cloud
```

6. Gateway gửi `v1/gateway/connect` cho child `room-node-01`, sau đó gửi `v1/gateway/telemetry`. Nếu server không tự tạo child, tạo thủ công tên **chính xác** `room-node-01`, loại `SmartRoom`, rồi kiểm tra quan hệ với gateway.
7. Tại child → Latest telemetry, phải có `temperature`, `humidity`, `fan`, `seq`, `boot`, `anomaly`, `anomaly_score`, `data_source`.
8. Chụp ảnh gateway và child; lưu vào `evidence/hardware/`. Nếu có ngắt mạng, outbox SQLite tăng và phát lại sau PUBACK. PUBACK không chứng minh RuleChain đã xử lý xong.

Có thể thử kết nối cloud với `--simulate --cloud` trước khi mang board tới lớp. Dữ liệu này luôn có `data_source=simulation`; không dùng làm bằng chứng cảm biến thật.

## 2. Dashboard từ template — T11

Nguồn tái sử dụng: template **Thermostats** chính thức của ThingsBoard, Apache-2.0;
`templates/thermostats.upstream.json` giữ bản gốc và `templates/PROVENANCE.json` ghi commit/URL/hash.
`make_dashboard.py` giữ widget nhiệt độ, độ ẩm và alarm; thay alias, bỏ map/form quản trị không dùng.

1. Mở Dashboards → Import → `coreiot/smartroom_dashboard.json`.
2. Mở Entity aliases, kiểm tra alias `SmartRoom sensor` tìm được **room-node-01**. File dùng filter `entityName` cho loại `DEVICE` theo schema ThingsBoard. Nếu phiên bản CoreIOT không tự resolve, chọn **Single entity → Device → room-node-01** rồi Save.
3. Kiểm tra hai biểu đồ và alarm table. Nếu thiếu widget `system.time_series_chart` ở phiên bản cũ, thêm widget Time series chart có sẵn và gắn hai key tương ứng. Đây là bước tương thích cần xác minh trên CoreIOT thực tế.
4. Thêm widget **Control → RPC button/switch**. Chọn child `room-node-01`, method `setFan`, params **boolean** `true`/`false`, two-way RPC, timeout 10000 ms. Không truyền chuỗi `"true"` hay object `{value:true}`.
5. Với Switch Control, chọn lấy trạng thái **Time series → fan**, method gửi `setFan`, convert `return value === true;`. Không chọn lấy trạng thái bằng RPC `getValue`. Luồng cập nhật tại chỗ cấu hình sẵn các trường này.
6. Thử quạt thật. Gateway chỉ trả `success:true` sau ACK node; không có ACK sẽ hết hạn sau 5 giây. Firmware tự tắt đầu ra sau lease 30 giây và telemetry cập nhật lại.
7. Export dashboard **từ tài khoản thực** vào `evidence/hardware/coreiot_dashboard.verified.json`, chụp ảnh và ghi timestamp demo.

## 3. RuleChain — T12

Import `coreiot/smartroom_rulechain.json` vào Rule chains. Đặt `root=false`; giữ nguyên root chain của tài khoản.
Trong Root Rule Chain, thêm Script Filter JavaScript `return metadata.deviceName === "room-node-01";`. Chuyển đường **Post telemetry** của Message Type Switch vào filter: **True → Rule Chain gọi SmartRoom alarms**, **False → Save Timeseries hiện có**. Child chain đã lưu timeseries nên không cần đồng thời nối Post telemetry trực tiếp vào Save Timeseries. Giữ nguyên các nhánh Post attributes và RPC. Đây là sơ đồ đã được người dùng cấu hình và gửi ảnh.

Nếu JSON khác schema của phiên bản CoreIOT, dựng bằng giao diện với cùng các node sau:

1. **Message Type Switch**: chỉ `Post telemetry` vào Save Timeseries.
2. **Save Timeseries**: lưu dữ liệu; Success → Script Filter `High or anomaly`.
3. **Script Filter** chạy JavaScript trong `rulechain/smartroom_filter.js`.
4. Nhánh True → **Create alarm**, type `SmartRoom Environment`, severity `MAJOR`, originator là child device, propagate=false.
5. Nhánh False → Script Filter dùng `rulechain/smartroom_clear.js`; True → **Clear alarm** cùng type.
6. Alarm details chứa temperature, humidity, anomaly và data_source. Giá trị trong vùng 30–32 °C hoặc 75–80 %RH giữ trạng thái cảnh báo trước đó.

Thử giá trị nóng → vùng trung gian → bình thường; alarm phải tạo → giữ → clear. Lưu ảnh chain và alarm thực tế.

## 4. Notification — T13

Alarm xuất hiện trong bảng **chưa đồng nghĩa** đã gửi notification. Với tài khoản hiện tại, ảnh Notification đã chứng minh nhận Web notification cho cả tạo/xóa `SmartRoom Environment`, nên không cần cấu hình thêm. Chỉ làm các bước dưới đây nếu triển khai tài khoản khác chưa có thông báo phù hợp.

1. Mở Notification Center (nếu tài khoản có), tạo Recipient là user của nhóm.
2. Tạo template `SmartRoom environment warning`, nội dung chứa thiết bị, mức cảnh báo và thời gian. Chọn In-app; thêm email nếu server lớp đã cấu hình SMTP.
3. Tạo Notification rule với trigger **Alarm created**, lọc alarm type `SmartRoom Environment`, severity `MAJOR`, gắn template và recipient.
4. Nếu server không có Notification Center, từ đầu ra **Created** của Create alarm dùng node Send email; cần SMTP hợp lệ do người quản trị lớp cấp. Không tự nhận T13 khi chưa nhận được thông báo thật.
5. Tạo một alarm mới và chụp **thông báo đã nhận**. Tránh gửi lặp mỗi chu kỳ 2 giây: trigger theo alarm mới, không theo mọi bản tin nóng.

## 5. Minh chứng phải bổ sung trước nộp

- Ảnh mạch, Serial log từ hai node, GPIO/pinout đã xác nhận.
- Ảnh web server tại `192.168.4.1` và điều khiển thực tế (PC gateway đang chạy).
- Ảnh CoreIOT gateway-child, telemetry, template dashboard/RPC, RuleChain, alarm và notification.
- CSV đo độ trễ thực tế và video 5–10 phút. `docs/DEMO.md` là kịch bản, chưa phải video đã quay.
- Kiểm tra mã môn CO3037 và lớp CC01 trong `report/metadata.json`, cập nhật video/dashboard URL, chạy lại `python scripts/build_report.py`.

T14 OTA không triển khai. Không nhận điểm T01 vì cảm biến I2C chạy Arduino, không chạy Tasmota. Không nhận T04/T05 vì AI chạy PC, không phải TinyML trên board.

## 6. Hoàn thiện dashboard hiện tại khi chưa có mạch

Luồng telemetry, switch và RuleChain đang hoạt động. Người dùng đã bổ sung các thẻ AI theo hướng dẫn dưới đây và xác nhận hoàn tất. Datasource là **`room-node-01`**. Bản CoreIOT đang dùng có **Value card**, **Label & value card** và **Status widget**; danh sách thực tế không có tên Simple card.

### Bước 1 — Kiểm tra các key đã có

Giữ `python scripts/start_coreiot.py` chạy với token của **smartroom-pc-gateway**. Mở **Devices → room-node-01 → Latest telemetry** và kiểm tra các key sau có thời gian cập nhật mới: `ai_available`, `anomaly`, `anomaly_score`, `inference_ms`, `data_source`. Không cần gửi thêm payload hoặc tạo attribute thủ công.

### Bước 2 — Thêm các thẻ Latest values

Mở dashboard SmartRoom → **Edit** → **Add widget**. Với số/chuỗi, chọn **Cards → Value card** hoặc **Label & value card**, datasource **Device → room-node-01** (hoặc alias SmartRoom sensor), key loại **Time series**. Với hai trạng thái boolean, chọn **Status indicators → Status widget** và cấu hình như bước 3. Tiêu đề dùng tiếng Anh:

| Tiêu đề | Key | Cách trình bày |
|---|---|---|
| AI Availability | `ai_available` | Status widget; true = MODEL READY, false = MODEL UNAVAILABLE |
| Anomaly Detection | `anomaly` | Status widget; true = ANOMALY (đỏ), false = NORMAL (xanh) |
| Anomaly Score | `anomaly_score` | Value card; 4 chữ số thập phân, không đơn vị; score < 0 là bất thường |
| Inference Time | `inference_ms` | Value card; đơn vị `ms`, 2 chữ số thập phân; thời gian AI trên PC |
| Data Source | `data_source` | Value card; hiển thị chuỗi `simulation`/`hardware` |

Chọn **Latest value**, không dùng AVG cho các thẻ trạng thái/score. Nếu widget có tùy chọn hiển thị thời gian cập nhật, bật nó để phân biệt giá trị gần nhất với dữ liệu mới đang tới. `Active` hoặc giá trị cũ còn trên thẻ không thay thế việc kiểm tra timestamp.

### Bước 3 — Cấu hình Status widget và nhãn

Với **Status widget**, giữ target **room-node-01**. Nhấn bút chì cạnh **Initial state**: Action = **Get time series**, key = `ai_available` hoặc `anomaly`, converter = None, **'On' when result is = True**. Disabled state = **Do nothing / False**. Trong **Card style**, chỉnh riêng cả On và Off:

| Widget | On | Off |
|---|---|---|
| AI Availability | Label: AI Availability; Status: MODEL READY; xanh | Label: AI Availability; Status: MODEL UNAVAILABLE; xám |
| Anomaly Detection | Label: Anomaly Detection; Status: ANOMALY; đỏ | Label: Anomaly Detection; Status: NORMAL; xanh |

On/Off ở Card style là chọn bộ cấu hình giao diện, độc lập với telemetry. Lưu cả hai kiểu rồi Apply/Save dashboard. Dấu score và cờ anomaly phải khớp khi so cùng mẫu. Icon của Anomaly Score nên trung tính (information), tránh tam giác đỏ cố định khi score bình thường.

**Cấu hình thực đã xác nhận trong export 26/11:** Anomaly Detection đặt **'On' when result is = False**, Card style On = Normal/xanh, Off = Anomaly/đỏ. Cách này cũng đúng vì `anomaly=false` hiển thị NORMAL và `anomaly=true` hiển thị ANOMALY. Giữ điều kiện và hai kiểu hiển thị nhất quán; không chỉ đổi một phía theo ví dụ ở bảng trên.

Nếu dùng **Label & value card** thay cho Status widget, có thể đổi boolean thành chữ bằng **Use data post-processing function** ở cấu hình data key. Chỉ dán thân hàm dưới đây; các hàm này không áp dụng cho Initial state của Status widget.

Với key `anomaly`:

```javascript
if (value === true || value === 'true') return 'ANOMALY';
if (value === false || value === 'false') return 'NORMAL';
return 'NO DATA';
```

Với key `ai_available`:

```javascript
if (value === true || value === 'true') return 'MODEL READY';
if (value === false || value === 'false') return 'MODEL UNAVAILABLE';
return 'NO DATA';
```

Với key `data_source`:

```javascript
if (value === 'simulation') return 'SIMULATION';
if (value === 'hardware') return 'HARDWARE';
return 'UNKNOWN';
```

Data Source có thể giữ nguyên `simulation` như giao diện người dùng đã cấu hình. Switch Fan tiếp tục đọc boolean, không chuyển key `fan` thành chuỗi.

### Bước 4 — Sắp xếp và lưu

- Hàng đầu: AI sẵn sàng, bất thường, score, thời gian suy luận, nguồn dữ liệu.
- Hàng giữa: hai biểu đồ nhiệt độ/độ ẩm hiện có. Dùng cửa sổ 10 phút để dễ theo dõi chu kỳ mô phỏng; đặt aggregation **None** nếu đang AVG.
- Hàng dưới: switch Fan và bảng Alarms. Giữ nguyên `setFan` và RuleChain đang hoạt động.
- Có thể thêm biểu đồ `anomaly_score` với đường tham chiếu **0** để thấy các lần đổi dấu. Score không phải phần trăm chính xác hoặc xác suất nguy hiểm.
- Lưu từng widget và **Save dashboard**. Qua chu kỳ nóng/bình thường, đối chiếu thẻ `anomaly`, score và timestamp; alarm có thể còn giữ trong vùng hysteresis.

### Bước 5 — Lưu minh chứng sau khi hoàn thiện

Export dashboard mới từ CoreIOT, lưu thành `evidence/coreiot/smartroom_dashboard_20261126.json` và ảnh cùng ngày. Bản này bổ sung cho export cũ, không ghi đè để giả như cấu hình mới đã có trước đây. Trong báo cáo, dữ liệu vẫn phải ghi rõ **simulation**. Không cần tạo thêm Notification rule vì cơ chế hiện tại đã nhận thông báo.

Tham khảo giao diện và hàm xử lý hiển thị: [Widgets](https://thingsboard.io/docs/user-guide/widgets/), [Simple card](https://thingsboard.io/iot-hub/widgets/simple-card/), [Data post-processing function](https://thingsboard.io/docs/user-guide/advanced-data-key-configuration/#data-post-processing-function).
