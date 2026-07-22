# Day 06 Report — Camunda 7 REST API

## 1. Trạng thái

- **Trạng thái:** `DONE`
- **Môi trường:** Camunda Run 7.13, Camunda Modeler 5.49, JDK 11, Windows PowerShell
- **Process:** `day-03-leave-request-routing`
- **Business key:** `D6-REST-001`
- **Mức hoàn thành:** 100%

## 2. Mục tiêu bài lab

Day 06 không tạo BPMN mới. Tôi dùng lại process Day 03 để học cách một backend hoặc worker điều khiển Camunda bằng REST API:

```text
PowerShell → HTTP/JSON → Camunda REST API → Process Engine → Runtime/History
```

PowerShell chỉ đóng vai trò HTTP client. Sau này có thể thay bằng FastAPI, Spring Boot, Node.js hoặc Python worker.

## 3. Những việc đã làm

### Deploy bằng REST

Tôi deploy BPMN Day 03 qua endpoint multipart:

```text
POST /engine-rest/deployment/create
```

Kết quả:

```text
Deployment name: day-06-rest-deployment
Process version: 2
Suspended: False
```

### Start process

Tôi start instance:

```text
D6-REST-001
```

Camunda tạo task đầu tiên:

```text
employee_submit_task
```

### Query, Claim và Complete

Tôi query task theo process instance ID, claim task cho user `demo`, rồi complete với typed variables:

```text
employeeName = REST Learner (String)
numberOfDays = 2 (Long)
reason = REST practice (String)
```

Gateway đọc `numberOfDays = 2` và route tới:

```text
manager_review_task
```

Task quản lý được complete với:

```text
approved = true (Boolean)
```

### Runtime và History

Sau khi hoàn thành:

```text
RuntimeTaskCount = 0
RuntimeInstanceCount = 0
```

History activity:

```text
start_event
→ employee_submit_task
→ leave_days_gateway
→ manager_review_task
→ end_event
```

History variables:

```text
approved = True (Boolean)
employeeName = REST Learner (String)
numberOfDays = 2 (Long)
reason = REST practice (String)
```

### Delete an toàn

Tôi tạo riêng instance:

```text
D6-DELETE-ONLY-001
```

Tôi kiểm tra business key, instance ID và task hiện tại trước khi DELETE. Sau khi xóa:

```text
RuntimeInstanceCount = 0
RuntimeTaskCount = 0
```

## 4. Kiến thức đã học

### REST method

- `GET`: đọc dữ liệu.
- `POST`: deploy, start hoặc thực hiện hành động.
- `DELETE`: thao tác phá hủy.

### Typed variables

Camunda cần cả `value` và `type`. Giá trị `2` kiểu `Long` khác với chuỗi `"2"` và ảnh hưởng trực tiếp tới Gateway.

### Business key và instance ID

- Business key do ứng dụng đặt theo nghiệp vụ.
- Instance ID do Camunda sinh để định danh kỹ thuật.

### Runtime và History

- Runtime API chứa dữ liệu đang hoạt động.
- History API lưu dấu vết sau khi process kết thúc.

### Task lifecycle

```text
Created → Candidate → Claimed → Completed
```

### Safe delete

Luôn query và đối chiếu business key, instance ID và task trước khi xóa.

## 5. Lỗi đã gặp

### Invalid URI

Nguyên nhân: `$camundaRest` chưa được khai báo trong terminal mới.

### ParserError

Nguyên nhân: gõ dính hai lệnh PowerShell trên cùng một dòng.

## 6. Bằng chứng

### REST deployment

![REST deployment](proofs/day-06/01-rest-deployment.png)

### Start và query task

![Start and task query](proofs/day-06/02-start-and-task-query.png)

### Claim, complete và gateway route

![Claim complete](proofs/day-06/03-claim-complete.png)

### Variables và activity history

![History variables](proofs/day-06/04-history-variables.png)

### Delete test instance

![Delete test instance](proofs/day-06/05-delete-test-instance.png)

## 7. Đánh giá cá nhân

Phần lớn lệnh được thực hiện bằng cách làm theo hướng dẫn và copy-paste. Sau khi tổng kết, tôi hiểu rằng mục tiêu thật không phải thuộc PowerShell mà là hiểu contract giữa hệ thống bên ngoài và Camunda:

```text
deploy → start → query → claim → complete → history → safe delete
```

Tôi cần biết endpoint, method, JSON body, response và cách kiểm tra kết quả, thay vì ghi nhớ toàn bộ cú pháp.

## 8. Sản phẩm

```text
docs/day-06/
├── rest-api-practice.md
├── test-cases.md
└── day6_camunda_rest_api_presentation.html

docs/reports/
├── day-06-report.md
└── proofs/day-06/
    ├── 01-rest-deployment.png
    ├── 02-start-and-task-query.png
    ├── 03-claim-complete.png
    ├── 04-history-variables.png
    └── 05-delete-test-instance.png
```

## 9. Bước tiếp theo

Day 07 — External Task Lifecycle: topic, fetch and lock, worker ID, lock duration, complete, failure, retries và incident.
