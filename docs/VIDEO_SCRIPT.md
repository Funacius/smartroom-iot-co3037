# Lời thuyết trình video SmartRoom — CO3037, CC01

Bản đọc cho video dự kiến **9 phút 40 giây**, đi cùng [hướng dẫn quay từng cảnh](DEMO.md). Đọc phần trích dẫn; phần “Thao tác” là chỉ dẫn, không đọc lên. Dành thời gian cho thao tác/quan sát; chọn nhánh khớp màn hình, không đọc tất cả các nhánh.

Đây là bản lời đọc trước quay. Video cuối đã được người dùng hoàn thành, dài **5 phút 15 giây**; bản nộp dùng link Drive và các mốc thực trong phụ lục báo cáo, không lấy timeline kế hoạch này làm minh chứng.

Theo kế hoạch, **Bùi Quốc Thái** và **Nguyễn Vinh Anh Quân** mỗi người trình bày 4 phút 50 giây. Công việc chia 50/50; Thái tổng hợp và commit GitHub. Nhãn cảnh dùng tiếng Anh, lời nói tiếng Việt.

## 01 — Introduction | 0:00–0:35 | Bùi Quốc Thái

Thao tác: tên đề tài, CO3037, CC01, tên/MSSV hai bạn; toàn cảnh hệ thống rồi kiến trúc.

> Kính chào thầy. Nhóm chúng em gồm Bùi Quốc Thái, mã số sinh viên 2353086, và Nguyễn Vinh Anh Quân, mã số sinh viên 2353007, lớp CC01, môn CO3037.
>
> Nhóm thực hiện SmartRoom để giám sát nhiệt độ, độ ẩm phòng, phát hiện và lưu sự kiện, đồng thời điều khiển quạt từ xa. Hệ thống dùng một YoloUNO kết nối các ngoại vi, truyền dữ liệu USB đến máy tính làm IoT Gateway, sau đó đồng bộ với CoreIOT. Video sau trình bày hoạt động trên mạch thật.

## 02 — Hardware and LCD | 0:35–1:15 | Bùi Quốc Thái

Thao tác: chỉ module/cổng, giữ cận LCD đang có số đo.

> Đây là mô hình thực tế của nhóm. DHT20 đo nhiệt độ và độ ẩm không khí, nối vào I2C1. LCD1602 nối I2C2 để xem số đo và trạng thái quạt ngay tại board. Module quạt nối D4–D3, trong code dùng D3 tương ứng GPIO6. Cáp USB nối YoloUNO với máy tính.
>
> Cảm biến và LCD dùng chung bus I2C nhưng có địa chỉ riêng; quạt dùng GPIO. Firmware lập lịch lấy mẫu hai giây và xử lý lệnh, web, LCD trong cùng vòng lặp. LCD hiển thị trực tiếp từ node, không cần máy tính để xem số đo.

## 03 — Local Gateway Dashboard | 1:15–2:05 | Bùi Quốc Thái

Thao tác: PC/hardware → bật → ACK/quạt/LCD → tắt → xác nhận.

> Đây là dashboard nhóm xây dựng trên máy tính gateway. Nguồn dữ liệu đang là hardware, tức là từ DHT20 thật. Các mẫu có boot ID và sequence để phân biệt phiên khởi động và loại bản tin trùng. Gateway kiểm tra dữ liệu, phân tích và lưu SQLite trước khi chuyển lên cloud.
>
> Em bật quạt từ dashboard. Sau khi node trả ACK đúng lệnh, gateway ghi applied; quạt quay và LCD chuyển sang Fan ON. Em tắt lại, quạt dừng và LCD về OFF. Việc đã gửi yêu cầu chưa được coi là thành công: hệ thống cần ACK từ node, đồng thời nhóm quan sát quạt thực tế.

## 04 — On-device Web Server | 2:05–2:55 | Bùi Quốc Thái

Thao tác: điện thoại ở AP SmartRoom-Node, hiện `192.168.4.1`, bật/tắt và quay mạch.

> Ngoài web trên PC, YoloUNO còn tự phục vụ một web server. Điện thoại này kết nối access point SmartRoom-Node và mở địa chỉ 192.168.4.1. Đây là trang trên board, khác với dashboard máy tính vừa trình bày.
>
> Trang hiển thị dữ liệu DHT20 và trạng thái đầu ra. Em gửi yêu cầu bật, rồi tắt quạt tại đây. Để thống nhất ID lệnh và ACK với lệnh cloud, yêu cầu điều khiển từ web board được chuyển USB qua PC gateway rồi trở lại node. Vì vậy đường điều khiển này cần PC gateway đang chạy; dữ liệu hiển thị trên board vẫn được lấy trực tiếp từ cảm biến.

## 05 — CoreIOT and Two-way Synchronization | 2:55–4:10 | Nguyễn Vinh Anh Quân

Thao tác: gateway/child → Latest telemetry → dashboard → bật ở cloud, tắt ở PC; hình mạch cùng lượt.

> Tiếp theo là phần CoreIOT. Trên tài khoản có smartroom-pc-gateway đại diện cho gateway và room-node-01 là thiết bị con. Gateway máy tính dùng Gateway API để đăng ký child, gửi telemetry theo tên child và nhận RPC gửi về thiết bị này.
>
> Trong Latest telemetry, chúng ta thấy nhiệt độ, độ ẩm, fan và kết quả AI đang cập nhật, với nguồn hardware. Dashboard cloud gồm biểu đồ, công tắc quạt, trạng thái AI và bảng alarm; các widget được phát triển dựa trên template ThingsBoard, có ghi nguồn trong repository.
>
> Em bật quạt trên CoreIOT. Lệnh setFan đi qua gateway về YoloUNO; sau ACK, quạt quay, LCD và dashboard PC đổi theo. Bây giờ em tắt từ dashboard PC, quạt dừng và công tắc CoreIOT cập nhật về OFF. Hai lượt thao tác này thể hiện chiều cloud xuống thiết bị và chiều local cập nhật lên cloud.

## 06 — Gateway AI | 4:10–5:10 | Nguyễn Vinh Anh Quân

Thao tác: chỉ thẻ AI live rồi biểu đồ đánh giá; chọn câu đúng với score đang thấy.

> AI của nhóm dùng Isolation Forest, được nạp và chạy trên CPU của PC gateway. Đầu vào là nhiệt độ và độ ẩm; đầu ra gồm anomaly score, cờ bất thường và thời gian suy luận. Các kết quả cũng được gửi lên CoreIOT. AI Availability cho biết model đã nạp, không phải độ chính xác của model.

Nếu score không âm:

> Với mẫu hiện tại, score không âm nên model hiển thị NORMAL.

Nếu score âm:

> Với mẫu hiện tại, score âm nên model đánh dấu ANOMALY, dù có thể chưa vượt ngưỡng nhiệt độ cố định.

Đọc tiếp:

> Score không phải xác suất. Model hiện được huấn luyện và đánh giá bằng dữ liệu sinh, còn đầu vào đang demo là cảm biến thật. Trên tập sinh độc lập 1.200 mẫu, accuracy AI là 98,58%, còn luật ngưỡng là 99,67%; nhóm không khẳng định AI tốt hơn trên bộ này. Thời gian hiển thị là suy luận trên PC, không phải độ trễ cảm biến đến cloud. Phiên bản này cảnh báo bằng AI, chưa tự bật quạt theo AI.

## 07 — RuleChain, Alarms and Notifications | 5:10–6:40 | Nguyễn Vinh Anh Quân

Thao tác: chain → thay đổi môi trường thật → alarm mới → notification → phục hồi. Quay riêng đoạn chờ nếu cần.

> Root Rule Chain lọc riêng telemetry của room-node-01 để gọi chain SmartRoom alarms. Chain lưu timeseries rồi xét điều kiện nhiệt độ từ 32 độ C, độ ẩm từ 80 phần trăm hoặc cờ anomaly bằng true. Khi đạt điều kiện, nó tạo alarm SmartRoom Environment mức Major.
>
> Ở lượt này, nhóm thay đổi môi trường quanh cảm biến thật và theo dõi số đo nhận được.

Khi nhiệt độ thật đã đạt 32°C:

> Nhiệt độ hiển thị đã đạt ngưỡng 32 độ C. Alarm mới xuất hiện với originator room-node-01. Đây là thông báo New alarm thực nhận trên tài khoản, ngoài bản ghi trong bảng alarm.

Nếu mới chỉ AI=true, chưa vượt ngưỡng nhiệt độ:

> Lượt này alarm được kích hoạt bởi cờ AI bất thường, chưa phải bằng chứng nhiệt độ vượt 32 độ C. Nhóm cần quay thêm lượt vượt ngưỡng để minh chứng riêng tình huống đó.

Khi phục hồi thật:

> Để clear, hệ thống yêu cầu nhiệt độ không quá 30 độ C, độ ẩm không quá 75 phần trăm và không còn anomaly. Vùng chênh giữa ngưỡng tạo và ngưỡng clear giúp tránh cảnh báo bật tắt liên tục. Khi cả ba điều kiện vừa đạt, alarm tự chuyển Cleared như trên màn hình; nhóm không clear thủ công.

Nếu chưa phục hồi:

> Hiện chưa đủ cả ba điều kiện phục hồi nên alarm còn được giữ. Nhóm chỉ ghi nhận Cleared sau khi các điều kiện thực sự đạt.

Chọn một nhánh đúng thực tế. Nếu cắt đoạn chờ, chèn chú thích; không gọi đó là số đo thời gian đáp ứng.

## 08 — Event Journal and CSV | 6:40–7:20 | Nguyễn Vinh Anh Quân

Thao tác: sự kiện mới trong journal → xuất/mở CSV → refresh.

> Dashboard riêng của nhóm còn phát hiện chuyển trạng thái và ghi nhật ký bền trong SQLite. Đây là các sự kiện vừa phát sinh khi cảnh báo được tạo và phục hồi; mỗi hàng có thiết bị, thời gian và nội dung. Các lệnh điều khiển cũng có sự kiện pending, applied hoặc failed.
>
> Em xuất CSV và mở file để đối chiếu các bản ghi. Khi tải lại dashboard, lịch sử vẫn còn. Phần này phục vụ truy vết sự kiện, không chỉ hiển thị biểu đồ hoặc giá trị tức thời.

Nếu chưa có sự kiện phục hồi trong lượt quay, bỏ cụm “và phục hồi”; đọc đúng tên sự kiện đang có.

## 09 — Gateway Recovery | 7:20–8:35 | Bùi Quốc Thái

Thao tác: Fan OFF → dừng recorder → Ctrl+C gateway → quan sát → restart, nhập token ngoài hình → kiểm tra lệnh/lịch sử.

> Nhóm thử tình huống dừng rồi chạy lại ứng dụng gateway. Đây là thử phục hồi ứng dụng, không phải ngắt Internet hay mất điện.
>
> Khi gateway dừng, dashboard PC báo không kết nối và không cho tiếp tục điều khiển. Board vẫn lấy mẫu và hiển thị trên LCD. Nếu yêu cầu cloud không có ACK thì không được ghi nhận là lệnh thành công.
>
> Em chạy lại gateway bằng chế độ hardware. Phần nhập thông tin xác thực được thực hiện ngoài đoạn quay. Nhóm giữ nguyên SQLite để bảo toàn lịch sử và ID lệnh, vì node cũng nhớ ID trong NVS.

Sau khi quan sát kết nối và lệnh mới thành công:

> Sau kết nối lại, số đo mới tiếp tục cập nhật. Lượt bật tắt vừa thử đã có ACK và phản ứng trên quạt, LCD. Nhật ký trước đó vẫn được giữ. Kết quả cho thấy hệ thống khôi phục đồng bộ trong lượt thử; nhóm chưa dùng nó để khẳng định độ ổn định dài hạn hoặc thời gian phục hồi trung bình.

Nếu chọn thử ngắt Internet **thay** restart, thay lời cả cảnh bằng:

> Ở lượt này, em ngắt Internet của PC trong khi giữ gateway và USB chạy. DHT20, LCD và dashboard local vẫn cập nhật; số bản tin outbox tăng vì chưa gửi được lên cloud. Sau nối Internet lại, gateway đăng ký lại child và phát các bản tin đang chờ. Chúng ta quan sát outbox giảm và telemetry cloud cập nhật trở lại. Đây là kết quả của lượt ngắt mạng đang quay, không phải số đo độ tin cậy dài hạn.

Chỉ đọc nhánh ngắt Internet nếu đã quay đúng thao tác và quan sát các kết quả đó; không dùng nó cho clip dừng ứng dụng.

## 10 — Source Code, Report and Contribution | 8:35–9:15 | Bùi Quốc Thái

Thao tác: README/code → test/hardware evidence → nguồn template → báo cáo/phân công/khai báo AI.

> Mã nguồn và hướng dẫn cài đặt được lưu trên GitHub. Firmware xử lý cảm biến, LCD, quạt, web và USB; gateway xử lý lưu trữ, AI và CoreIOT. Thư mục evidence lưu kết quả test cùng log chạy mạch thật.
>
> Hai thành viên chia công việc 50/50: em phụ trách chính firmware, web board và tích hợp phần cứng; Quân phụ trách gateway, AI và CoreIOT. Cả hai cùng kiểm thử và viết báo cáo, còn em tổng hợp và commit GitHub. Nhóm có kế thừa thư viện, template và dùng AI hỗ trợ lập trình, soạn báo cáo; phạm vi được khai báo, các thành viên chịu trách nhiệm đọc hiểu và kiểm chứng.

## 11 — Conclusion | 9:15–9:40 | Nguyễn Vinh Anh Quân

Thao tác: toàn cảnh hệ thống hoặc tổng hợp các phần vừa demo.

> Qua các lượt demo, nhóm đã trình bày thu thập dữ liệu thật, hiển thị và điều khiển, phân tích AI trên gateway, đồng bộ CoreIOT và ghi nhận sự kiện. Những phần chưa đủ minh chứng được giữ rõ trong tự đánh giá. Hướng tiếp theo là thu dữ liệu phòng thật để đánh giá AI và kiểm thử vận hành dài hạn. Nhóm chúng em xin cảm ơn thầy.

## Sau khi dựng

Thay mốc dự kiến bằng timestamp thực. Đối chiếu lời và clip, nhất là hardware/simulation, alarm do ngưỡng hay AI, notification thực nhận và loại thử phục hồi. Không đọc “đã trình bày” một tính năng khi cảnh đó chưa quay thành công. Thêm link video vào báo cáo trước nộp.
