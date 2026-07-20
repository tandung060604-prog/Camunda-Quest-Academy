# Báo cáo Day 1 — Khởi động Camunda 7 và process đầu tiên

## Trạng thái xác minh

`IN PROGRESS` — đã xác minh BPMN và kết quả runtime cuối bằng REST; đang chờ
thêm ảnh thao tác để chốt `DONE — 16/16`.

## Kết quả thực hành

- Môi trường được báo cáo: JDK Temurin 11.0.31, Camunda Run 7.13.0 và Camunda
  Modeler 5.49.0.
- File [`first-process.bpmn`](../../camunda/day-01/first-process.bpmn) đã được
  kiểm tra, có Process ID `day-01-first-process`, `isExecutable=true`, Candidate
  User `demo` và đúng luồng:

  ```text
  Start Event → User Task: Review request → End Event
  ```

- Process được deploy qua `http://localhost:8080/engine-rest`.
- Kết quả REST đã nhìn thấy trong proof:
  - `ActiveInstances = 0`;
  - `RuntimeTasks = 0`;
  - `FinishedInstances = 2`.

## Kiến thức đã nghiên cứu

- Modeler tạo BPMN; Process Engine deploy và thực thi BPMN.
- Deployment tạo Process Definition; mỗi lần start tạo một Process Instance.
- User Task là wait state để con người Claim và Complete công việc.
- Cockpit theo dõi runtime; Tasklist xử lý User Task; Admin quản lý user và quyền.
- `engine-rest` hỗ trợ deployment và truy vấn trạng thái runtime/history.

## Bằng chứng đã xác minh

- BPMN Platform 7: [`camunda/day-01/first-process.bpmn`](../../camunda/day-01/first-process.bpmn).

![REST xác nhận trạng thái cuối Day 1](proofs/day-01/11-rest-final-state.png)

Ảnh cho thấy REST API trả về không còn active instance hoặc runtime task và có
hai finished process instance. Tên ảnh nguồn trong gói Downloads có chữ
`cockpit`, nhưng nội dung thực tế là PowerShell REST nên đã được đổi tên khi
đưa vào repository.

## Vấn đề và bài học

- Modeler 5.49 không cung cấp target đúng 7.13; người học đã chọn Camunda
  Platform 7.15, chỉ dùng BPMN cơ bản và kiểm chứng khả năng chạy trực tiếp trên
  engine 7.13.
- Các element ID ngẫu nhiên do Modeler sinh đã được chuẩn hóa sang `snake_case`
  theo quy ước repository. File chuẩn hóa cần được mở lại và deploy thêm một lần
  để proof deployment khớp chính xác với phiên bản sẽ lưu trong Git.
- Tasklist cần filter phù hợp và Candidate User `demo` để task xuất hiện.
- Hai instance được start ngoài dự kiến; cả hai cần được xử lý trước khi kết quả
  runtime trở về 0.

## Proof còn thiếu để chốt DONE

- Ảnh log khởi động Camunda Run bằng `start.bat`.
- Ảnh Cockpit có Process Definition hoặc finished instance.
- Ảnh Tasklist trước Claim và sau Claim/Complete.
- Ảnh Admin xác nhận truy cập được bằng user `demo`.
- Ảnh Modeler thể hiện diagram, Process ID và Executable.
- Ảnh hoặc response deploy thành công sau khi deploy lại file đã chuẩn hóa ID.

## Kết luận tạm thời

BPMN và proof REST hiện có chứng minh cấu trúc process cùng trạng thái runtime
cuối của bài Day 1, nhưng chưa đủ để kiểm chứng độc lập toàn bộ 16 TODO. Sau khi
nhận các proof còn thiếu, Codex sẽ đối chiếu tracker, cập nhật tiến độ và đổi
báo cáo sang `DONE` nếu đạt.

## Bước tiếp theo

Hoàn thiện proof Day 1 trước khi chuyển sang Day 2 — Variables, User Task và
Forms theo tracker 14 ngày.
