# Hướng dẫn quay demo SmartRoom — CO3037, CC01

Phương án hiện tại: **1 YoloUNO + DHT20 + module quạt + LCD1602 + PC gateway/AI + CoreIOT**. Bản dựng dự kiến **9 phút 40 giây**. Đọc lời thoại từ [VIDEO_SCRIPT.md](VIDEO_SCRIPT.md); dùng tài liệu này để chuẩn bị và quay từng cảnh.

**Cập nhật sau quay:** video cuối thực tế dài **5 phút 15 giây**, đã gắn link trong báo cáo và README. Timeline dưới đây là kế hoạch trước quay; mốc minh chứng thực tế nằm trong phụ lục báo cáo và `evidence/video_review_20261211.json`. Xem [danh sách nộp bài](SUBMISSION.md).

## 1. Đối chiếu đề và phạm vi minh chứng

Nguồn: [Project_Annoucement_IoT.pdf](../Project_Annoucement_IoT.pdf), theo số trang thực của file:

- Trang 1: CoreIOT, ESP32-S3/YoloUNO, nhiều thiết bị phối hợp; chọn mô hình trực tiếp hoặc IoT Gateway; ghi rõ phần kế thừa/phần phát triển.
- Trang 2–3: từng yếu tố công nghệ phải hoạt động và có minh chứng. Công nghệ tối đa 8 điểm, báo cáo tối đa 2, nâng cao tối đa 1, tổng cuối tối đa 10.
- Trang 3, mục 4: video **khuyến nghị 5–10 phút**, thể hiện từng tính năng đăng ký hoạt động thực tế; đưa link vào báo cáo. Nộp PDF, GitHub có README, bảng tự đánh giá và bảng phân công.
- Trang 4: khai báo phạm vi dùng AI; từng thành viên phải giải thích được công việc mình phụ trách.

Đây là ánh xạ mục tiêu, **không phải điểm đã được công nhận**:

| Mục | Minh chứng cần quay | Cảnh |
|---|---|---|
| T07 | Web **trên YoloUNO** tại `192.168.4.1`, hiển thị và điều khiển thực | 04 |
| T08 | USB node → PC → CoreIOT; lệnh chiều về và ACK | 03, 05, 09 |
| T09 | Model phân tích trên PC, gửi score/cờ AI lên cloud | 06 |
| T10 | Dashboard PC giám sát và điều khiển | 03 |
| T11 | Dashboard kế thừa template, biểu đồ/thẻ và điều khiển | 05, 10 |
| T12 | RuleChain tạo/clear alarm theo telemetry | 07 |
| T13 | Thông báo **thực nhận** khi vượt ngưỡng, không chỉ dòng alarm | 07 |
| T15 | Gateway cloud, child, telemetry/RPC đồng bộ hai chiều | 05 |
| N06 | Dashboard riêng phát hiện sự kiện, journal bền và CSV | 08 |

Không nhận T01 chỉ vì có I2C Arduino; không đăng ký T04/T05 TinyML, T06 ESP-NOW, T14 OTA hoặc N03 LVGL bằng LCD1602. Web responsive cũng không tự là ứng dụng mobile N05.

Đã có minh chứng mạch ngày 11/12/2026: firmware standalone, DHT20 gửi `hardware`, quạt quay/dừng với ACK, LCD hiển thị số đo và đổi Fan ON/OFF. Xem [initial_check_20261211.json](../evidence/hardware/initial_check_20261211.json) và [lcd1602_check_20261211.json](../evidence/hardware/lcd1602_check_20261211.json).

Ảnh/export cloud 18/11 và 26/11 dùng **simulation**. Người dùng đã chạy CoreIOT với mạch ở lab, nhưng trước quay phải tập đủ **RPC cloud → quạt thật**, **web AP → quạt**, **alarm/notification từ hardware** và **phục hồi gateway trên mạch thật**. Chỉ kết luận thành công sau khi thao tác và quan sát đúng. Đầu vào demo là hardware không đồng nghĩa model đã được train bằng dữ liệu thật.

## 2. Chuẩn bị trước khi bấm quay

### Mạch và phần mềm

1. Kiểm tra DHT20 ở cổng **đỏ I2C1**, LCD ở cổng **đỏ I2C2**, quạt ở cổng **trắng D4–D3**. Code dùng **D3/GPIO6**. Không chuyển LCD sang D6–D5.
2. Nối USB với PC. Lần gần nhất dùng **COM11**; nếu cổng đổi, sửa `serial_port` trong `runtime/coreiot_config.json`. Để board, quạt và LCD chung một khung hình.
3. Đặt cảm biến xa nguồn nhiệt laptop, chờ ổn định. Tập một lượt tạo và phục hồi alarm bằng điều kiện môi trường thật trước khi quay chính.
4. Mở PowerShell tại **gốc repo** `C:\Study\IOT\BTL`:

   ```powershell
   python -m serial.tools.list_ports -v
   python scripts/start_coreiot.py --hardware
   ```

5. Nhập token của **smartroom-pc-gateway** ngoài cảnh quay. Chờ log `SmartRoom HARDWARE`, `USB node connected`, `CoreIOT MQTT connected`. Không quay credentials, token hoặc password.
6. Mở sẵn dashboard PC **http://127.0.0.1:8081**, dashboard CoreIOT, Devices/Latest telemetry của `room-node-01`, RuleChain, Notification Center, báo cáo PDF, GitHub và `evidence/ai_comparison.png`.
7. Xác nhận dữ liệu không stale, nguồn `hardware`, `ai_available=true`; outbox giảm về 0 khi cloud kết nối. **Không mở Monitor All/Serial Monitor cùng gateway**, vì tranh cổng COM.
8. Muốn quay JSON mà không mở thêm COM, dùng **http://127.0.0.1:8081/api/state**.
9. Điện thoại cho T07 vào AP **SmartRoom-Node**, giữ kết nối dù không có Internet, mở **http://192.168.4.1**, đăng nhập trước khi quay. **PC giữ Internet riêng**, không chuyển PC sang AP board.

### Lưu số liệu thật

Khi gateway đã có mẫu mới, chạy ở terminal thứ hai:

```powershell
python scripts/record_hardware.py --url http://127.0.0.1:8081 --seconds 600 --output evidence/hardware/demo_take01.jsonl
```

Đổi `take01` sang tên khác khi quay lại, tránh ghi đè. **Dừng recorder trước cảnh dừng gateway**; script chưa tự chờ HTTP server khởi động lại. Sau restart có thể ghi file riêng `demo_take01_after_restart.jsonl`. Không ghép hai file thành log liên tục giả.

### Hình và tiếng

- Quay ngang, ưu tiên 1080p/30 fps, chữ đủ lớn để đọc trên video.
- Có bản quay màn hình PC và bản camera thấy **tay thao tác → quạt → LCD**. Cảnh điện thoại AP cần thấy địa chỉ `192.168.4.1` và phản ứng của mạch trong cùng lượt.
- Đọc tên cảnh hoặc vỗ tay ở đầu để căn hai bản quay. Chừa vài giây trước/sau thao tác; dùng một nguồn tiếng chính để tránh vọng.
- Có thể cắt đoạn mở tab, nhập token và chờ cảm biến hồi phục. Ghi chú khi rút ngắn thời gian; không suy ra độ trễ từ clip đã cắt hoặc ghép hai lượt thử khác nhau.

## 3. Timeline và người trình bày

Mốc dưới là **kế hoạch**; thay bằng timestamp thực sau dựng. Thái và Quân mỗi người phụ trách **4 phút 50 giây**. Công việc dự án chia 50/50, Thái tổng hợp và commit GitHub.

| Cảnh | Mốc dự kiến | Người nói | Nội dung | Tên clip |
|---|---|---|---|---|
| 01 | 0:00–0:35 | Thái | Giới thiệu, bài toán, mô hình gateway | `01_intro` |
| 02 | 0:35–1:15 | Thái | Phần cứng và LCD | `02_hardware` |
| 03 | 1:15–2:05 | Thái | Dashboard PC, hardware, ACK | `03_local` |
| 04 | 2:05–2:55 | Thái | Web trên board | `04_board_web` |
| 05 | 2:55–4:10 | Quân | CoreIOT và đồng bộ hai chiều | `05_cloud_sync` |
| 06 | 4:10–5:10 | Quân | AI live và đánh giá | `06_ai` |
| 07 | 5:10–6:40 | Quân | RuleChain, alarm và notification | `07_alarm` |
| 08 | 6:40–7:20 | Quân | Journal và CSV | `08_journal` |
| 09 | 7:20–8:35 | Thái | Dừng/chạy lại gateway | `09_recovery` |
| 10 | 8:35–9:15 | Thái | Code, báo cáo, phân công, nguồn | `10_submission` |
| 11 | 9:15–9:40 | Quân | Kết quả, hạn chế, hướng tiếp theo | `11_conclusion` |

## 4. Các bước quay từng phần

### Cảnh 01 — Introduction

**Quay:** hai thành viên cạnh mạch hoặc title card. Ghi SmartRoom, CO3037, CC01; Bùi Quốc Thái — 2353086; Nguyễn Vinh Anh Quân — 2353007.

1. Đọc lời phần 01 trong file script.
2. Mở `report/figures/architecture.png`, chỉ node → USB → PC → CoreIOT và chiều lệnh ngược lại.
3. Hình kiến trúc tổng thể hiện chưa vẽ riêng LCD; LCD là ngoại vi trên node, sẽ được quay ở cảnh 02.

**Đạt:** hiểu bài toán và mô hình thực, không nhầm thành hai board ESP-NOW hay node nối cloud trực tiếp.

### Cảnh 02 — Hardware and LCD

**Quay:** cận board, nhãn cổng, DHT20, module quạt, LCD và USB.

1. Chỉ DHT20/I2C1, LCD/I2C2, quạt/D4–D3 và PC.
2. Giữ LCD có nhiệt độ/độ ẩm và `Fan: OFF` ít nhất 5 giây.
3. Chỉ module điều khiển quạt; không rút dây để giới thiệu.
4. Đọc lời phần 02. Trình bày đúng một YoloUNO tích hợp các ngoại vi và PC, không tự gọi ngoại vi là nhiều node không dây độc lập.

**Đạt:** mạch thật khớp code; LCD có số đo, không dùng LCD để nhận LVGL.

### Cảnh 03 — Local Gateway Dashboard

**Quay:** dashboard PC và góc phụ quạt/LCD.

1. Cho thấy dữ liệu mới, nhiệt độ/độ ẩm. Nếu dashboard chưa ghi đủ key, mở `/api/state` để chỉ `data_source=hardware`, `boot`, `seq`, tuổi mẫu.
2. Bật Fan trên web PC, giữ hình quạt quay và LCD ON khoảng 3–5 giây.
3. Cho thấy `applied`/`Device ACK` hoặc journal `command_applied`.
4. Tắt Fan, quay quạt dừng, LCD OFF và xác nhận mới.
5. Đọc lời phần 03. `pending` có thể rất ngắn; không làm chậm firmware chỉ để quay trạng thái này.

**Đạt:** điều khiển thực với ACK; HTTP 202 hay PUBACK đơn thuần không thay cho phản ứng của mạch.

### Cảnh 04 — On-device Web Server

**Quay:** điện thoại có thanh địa chỉ `192.168.4.1`, quạt/LCD của cùng lượt thao tác.

1. Điện thoại giữ AP board, PC giữ Internet và gateway chạy.
2. Mở trang SmartRoom Node, chỉ dữ liệu DHT20 và `sensor_ok`.
3. Bấm **Fan On**, chờ quạt/LCD ON; **Fan Off**, chờ quạt/LCD OFF.
4. Đọc lời phần 04: web phục vụ trên board, còn yêu cầu lệnh qua PC để cấp ID và ACK.

**Đạt:** T07 có cả hiển thị và điều khiển trên web board. Dashboard PC không thay được cảnh này.

### Cảnh 05 — CoreIOT and Two-way Synchronization

**Quay:** màn hình PC, kèm góc phụ quạt/LCD.

1. Mở Devices: `smartroom-pc-gateway`, `room-node-01`; chỉ thuộc tính gateway, không mở credentials.
2. Latest telemetry của **child**: số đo, fan, `data_source=hardware`, các key AI và thời gian cập nhật.
3. Mở dashboard: hai biểu đồ, Fan, các thẻ AI và Alarms.
4. **Cloud → node:** bật trên CoreIOT; quay quạt/LCD ON và switch PC đổi theo. Log nhận RPC chưa đủ, phải có applied và quạt thật.
5. **Local → cloud:** tắt trên web PC; quay quạt/LCD OFF và switch CoreIOT cập nhật.
6. Đọc lời phần 05; giữ đúng hai lượt thao tác đó, không ghép phản ứng từ một lần khác.

**Đạt:** telemetry theo child và RPC hai chiều, phục vụ T08/T11/T15. Đèn Active riêng lẻ không chứng minh các luồng này.

### Cảnh 06 — Gateway AI

**Quay:** thẻ AI live, rồi `evidence/ai_comparison.png` hoặc trang đánh giá AI của báo cáo.

1. Chỉ **AI Availability**, **Anomaly Score**, **Anomaly Detection**, **Inference Time**, **Data Source**.
2. Score không âm thì đọc nhánh NORMAL; score âm thì đọc nhánh ANOMALY. Không đọc ngược với màn hình.
3. Nêu model `ai/model.joblib` chạy trên PC, không phải TinyML; kết quả được gửi lên CoreIOT.
4. Hiện kết quả tập sinh độc lập **1.200 mẫu**: AI accuracy **98,58%**, luật ngưỡng **99,67%**; giữ nhãn dữ liệu sinh.
5. Đọc lời phần 06. AI chưa tự bật quạt; inference time không phải độ trễ cảm biến → cloud.

**Đạt:** suy luận hoạt động và có đánh giá trung thực. Mẫu hardware đang vào model không biến tập train thành dữ liệu thật.

### Cảnh 07 — RuleChain, Alarms and Notifications

**Quay:** chain, mẫu cảm biến thật, alarm và notification mới. Có thể quay clip tạo/phục hồi trước rồi dựng đúng thứ tự.

1. Tập đưa hệ thống về điều kiện clear: nhiệt độ **≤30°C**, độ ẩm **≤75%**, **anomaly=false**; chờ alarm cũ tự clear. Không đổi model/ngưỡng giữa các cảnh.
2. Root Rule Chain: chỉ filter `room-node-01`, nhánh sang **SmartRoom alarms**, giữ đường RPC.
3. SmartRoom alarms: lưu timeseries → **High or anomaly** → tạo alarm; nhánh phục hồi → clear cùng type.
4. Tăng nhiệt thực bằng cách đưa tay gần cảm biến, không chạm chân mạch. **Ưu tiên đạt nhiệt độ ≥32°C** để chứng minh vượt ngưỡng cho T13; ngưỡng độ ẩm là ≥80%. Không nhập số giả lên cloud trong clip hardware.
5. Quay alarm mới **SmartRoom Environment**, **Major**, originator **room-node-01**, trạng thái active và thời gian mới.
6. Mở chuông/Notification Center, quay **New alarm thực nhận** của lượt thử. Alarm table không thay cho thông báo.
7. Đưa cảm biến về môi trường bình thường, có thể hỗ trợ bằng quạt; chờ đủ ba điều kiện clear. Quay **Cleared tự động**; nếu có notification Alarm cleared thì quay thêm.
8. Đọc lời phần 07. Nếu cắt đoạn chờ nguội, chèn “Đã rút ngắn thời gian chờ cảm biến phục hồi”; không gọi đó là phép đo độ trễ.

**Đạt:** tạo/clear bởi chain, có notification thực nhận. Nếu mới chỉ AI=true mà nhiệt độ chưa đạt 32°C, gọi đúng là cảnh báo AI, cần thêm cảnh vượt ngưỡng để minh chứng riêng nhiệt độ. Nếu phòng không đạt điều kiện clear, ghi đúng kết quả và quay bổ sung trong điều kiện phù hợp; không Clear thủ công rồi nói tự phục hồi.

### Cảnh 08 — Event Journal and CSV

**Quay:** bảng nhật ký riêng → file CSV.

1. Chỉ sự kiện mới từ cảnh 07: `threshold_raised/cleared` hoặc `ai_anomaly_raised/cleared`, đúng với dữ liệu thực sự xuất hiện.
2. Chỉ thiết bị, thời gian, nội dung; thêm `command_pending/applied` nếu cần.
3. Bấm xuất CSV, mở bằng trình đọc CSV/VS Code; quay các cột `id,timestamp_unix,device,kind,detail` và hàng vừa sinh.
4. Refresh dashboard cho thấy lịch sử vẫn còn; đọc lời phần 08.

**Đạt:** N06 có phát hiện, lưu và xuất sự kiện, không chỉ có biểu đồ.

### Cảnh 09 — Gateway Recovery

**Quay:** PC/CoreIOT, terminal, góc LCD. Phương án chính là dừng ứng dụng, không gọi là ngắt Internet.

1. Để Fan OFF, dừng recorder riêng nếu đang ghi.
2. Quay dữ liệu mới rồi Ctrl+C gateway.
3. Quay web PC hiện **Không kết nối gateway**/khóa switch. Đây là mất HTTP gateway, không phải riêng cảm biến stale.
4. Quay LCD vẫn cập nhật. Có thể gửi RPC cloud và chờ error/timeout thực; không dùng khung hình switch vừa gạt để khẳng định lệnh thành công.
5. Chạy lại `python scripts/start_coreiot.py --hardware`, nhập token ngoài cảnh quay. Giữ SQLite và NVS, không xóa để “làm sạch”.
6. Sau kết nối, refresh PC, xác nhận mẫu mới/hardware; bật/tắt một lần từ cloud, quay ACK và quạt/LCD.
7. Chỉ journal cũ vẫn còn; đọc lời phần 09 sau khi kết quả đúng.

**Đạt:** mất kết nối được nhận biết và có phục hồi thực. Không nêu thời gian trung bình, số gói gửi bù, thử mất điện hoặc ổn định 24 giờ nếu chưa đo.

**Phương án thay thế — outbox:** chỉ chọn sau khi tập thành công. Giữ gateway/USB chạy, ngắt Internet PC khoảng 20–30 giây; quay mẫu local tiếp tục và outbox tăng; nối Internet lại, quay outbox giảm và cloud cập nhật. Đọc nhánh “ngắt Internet” trong script. Không suy ra gửi bù từ clip dừng ứng dụng. Nếu quay cả hai phương án, rút gọn cảnh khác để giữ thời lượng.

### Cảnh 10 — Source Code, Report and Contribution

**Quay:** GitHub/README, code, evidence, báo cáo.

1. Hiện các thư mục `firmware`, `gateway`, `ai`, `coreiot`, `tests`, `report`, `evidence`.
2. Lướt `standalone.cpp` (DHT20/LCD/quạt/web/USB), `gateway/core.py` (kiểm tra dữ liệu, SQLite, ACK/outbox), `ai/` (train/evaluate).
3. Hiện kết quả test phần mềm và `evidence/hardware/`. Không đọc timing HTTP/polling hay inference thành độ trễ toàn hệ thống.
4. Chỉ nguồn template `coreiot/templates/PROVENANCE.json`, thư viện và khai báo AI hỗ trợ.
5. Cho thấy báo cáo sáu phần, bảng tự đánh giá và phân công 50/50. Bản chốt **11/12** đã bổ sung log lab/LCD, khung hình thực và link video; không dùng timeline dự kiến để thay mốc video thật.
6. Đọc lời phần 10.

### Cảnh 11 — Conclusion

**Quay:** toàn cảnh hệ thống hoặc tổng hợp các phần vừa demo.

Đọc phần 11, chỉ tổng kết những cảnh đã quay thành công. Nêu thu dữ liệu phòng thật, đánh giá AI và thử dài hạn là hướng tiếp theo; kết bằng tên hai thành viên và lời cảm ơn.

## 5. Xử lý trục trặc trước khi quay lại

| Hiện tượng | Xử lý |
|---|---|
| COM Access denied | Đóng Monitor All/Serial Monitor hoặc gateway giữ cổng; không mở hai gateway cùng COM. |
| Không phát mẫu sau nạp | Xác minh COM, thử RST không giữ BOOT; không xóa NVS tùy tiện. |
| Vào AP rồi cloud mất | PC cần giữ Internet riêng; điện thoại dùng AP board. |
| Switch PC bị khóa | Kiểm tra stale, pending, hoặc gateway ngừng; chưa thể kết luận quạt hỏng. |
| Quạt tự tắt | Lease 30 giây tính từ lệnh bật mới được áp dụng; retry cùng ID không gia hạn. |
| Score âm dưới 32°C | AI và ngưỡng là hai cơ chế khác nhau; không đổi score sang phần trăm. |
| Không có notification mới | Kiểm tra có alarm mới hay chỉ cập nhật alarm active; phục hồi thật trước lượt tạo tiếp. |
| Alarm chưa clear | Cần ≤30°C, ≤75%RH và không anomaly; chỉ giảm xuống dưới 32 chưa đủ. |
| Recorder dừng lúc restart | Dừng/khởi động lượt ghi sau khi HTTP trở lại; giữ các log riêng. |

## 6. Dựng, lưu minh chứng và nộp

1. Giữ clip PC/camera gốc theo tên cảnh và take. Video lớn có thể lưu ngoài Git; repository giữ link và minh chứng cần thiết.
2. Lưu ảnh rõ của mạch/LCD, web AP, lệnh applied, gateway-child/telemetry, dashboard hardware, chain, alarm/notification mới, journal/CSV và phục hồi. Tạo thư mục có ngày/take dưới `evidence/`; giữ nguyên minh chứng mô phỏng cũ.
3. Dựng theo timeline, gắn tên cảnh và mã T/N. Đồng bộ hình thao tác và phản ứng phần cứng của **cùng lượt**. Ghi chú nếu cắt thời gian chờ; không tính độ trễ từ video đã cắt.
4. Xem lại chữ/tiếng, thông tin bí mật, nguồn hardware/simulation; không gọi AI là TinyML hay LCD là LVGL, không nói “đã đạt 10 điểm”.
5. Xuất `SmartRoom_CO3037_CC01_demo.mp4`; upload và thử quyền xem từ tài khoản khác hoặc trình duyệt chưa đăng nhập.
6. Thay mốc dự kiến bằng timestamp thực trong mô tả video. Cập nhật `video` và ngày chốt ở `report/metadata.json`; cập nhật nội dung báo cáo về mạch/LCD và minh chứng mới trước dựng PDF.
7. Khi cập nhật số liệu test/build trong báo cáo, chạy ở gốc repo:

   ```powershell
   python scripts/verify.py --firmware
   python scripts/build_report.py
   ```

8. Kiểm tra PDF `report/CO3037_CC01_IoTReport.pdf`, bảng tự đánh giá/phân công, quyền GitHub của giảng viên, link video trong báo cáo và các tệp LMS. Thái tổng hợp, commit cho cả nhóm theo phân công đã thống nhất.

## 7. Câu hỏi vấn đáp nên tập

1. **Vì sao một board?** Nhóm tích hợp DHT20, quạt, LCD trên YoloUNO và PC gateway. Đề ghi nhiều thiết bị phối hợp nhưng không nêu số board tối thiểu; trình bày đúng để giảng viên đánh giá, không gọi ngoại vi là các node không dây độc lập.
2. **Vì sao I2C không nhận T01?** T01 yêu cầu Tasmota, dự án chạy Arduino.
3. **T07 khác T10?** T07 là web board `192.168.4.1`; T10 là web PC `127.0.0.1:8081`. LCD không thay web T07.
4. **PUBACK khác ACK node?** Broker đã nhận khác firmware đã áp dụng. ACK GPIO cũng chưa đo tốc độ quạt.
5. **Timeout có nghĩa quạt chưa bật?** Không chắc; có thể lệnh đã áp dụng nhưng mất ACK, cần đối chiếu telemetry.
6. **AI học dữ liệu thật chưa?** Chưa; model hiện train/evaluate dữ liệu sinh, đang suy luận mẫu hardware. Cần tập thật theo phiên/phòng và nhãn độc lập.
7. **AI tốt hơn ngưỡng không?** Tập gốc AI accuracy 98,58%, ngưỡng 99,67%; không khẳng định hơn. Normal dịch phân bố có FPR AI 20,1%; tập bất thường hiếm có precision 59,70%.
8. **Vì sao QoS 1 có thể lặp?** Broker nhận nhưng gateway chưa xóa outbox trước restart; ngữ nghĩa at least once.
9. **Vì sao giữ DB?** DB giữ lịch sử và ID tăng; xóa DB trong khi node giữ ID NVS có thể khiến lệnh bị từ chối.
10. **PC ngừng thì sao?** Node vẫn lấy mẫu/LCD/web có thể xem dữ liệu; đường lệnh web node cần PC cấp ID/ACK, lệnh bật có lease; cloud và web PC phụ thuộc gateway.
