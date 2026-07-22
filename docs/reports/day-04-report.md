# Day 04 Report — Timer, Boundary Event và Escalation

## 1. Thông tin chung

- **Ngày thực hiện:** 2026-07-21
- **Trạng thái:** `DONE_WITH_PROOF_BACKLOG`
- **Process ID:** `day-04-timed-request`
- **Process Name:** `Day 4 - Timed Request`
- **Execution platform:** Camunda Platform 7
- **Timer duration:** `PT1M`
- **Candidate user:** `demo`

> **Review ngày 21/07/2026:** Chức năng và hai route đã đạt. Bundle còn thiếu
> ảnh Modeler `01-modeler-boundary-timer.png` và proof Cockpit/history theo
> checklist nghiêm ngặt của execution plan.

## 2. Mục tiêu

Xây dựng và kiểm thử một quy trình xử lý yêu cầu có giới hạn thời gian:

```text
Start
→ Gửi yêu cầu
→ Xử lý yêu cầu
→ End bình thường
       │
       └─ Interrupting Boundary Timer PT1M
            → Xử lý quá hạn
            → End quá hạn
```

Khi task `handle_request_task` không được hoàn thành trong một phút, Boundary Timer phải hủy task gốc và chuyển process sang `escalation_review_task`.

## 3. Kết quả triển khai

BPMN đã được cấu hình với các thành phần chính:

| Thành phần | ID / cấu hình |
|---|---|
| Process | `day-04-timed-request` |
| Gửi yêu cầu | `submit_request_task` |
| Xử lý yêu cầu | `handle_request_task` |
| Boundary Timer | `handling_timeout_event` |
| Timer | Duration `PT1M` |
| Nhánh quá hạn | `escalation_review_task` |
| End bình thường | `normal_end_event` |
| End quá hạn | `timeout_end_event` |

Boundary Timer được gắn trực tiếp vào `handle_request_task`. Thuộc tính `cancelActivity` không được khai báo trong XML nên sử dụng giá trị mặc định `true`, tương đương **interrupting Boundary Timer**.

## 4. Form và process variables

### Task `submit_request_task`

| Variable | Type | Validation |
|---|---|---|
| `requestTitle` | String | required |
| `requestDetails` | String | required |

### Task `handle_request_task`

| Variable | Type |
|---|---|
| `requestTitle` | String |
| `requestDetails` | String |
| `resolution` | String |

### Task `escalation_review_task`

| Variable | Type |
|---|---|
| `escalationNote` | String |

## 5. Kết quả kiểm thử

| ID | Business key | Kịch bản | Kết quả thực tế | Trạng thái |
|---|---|---|---|---|
| TC-D4-01 | `D4-HAPPY-001` | Hoàn thành `handle_request_task` trước 60 giây | Process kết thúc theo nhánh bình thường; Tasklist không còn task active | `PASS` |
| TC-D4-02 | `D4-TIMEOUT-PROOF-001` | Complete task gửi yêu cầu và để task xử lý chờ quá 60 giây | Timer kích hoạt, `escalation_review_task` xuất hiện, task quá hạn được complete, task count về `0`, runtime query trả `[]` | `PASS` |

## 6. Bằng chứng

### Happy path

Tasklist không còn task active sau khi hoàn thành quy trình:

![Happy path — Tasklist empty](./proofs/day-04/02-happy-path-tasklist-empty.png)

### Timeout tạo task escalation

REST API trả về:

```text
taskDefinitionKey = escalation_review_task
name = Xử lý quá hạn
```

![Timeout — escalation task active](./proofs/day-04/03-escalation-task-active.png)

### Timeout instance kết thúc

Sau khi claim và submit task quá hạn:

```text
Final task count: 0
GET /process-instance?... → []
```

Kết quả `[]` xác nhận process instance không còn trong runtime.

![Timeout — final state](./proofs/day-04/04-timeout-final-state.png)

## 7. Lỗi đã gặp và cách xử lý

### Biến PowerShell không tồn tại giữa các tab

Biến `$camundaRest` được tạo ở một tab nhưng được sử dụng ở tab khác, khiến URI không có hostname.

**Cách xử lý:** khai báo lại trong đúng tab:

```powershell
$camundaRest = "http://localhost:8080/engine-rest"
```

### Ký tự điều khiển trước tên biến

Ký tự `^F` xuất hiện trước `$camundaRest`, khiến PowerShell hiểu tên biến như một lệnh.

**Cách xử lý:** tạo dòng lệnh sạch và nhập lại phép gán biến.

### Lỗi hiển thị tiếng Việt

Windows PowerShell 5.1 hiển thị tên task tiếng Việt sai encoding, nhưng các trường kỹ thuật như `taskDefinitionKey` vẫn chính xác.

**Cách xử lý:** kiểm tra bằng các ID ổn định:

```text
submit_request_task
handle_request_task
escalation_review_task
```

### Nhầm kết quả `.Count` với response rỗng

PowerShell có lúc bọc response rỗng thành một object hoặc mảng khiến `.Count` hiển thị `1`.

**Cách xử lý:** xác minh bằng response thô:

```powershell
curl.exe -s "$camundaRest/process-instance?processInstanceIds=$timeoutProofId"
```

Response `[]` được dùng làm bằng chứng instance đã kết thúc.

### History API không trả dữ liệu

Các truy vấn `history/activity-instance` và `history/task` không trả bản ghi trong môi trường hiện tại.

**Cách xử lý:** sử dụng runtime task query, `task/count` và response `process-instance` để chứng minh trạng thái workflow.

## 8. Kiến thức đã nắm được

- **Timer Start Event:** khởi động process theo lịch hoặc chu kỳ.
- **Intermediate Timer Catch Event:** giữ token chờ trong luồng process.
- **Boundary Timer Event:** theo dõi thời gian của một activity đang active.
- **`PT1M`:** ISO-8601 duration biểu diễn một phút.
- **Interrupting Boundary Timer:** timer kích hoạt sẽ hủy activity gốc và chỉ tiếp tục nhánh timeout.
- **Non-interrupting Boundary Timer:** activity gốc vẫn tồn tại và một token mới được tạo cho nhánh timer.
- Timer của bài này chỉ bắt đầu khi process đi vào `handle_request_task`, không bắt đầu ngay khi process instance được start.

## 9. Definition of Done

- [x] Có BPMN Day 4 riêng.
- [x] Process ID là `day-04-timed-request`.
- [x] Boundary Timer gắn đúng `handle_request_task`.
- [x] Timer sử dụng Duration `PT1M`.
- [x] Timer là interrupting.
- [x] Happy path hoàn thành trước timeout.
- [x] Timeout path tạo `escalation_review_task`.
- [x] Task quá hạn được claim và complete.
- [x] Timeout process không còn task runtime.
- [x] Runtime process query trả `[]`.
- [x] Giải thích được interrupting và non-interrupting.
- [x] Có proof PowerShell và Tasklist.
- [ ] Bổ sung ảnh Modeler thể hiện Boundary Timer và Properties Panel.
- [ ] Bổ sung proof Cockpit/history nếu môi trường hỗ trợ.

## 10. Đánh giá

- **Tiến độ chức năng:** 100%
- **Proof bundle:** 3/5 proof theo execution plan
- **Trạng thái cuối:** `DONE_WITH_PROOF_BACKLOG`

## 11. Bước tiếp theo

Chuyển sang **Day 5 — Message Event, Signal Event và Subprocess** sau khi bổ sung proof còn thiếu:

- Message correlation theo business key.
- Signal broadcast.
- Embedded Subprocess.
- Call Activity.
