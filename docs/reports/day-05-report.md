# Day 05 Report — Message, Signal và Subprocess

## 1. Trạng thái

- **Ngày học:** Day 05
- **Trạng thái:** `DONE`
- **Môi trường:** Camunda Run 7.13, Camunda Modeler 5.49, JDK 11, Windows PowerShell
- **Process chính:** `day-05-message-subprocess`
- **Called process:** `day-05-archive-request`
- **Signal process:** `day-05-signal-listener`
- **Thời gian thực tế:** Chưa ghi nhận

> **Review ngày 21/07/2026:** Proof `03` và `04` có cùng nội dung ảnh trong
> package nguồn. Một capture này đồng thời chứng minh correlation chỉ làm
> instance 001 đi tới Call Activity, instance 002 vẫn chờ, và called process
> `day-05-archive-request` được tạo.

## 2. Mục tiêu đã hoàn thành

Trong Day 05, tôi đã thực hành hai nhóm bài:

1. **Message correlation theo business key**, kết hợp Embedded Subprocess và Call Activity.
2. **Signal broadcast** tới nhiều process instance đang chờ cùng một signal.

Các luồng đã triển khai:

```text
Lab A
Start
→ Embedded Subprocess: Chuẩn bị yêu cầu
→ Intermediate Message Catch Event: Chờ xác nhận
→ Call Activity: Lưu hồ sơ
→ End
```

```text
Lab B
Start
→ Intermediate Signal Catch Event: Chờ thông báo chung
→ End
```

## 3. Sản phẩm đã tạo

```text
camunda/day-05/
├── message-subprocess.bpmn
├── archive-request.bpmn
└── signal-listener.bpmn

docs/day-05/
└── correlation-test-cases.md

docs/reports/
├── day-05-report.md
└── proofs/day-05/
    ├── 01-message-subprocess-model.png
    ├── 02-two-message-waiting-instances.png
    ├── 03-message-correlation-one-instance.png
    ├── 04-call-activity-called-process.png
    └── 05-signal-broadcast-result.png
```

## 4. Những việc đã thực hiện

### 4.1. Tạo called process lưu hồ sơ

Tôi tạo process độc lập:

```text
Process key: day-05-archive-request
Start → User Task: Lưu hồ sơ → End
```

Cấu hình chính:

- User Task ID: `archive_request_task`
- Candidate User: `demo`
- Generated Form field:
  - `archiveNote`: String
- Process đã deploy thành công và xuất hiện dưới version `1`.

### 4.2. Tạo main process có Embedded Subprocess

Tôi tạo process:

```text
Process key: day-05-message-subprocess
```

Bên trong Embedded Subprocess `prepare_request_subprocess` có:

```text
Start
→ User Task: Chuẩn bị yêu cầu
→ End
```

User Task `prepare_request_task` có:

- Candidate User: `demo`
- `requestCode`: String
- `requestNote`: String

Embedded Subprocess nằm trong cùng BPMN và cùng process instance với main process.

### 4.3. Cấu hình Message Catch Event

Tôi tạo Intermediate Message Catch Event:

- Event ID: `wait_for_confirmation_event`
- Message Name: `leave-confirmed-message`

Hai main instance được start:

```text
D5-MSG-001
D5-MSG-002
```

Sau khi hoàn thành task `prepare_request_task`, cả hai instance cùng dừng tại:

```text
wait_for_confirmation_event
```

### 4.4. Correlate message theo business key

Tôi gửi message:

```text
Message Name: leave-confirmed-message
Business Key: D5-MSG-001
```

Kết quả:

- Chỉ `D5-MSG-001` tiếp tục tới `archive_request_call`.
- `D5-MSG-002` vẫn đứng tại `wait_for_confirmation_event`.
- REST API trả về kết quả correlation kiểu `Execution`.

Điều này chứng minh business key có thể dùng để chọn đúng process instance đang chờ message.

### 4.5. Kiểm tra Call Activity

Call Activity được cấu hình:

```text
Activity ID: archive_request_call
Called Element: day-05-archive-request
```

Sau khi `D5-MSG-001` nhận message:

- Main instance đứng tại `archive_request_call`.
- Camunda tạo một called process instance riêng.
- Called instance dùng definition:
  `day-05-archive-request:1:...`
- Called instance có task `archive_request_task`.
- Sau khi task lưu hồ sơ được complete, called instance kết thúc và main instance tiếp tục tới End.

Sau đó tôi thực hiện tương tự cho `D5-MSG-002`.

### 4.6. Tạo Signal Listener

Tôi tạo process:

```text
Process key: day-05-signal-listener
```

Cấu hình:

- Catch Event ID: `wait_for_broadcast_event`
- Signal Name: `leave-broadcast-signal`

Hai instance được start:

```text
D5-SIGNAL-001
D5-SIGNAL-002
```

Cả hai cùng đứng tại Signal Catch Event.

### 4.7. Gửi một signal broadcast

Tôi gửi duy nhất một signal:

```text
leave-broadcast-signal
```

Kết quả REST history:

```text
D5-SIGNAL-001 → Finished = 1
D5-SIGNAL-002 → Finished = 1
```

Một signal đã kích hoạt đồng thời cả hai listener đang chờ.

## 5. Kiến thức đã học

### Message Event

- Message có **tên xác định**.
- Message correlation tìm execution/process instance phù hợp đang chờ đúng Message Name.
- Có thể kết hợp `businessKey` để chọn đúng một instance.
- Message phù hợp với giao tiếp có địa chỉ hoặc đối tượng nhận cụ thể.
- Nếu instance chưa tới Message Catch Event thì correlation có thể không tìm thấy listener.

### Signal Event

- Signal là cơ chế **broadcast**.
- Một signal có thể kích hoạt tất cả listener đang chờ cùng Signal Name.
- Signal không dùng business key để chọn riêng một instance.
- Signal không được lưu để gửi lại cho listener xuất hiện sau thời điểm broadcast.

### Message và Signal

| Tiêu chí | Message | Signal |
|---|---|---|
| Cách nhận | Correlation tới listener phù hợp | Broadcast tới mọi listener phù hợp |
| Chọn instance cụ thể | Có, dùng business key/correlation keys | Không |
| Mục đích | Gửi sự kiện tới đối tượng xác định | Thông báo chung |
| REST endpoint đã dùng | `POST /engine-rest/message` | `POST /engine-rest/signal` |

### Embedded Subprocess

- Nằm bên trong cùng file BPMN và cùng process definition.
- Không tạo process instance độc lập.
- Dùng chung phạm vi process variables với main process, trừ khi tạo local scope cụ thể.
- Giúp nhóm các activity có cùng mục đích nghiệp vụ.

### Call Activity

- Gọi một process definition riêng bằng `calledElement`.
- Process được gọi phải được deploy và có process key chính xác.
- Tạo called process instance riêng.
- Main process chờ called process hoàn thành rồi mới tiếp tục.
- Có thể truy vấn quan hệ cha–con bằng `superProcessInstance`.

### Business key và process instance ID

- Business key là khóa nghiệp vụ do người thiết kế đặt, ví dụ `D5-MSG-001`.
- Process instance ID là định danh kỹ thuật do Camunda tạo.
- Business key giúp tìm và correlate instance theo ngữ cảnh nghiệp vụ dễ hơn.

### Runtime và History

- Runtime API chỉ hiển thị instance/activity đang hoạt động.
- Khi process kết thúc, dữ liệu runtime không còn.
- History API được dùng để chứng minh instance đã hoàn tất.

## 6. Test cases và kết quả

| ID | Kịch bản | Kết quả thực tế | Trạng thái |
|---|---|---|---|
| TC-D5-01 | Correlate message với `D5-MSG-001` | Chỉ instance 001 đi tới Call Activity | PASS |
| TC-D5-02 | Correlate message với `D5-MSG-002` | Instance 002 tiếp tục sau lần correlation riêng | PASS |
| TC-D5-03 | Gửi một signal cho hai listener | Cả hai signal instance kết thúc | PASS |
| TC-D5-04 | Call Activity gọi process lưu hồ sơ | Called process được tạo và hoàn thành | PASS |

Chi tiết test case nằm tại:

```text
docs/day-05/correlation-test-cases.md
```

## 7. Lỗi đã gặp và cách xử lý

### Lỗi complete User Task qua PowerShell

Camunda trả về:

```text
InvalidRequestException
```

Task ID vẫn tồn tại và task đã được claim bởi `demo`, nên lỗi không nằm ở task lifecycle.

Nguyên nhân thực tế liên quan đến cách Windows PowerShell 5.1 gửi JSON có nội dung tiếng Việt/encoding.

Cách xử lý:

- Dùng chuỗi ASCII khi test REST.
- Chuyển JSON thành UTF-8 bytes.
- Gửi header:

```text
Content-Type: application/json; charset=utf-8
```

Có thể dùng `curl.exe --data-binary` làm phương án dự phòng.

### Chữ tiếng Việt hiển thị lỗi trong PowerShell

Tên activity tiếng Việt hiển thị sai dấu, nhưng các trường kỹ thuật vẫn đúng:

- `activityId`
- `activityType`
- business key
- finished count

Đây là lỗi hiển thị console, không làm thay đổi trạng thái workflow.

## 8. Bằng chứng

### Main process và trạng thái hoàn tất

![Message subprocess model](proofs/day-05/01-message-subprocess-model.png)

### Hai instance cùng chờ message

![Two waiting message instances](proofs/day-05/02-two-message-waiting-instances.png)

### Correlation chỉ làm instance 001 tiếp tục

![Message correlation one instance](proofs/day-05/03-message-correlation-one-instance.png)

### Call Activity tạo called process riêng

![Called process instance](proofs/day-05/04-call-activity-called-process.png)

### Một signal làm hai instance cùng kết thúc

![Signal broadcast result](proofs/day-05/05-signal-broadcast-result.png)

## 9. Đánh giá hoàn thành

| Hạng mục | Trạng thái |
|---|---|
| Message correlate đúng theo business key | DONE |
| Embedded Subprocess chạy trong main process | DONE |
| Call Activity tạo called process | DONE |
| Signal broadcast tới hai listener | DONE |
| Giải thích Message và Signal | DONE |
| Ba BPMN đã tạo | DONE |
| Test cases | DONE |
| Proof runtime | DONE |
| Báo cáo Day 05 | DONE |

**Mức hoàn thành:** 100%

## 10. Kết luận

Day 05 giúp tôi hiểu cách một workflow Camunda chờ và nhận sự kiện từ bên ngoài.

Điểm quan trọng nhất:

```text
Message = gửi đúng đối tượng thông qua correlation
Signal  = broadcast tới tất cả listener đang chờ
Embedded Subprocess = nhóm activity trong cùng process
Call Activity = gọi một process độc lập
```

Các kiến thức này là nền tảng để tích hợp Camunda với backend, webhook, hệ thống thông báo và các worker AI/RAG ở những ngày tiếp theo.

## 11. Bước tiếp theo

Chuyển sang Day 06 để điều khiển workflow hoàn toàn bằng Camunda REST API:

- deploy BPMN;
- start process;
- query, claim và complete task;
- đọc variables và history;
- xóa an toàn một test instance.
