# Day 08 — Python External Task Worker

## 1. Mục tiêu trong ngày

Tự viết một Python worker tối giản để tự động xử lý hai External Task của Day 07 qua Camunda 7 REST API.

Sau Day 08, bạn cần:

- Biết cấu trúc một long-polling worker: fetch, xử lý, complete hoặc failure.
- Phân tách code gọi REST khỏi business logic.
- Cấu hình URL và worker ID bằng environment variables.
- Có timeout, log, graceful shutdown và retry có kiểm soát.
- Test được business logic mà không cần Camunda chạy.

**Thời lượng dự kiến:** 6 giờ 40 phút.

## 2. Ràng buộc kỹ thuật

- Dùng `.venv\Scripts\python.exe` của repository.
- Chỉ dùng Python standard library, ưu tiên `urllib.request`, `json`, `logging`, `os`, `time` và `unittest`.
- Không cài `requests`, SDK Camunda hoặc dependency mới: nhu cầu HTTP/JSON của lab đủ nhỏ để standard library xử lý.
- Không thêm OCR ở Day 08. Worker chỉ mô phỏng validate/process tài liệu.
- Không ghi URL, credential hoặc secret vào source code.
- Camunda Run là dịch vụ lab tùy chọn bên ngoài; application Academy không được tự khởi động engine.

## 3. Đầu vào từ Day 07

- BPMN: `camunda/day-07/document-processing-external-task.bpmn`.
- Topics: `validate-document`, `process-document`.
- Variables: `documentId`, `documentType`, `isValid`, `processingStatus`.

Nếu Day 07 chưa đạt Definition of Done, hoàn thành ít nhất test D07-01 trước khi viết worker.

## 4. Sản phẩm cần tạo

```text
camunda/day-08/
├── python-worker/
│   ├── README.md
│   ├── worker.py
│   └── test_worker.py
└── proof/
    ├── 01-worker-started.png
    ├── 02-task-fetched.png
    ├── 03-happy-path-completed.png
    ├── 04-controlled-failure.png
    └── 05-unit-tests-passed.png

docs/reports/
└── day-08-report.md
```

Không tạo `.env` để commit. Nếu cần cấu hình local, đặt biến trong terminal hiện tại.

## 5. Thiết kế worker trước khi code

Giữ business logic độc lập với HTTP bằng các hàm nhỏ:

```text
main / run_loop
  ├── fetch_and_lock(topics)
  ├── dispatch_task(task)
  │   ├── handle_validate(task.variables)
  │   └── handle_process(task.variables)
  ├── complete_task(task_id, variables)
  └── fail_task(task_id, exception, retries)
```

Hợp đồng đề xuất:

| Hàm | Input | Output/trách nhiệm |
|---|---|---|
| `request_json` | method, URL, payload | Gửi HTTP JSON với timeout và parse response |
| `fetch_and_lock` | danh sách topics | Trả tối đa một số task có giới hạn |
| `handle_validate` | variables | Trả `isValid` Boolean |
| `handle_process` | variables | Trả `processingStatus` String |
| `complete_task` | task ID, output vars | Gọi endpoint complete |
| `fail_task` | task ID, lỗi, retries | Gọi endpoint failure |
| `run_once` | không | Một vòng fetch/dispatch/report |
| `run_loop` | không | Lặp có delay và dừng bằng `Ctrl+C` |

Quy tắc mô phỏng:

- `documentId` bắt đầu bằng `DOC-` và `documentType == "TEST_ID"` thì hợp lệ.
- Thiếu `documentId` là lỗi business input và trả `isValid = false`, không làm worker crash.
- Nếu `documentId == "DOC-FAIL"`, chủ động ném lỗi kỹ thuật để kiểm tra endpoint failure.
- Topic không biết phải được log và báo failure, không silently complete.

## 6. Lịch thực hành chi tiết

### Chặng 1 — Chuẩn bị môi trường (35 phút)

Từ repository root:

```powershell
.\.venv\Scripts\python.exe --version
$env:CAMUNDA_REST_URL = "http://localhost:8080/engine-rest"
$env:CAMUNDA_WORKER_ID = "day-08-python-worker"
```

Kiểm tra Camunda:

```powershell
Invoke-RestMethod -Uri "$env:CAMUNDA_REST_URL/version"
```

Nếu `.venv` chưa tồn tại, tạo đúng theo tài liệu vận hành của repository; không cài package global.

### Chặng 2 — Viết HTTP client nhỏ (75 phút)

Trong `worker.py`:

1. Đọc `CAMUNDA_REST_URL`, mặc định `http://localhost:8080/engine-rest` chỉ cho local lab.
2. Đọc `CAMUNDA_WORKER_ID`, nếu thiếu thì tạo ID local dễ nhận biết.
3. Đặt HTTP timeout hữu hạn, ví dụ 15 giây.
4. Encode payload bằng UTF-8 JSON.
5. Xử lý `HTTPError`, `URLError`, invalid JSON và response rỗng.
6. Không log toàn bộ document payload nếu sau này có dữ liệu nhạy cảm.

Endpoint cần hỗ trợ:

```text
POST /external-task/fetchAndLock
POST /external-task/{id}/complete
POST /external-task/{id}/failure
```

Payload `fetchAndLock` cần có:

- `workerId`.
- `maxTasks` giới hạn nhỏ, ban đầu là `2`.
- `usePriority: true`.
- Hai topics với `lockDuration` khoảng 60 giây.
- Chỉ yêu cầu variables cần dùng.

### Chặng 3 — Viết business handlers (60 phút)

Tạo helper đọc typed variables của Camunda, ví dụ biến nằm trong cấu trúc:

```json
{
  "documentId": {
    "value": "DOC-D08-001",
    "type": "String"
  }
}
```

Yêu cầu:

- Handler nhận dictionary thuần và trả dictionary output thuần.
- Chuyển output sang typed variable khi gọi complete.
- Không để handler biết REST URL hoặc task ID.
- Không gọi `sys.exit()` trong handler.

Checkpoint: có thể chạy handler trực tiếp trong Python shell với ba input hợp lệ, không hợp lệ và `DOC-FAIL`.

### Chặng 4 — Ghép vòng lặp worker (75 phút)

`run_once` thực hiện:

1. Fetch tasks.
2. Log số task nhận được.
3. Dispatch theo `topicName`.
4. Complete khi handler thành công.
5. Báo failure khi gặp lỗi kỹ thuật.

`run_loop` thực hiện:

- Không busy-loop khi không có task; nghỉ ngắn có giới hạn.
- Bắt `KeyboardInterrupt` để log và dừng gọn.
- Khi Camunda tạm thời không kết nối được, log lỗi rồi retry với delay; không crash-loop liên tục.
- Không giữ state quan trọng chỉ trong RAM.

Worker không được tự giảm retries dựa trên phỏng đoán. Lấy retries hiện tại từ task; khi failure, gửi giá trị phù hợp theo policy lab và ghi rõ policy trong README.

### Chặng 5 — Unit test không cần Camunda (75 phút)

Dùng `unittest` và `unittest.mock`, tối thiểu có:

| Test | Điều cần xác nhận |
|---|---|
| Valid document | Handler trả `isValid = true` |
| Missing document ID | Handler trả `isValid = false` |
| Forced technical error | Handler ném lỗi dự kiến |
| Process handler | Trả `processingStatus = PROCESSED` |
| Unknown topic | Dispatcher không complete nhầm |
| Successful dispatch | Mock `complete_task` nhận đúng typed variables |
| Failed dispatch | Mock `fail_task` được gọi, `complete_task` không được gọi |

Chạy:

```powershell
.\.venv\Scripts\python.exe -m unittest discover `
  -s camunda\day-08\python-worker `
  -p "test_*.py" `
  -v
```

### Chặng 6 — Integration test và report (80 phút)

Chạy worker trong một terminal, start các process instance trong terminal khác:

1. `DOC-D08-001`: happy path hoàn tất.
2. Thiếu `documentId`: đi tới manual correction.
3. `DOC-FAIL`: tạo controlled failure, sau đó dừng worker và khôi phục theo Day 07.

Chụp proof có log worker và trạng thái Cockpit nhưng không lộ dữ liệu cá nhân.

Viết `docs/reports/day-08-report.md` ngắn gọn:

- Kiến trúc worker đã học.
- Cách tách HTTP và business logic.
- Kết quả ba integration cases và unit tests.
- Một lỗi đã gặp và cách xác định nguyên nhân.

## 7. Tiêu chuẩn code tối thiểu

- Có type hints cho public functions.
- Có docstring ngắn cho hàm không hiển nhiên.
- Dùng `logging`, không dùng chuỗi `print()` rải rác.
- Mọi request có timeout.
- Không dùng bare `except`.
- Không log `errorDetails` chứa dữ liệu giả lập toàn bộ.
- Worker ID xuất hiện trong log để truy vết lock.
- Một vòng xử lý lỗi không làm dừng toàn bộ worker.

## 8. Validation

Chạy validation nhỏ nhất cho file mới:

```powershell
.\.venv\Scripts\python.exe -m unittest discover `
  -s camunda\day-08\python-worker `
  -p "test_*.py" `
  -v
```

Nếu file nằm trong phạm vi Ruff của repository:

```powershell
.\.venv\Scripts\python.exe -m ruff check camunda\day-08\python-worker
```

Không sửa các lỗi không liên quan ngoài phạm vi Day 08.

## 9. Definition of Done

- [ ] Worker lấy được cả hai topics bằng `fetchAndLock`.
- [ ] Happy path tự động hoàn thành không cần REST thủ công.
- [ ] Business input không hợp lệ được route đúng, không crash worker.
- [ ] Controlled technical failure được báo về Camunda.
- [ ] Unit tests đạt và có ảnh terminal chứng minh.
- [ ] Source không chứa secret, dependency mới hoặc dữ liệu thật.
- [ ] README có cách cấu hình, chạy, dừng và troubleshooting.
- [ ] Report ngắn có liên kết tới proof.

## 10. Cầu nối sang dự án OCR

Day 08 chỉ xây “vỏ” tích hợp. Khi làm capstone sau Day 12, `handle_process` có thể được thay bằng pipeline OCR nhưng protocol với Camunda vẫn giữ nguyên: fetch variables → xử lý → complete/failure/BPMN error. Nhờ vậy việc thêm OCR không đòi hỏi đập lại kiến trúc workflow.
