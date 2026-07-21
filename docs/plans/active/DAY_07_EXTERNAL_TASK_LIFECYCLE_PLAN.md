# Day 07 — External Task Lifecycle

## 1. Mục tiêu trong ngày

Hiểu và thực hành đầy đủ vòng đời của một Camunda 7 External Task trước khi viết worker tự động ở Day 08.

Sau Day 07, bạn cần giải thích và tự kiểm chứng được:

- Vì sao External Task phù hợp với service viết bằng Python.
- `topic`, `workerId`, `lockDuration`, `retries` và `retryTimeout` có vai trò gì.
- Worker lấy việc bằng `fetchAndLock`, rồi báo `complete` hoặc `failure` như thế nào.
- Vì sao một task có `retries = 0` tạo incident và cách phục hồi an toàn.
- Tại sao worker phải được thiết kế idempotent khi lock hết hạn hoặc request được gửi lại.

**Thời lượng dự kiến:** 6 giờ 20 phút.

## 2. Phạm vi và quy tắc

- Chỉ dùng Camunda 7 REST API và Camunda Modeler.
- Day 07 gọi API thủ công để nhìn rõ protocol; chưa viết Python worker.
- Không thêm package hoặc Java/Node.js vào repository Academy.
- Simulation Mode của website Academy vẫn là mặc định; Camunda Run chỉ là môi trường lab riêng.
- Không dùng dữ liệu CCCD thật. Dữ liệu mẫu chỉ là chuỗi giả lập.

## 3. Sản phẩm cần tạo

```text
camunda/day-07/
├── document-processing-external-task.bpmn
├── README.md
└── proof/
    ├── 01-modeler-two-topics.png
    ├── 02-fetch-and-lock.png
    ├── 03-completed-instance.png
    ├── 04-failure-retries.png
    └── 05-incident-recovered.png

docs/reports/
└── day-07-report.md
```

`proof/` chỉ chứa ảnh bằng chứng cần thiết. Không lưu response chứa credential hoặc dữ liệu cá nhân.

## 4. Quy trình BPMN thực hành

Tạo process có:

```text
Start
  → External Task: Validate document
  → XOR: Valid?
      ├─ No  → User Task: Request corrected document → End rejected
      └─ Yes → External Task: Process document → End completed
```

### Định danh bắt buộc

| Thành phần | Giá trị |
|---|---|
| Process ID/key | `day-07-document-processing` |
| Validate task ID | `validate_document_task` |
| Validate topic | `validate-document` |
| Process task ID | `process_document_task` |
| Process topic | `process-document` |
| Gateway ID | `document_valid_gateway` |
| User Task ID | `request_corrected_document_task` |

Biến tối thiểu:

| Biến | Kiểu | Ví dụ | Nơi tạo |
|---|---|---|---|
| `documentId` | String | `DOC-D07-001` | Khi start process |
| `documentType` | String | `TEST_ID` | Khi start process |
| `isValid` | Boolean | `true` | Khi complete topic `validate-document` |
| `processingStatus` | String | `PROCESSED` | Khi complete topic `process-document` |

Điều kiện gateway:

- Nhánh hợp lệ: `${isValid == true}`.
- Nhánh còn lại đặt làm default flow để tránh process bị kẹt khi dữ liệu không hợp lệ.

## 5. Lịch thực hành chi tiết

### Chặng 1 — Học mô hình External Task (45 phút)

Đọc tài liệu chính thức về [External Tasks](https://docs.camunda.org/manual/7.13/user-guide/process-engine/external-tasks/), sau đó tự ghi lại sơ đồ sau bằng lời của bạn:

```text
Camunda tạo External Task
  → worker fetchAndLock theo topic
  → worker xử lý ngoài engine
  → complete / failure / BPMN error
  → engine tiếp tục hoặc tạo retry/incident
```

Trả lời ngắn trong `README.md`:

1. External Task khác Java Delegate ở chỗ nào?
2. Tại sao phải có `workerId`?
3. Điều gì xảy ra nếu worker xử lý lâu hơn `lockDuration`?
4. Vì sao side effect như gửi email hoặc ghi giao dịch phải idempotent?

### Chặng 2 — Vẽ và kiểm tra BPMN (70 phút)

1. Tạo `document-processing-external-task.bpmn`.
2. Chọn implementation `External` cho hai Service Task.
3. Gán đúng topic theo bảng định danh.
4. Thêm gateway, hai End Event và User Task.
5. Validate diagram trong Modeler.
6. Deploy lên Camunda Run và chụp ảnh Modeler thể hiện rõ hai topic.

Checkpoint:

- Deployment thành công, không có duplicate process ID ngoài ý muốn.
- Start instance với `documentId` duy nhất.
- Instance dừng ở `validate-document` trong Cockpit.

### Chặng 3 — `fetchAndLock` và `complete` thủ công (90 phút)

Tạo instance bằng REST hoặc Tasklist. Dùng PowerShell gọi:

```powershell
$baseUrl = "http://localhost:8080/engine-rest"
$workerId = "day-07-manual-worker"

$fetchBody = @{
  workerId = $workerId
  maxTasks = 1
  usePriority = $true
  topics = @(
    @{
      topicName = "validate-document"
      lockDuration = 60000
      variables = @("documentId", "documentType")
    }
  )
} | ConvertTo-Json -Depth 6

$tasks = Invoke-RestMethod `
  -Method Post `
  -Uri "$baseUrl/external-task/fetchAndLock" `
  -ContentType "application/json" `
  -Body $fetchBody
```

Kiểm tra response có `id`, `topicName`, `workerId`, `lockExpirationTime` và variables. Không đưa ID cố định vào tài liệu; luôn lấy `id` từ response hiện tại.

Complete task validate:

```powershell
$externalTaskId = $tasks[0].id
$completeBody = @{
  workerId = $workerId
  variables = @{
    isValid = @{ value = $true; type = "Boolean" }
  }
} | ConvertTo-Json -Depth 5

Invoke-RestMethod `
  -Method Post `
  -Uri "$baseUrl/external-task/$externalTaskId/complete" `
  -ContentType "application/json" `
  -Body $completeBody
```

Lặp lại cho topic `process-document`, trả về:

```json
{
  "processingStatus": {
    "value": "PROCESSED",
    "type": "String"
  }
}
```

Xác nhận instance đã tới End Event và history có đủ biến.

### Chặng 4 — Failure, retry và incident (90 phút)

Start instance mới với business data khác. Fetch topic `validate-document`, sau đó báo failure:

```powershell
$failureBody = @{
  workerId = $workerId
  errorMessage = "Simulated document validation failure"
  errorDetails = "Day 07 controlled failure; no personal data"
  retries = 2
  retryTimeout = 15000
} | ConvertTo-Json

Invoke-RestMethod `
  -Method Post `
  -Uri "$baseUrl/external-task/$externalTaskId/failure" `
  -ContentType "application/json" `
  -Body $failureBody
```

Thực hiện tuần tự:

1. Quan sát task bị hoãn tới hết `retryTimeout`.
2. Fetch lại, báo failure với `retries = 1`.
3. Fetch lại, báo failure với `retries = 0`.
4. Xác nhận Cockpit hiển thị incident.
5. Ghi lại nguyên nhân và task ID thử nghiệm.
6. Đặt lại retries thành `1` bằng Cockpit hoặc REST.
7. Fetch task, complete thành công và xác nhận incident được giải quyết.

Không xóa toàn bộ process instances. Nếu cần dọn dữ liệu, chỉ xóa instance có `documentId` do chính Day 07 tạo.

### Chặng 5 — Tổng kết và report (65 phút)

Hoàn thiện `README.md`:

- Cách deploy và start process.
- Ba request chính: fetch, complete, failure.
- Kết luận về lock, retries, incident.
- Một đoạn ngắn về idempotency: cùng một `documentId` không được tạo side effect hai lần.

Viết `docs/reports/day-07-report.md` theo cấu trúc:

```markdown
# Day 07 Report — External Task Lifecycle

## Tôi đã nghiên cứu
- ...

## Tôi đã thực hành
- ...

## Bằng chứng
![...](../../camunda/day-07/proof/...)

## Kết quả và vấn đề còn lại
- ...
```

## 6. Ma trận kiểm thử

| Case | Input/thao tác | Kết quả mong đợi |
|---|---|---|
| D07-01 | `isValid = true` | Đi qua cả hai External Task và hoàn tất |
| D07-02 | `isValid = false` | Tới User Task yêu cầu sửa tài liệu |
| D07-03 | Fetch cùng task bằng worker khác khi lock còn hạn | Worker thứ hai không lấy được task |
| D07-04 | Failure với retries còn lớn hơn 0 | Task chờ retry, chưa có incident |
| D07-05 | Failure với `retries = 0` | Incident xuất hiện |
| D07-06 | Reset retries rồi complete | Incident được giải quyết, process tiếp tục |

## 7. Những lỗi thường gặp

- `fetchAndLock` trả mảng rỗng: sai topic, task đang bị lock, chưa hết retry timeout hoặc process chưa tới Service Task.
- Complete trả `404`: task ID đã cũ, task đã complete hoặc lock đã hết.
- Complete trả conflict/authorization: `workerId` không khớp worker đang giữ lock.
- Gateway báo không có sequence flow phù hợp: thiếu `isValid`, sai kiểu Boolean hoặc chưa đặt default flow.
- Không có incident: retries chưa về `0`.

## 8. Definition of Done

- [ ] BPMN validate thành công và có đúng hai External Task topic.
- [ ] Thực hiện được `fetchAndLock` và `complete` thủ công.
- [ ] Kiểm chứng được lock ngăn worker khác lấy cùng task.
- [ ] Tạo được controlled failure, retry và incident.
- [ ] Khôi phục incident và hoàn thành process.
- [ ] Có đủ năm ảnh proof, không chứa dữ liệu nhạy cảm.
- [ ] Viết report ngắn nêu rõ kiến thức, thực hành và bằng chứng.

## 9. Cầu nối sang Day 08

Giữ nguyên BPMN và topics. Day 08 sẽ thay các lệnh REST thủ công bằng một Python worker nhỏ, có logging, timeout, error handling và test; chưa tích hợp OCR.
