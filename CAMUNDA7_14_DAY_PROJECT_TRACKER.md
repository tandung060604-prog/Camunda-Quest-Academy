# CAMUNDA 7 — 14-DAY LEARNING & MINI PROJECT TRACKER

## 1. Thông tin dự án

**Tên dự án:** Camunda 7 — 14-Day Learning & Mini Project
**Thời lượng:** 14 ngày
**Thời gian học mỗi chặng:** 2–3 giờ thực hành tập trung
**Tổng thời gian dự kiến:** 28–42 giờ

> “Day” là đơn vị học theo thứ tự, không phải deadline theo ngày lịch. Thời
> lượng trên phản ánh trải nghiệm thực tế; các execution plan có thể chứa block
> mở rộng để đào sâu hoặc xử lý lỗi.
**Nền tảng:** Windows 64-bit
**Phạm vi:** Chỉ tập trung Camunda 7, không dùng Camunda 8 trừ khi được yêu cầu riêng.

---

## 2. Mục tiêu cuối khóa

Sau 14 ngày, người học cần có thể:

- Hiểu kiến trúc Camunda 7.
- Vẽ BPMN executable bằng Camunda Modeler.
- Deploy process vào Camunda Run.
- Sử dụng Cockpit, Tasklist và Admin.
- Làm việc với User Task, Form, Variables và Gateway.
- Sử dụng Timer Event, Message Event, Boundary Event và BPMN Error.
- Hiểu retry, incident và cách xử lý lỗi runtime.
- Tích hợp hệ thống ngoài qua REST API.
- Xây External Task Worker.
- Hiểu Spring Boot, Java Delegate và DMN.
- Hoàn thành một mini-project tích hợp Camunda 7 với AI/RAG.
- Có README, test case, tài liệu kiến trúc và demo workflow hoàn chỉnh.

---

## 3. Tài nguyên hiện có

### Java

```text
Java Runtime:
OpenJDK Temurin 11.0.31

Java Compiler:
javac 11.0.31

JAVA_HOME:
C:\Program Files\Eclipse Adoptium\jdk-11.0.31.11-hotspot\
```

Thứ tự Java đang được Windows ưu tiên:

```text
1. C:\Program Files\Eclipse Adoptium\jdk-11.0.31.11-hotspot\bin\java.exe
2. C:\Program Files (x86)\Common Files\Oracle\Java\java8path\java.exe
```

### Camunda

```text
C:\Camunda\
├── camunda-bpm-run-7.13.0\
└── camunda-modeler-5.49.0-win-x64\
```

### Trạng thái hiện tại

| Hạng mục | Trạng thái |
|---|---|
| Cài JDK 11 | DONE |
| Cấu hình JAVA_HOME | DONE |
| Cấu hình PATH | DONE |
| Kiểm tra `java -version` | DONE |
| Kiểm tra `javac -version` | DONE |
| Tải Camunda Run 7.13 | DONE |
| Giải nén Camunda Run | DONE |
| Tải Camunda Modeler | DONE |
| Giải nén Camunda Modeler | DONE |
| Chạy Camunda Run | TODO |
| Truy cập localhost:8080 | TODO |
| Mở Cockpit, Tasklist, Admin | TODO |
| Tạo BPMN đầu tiên | TODO |
| Deploy process đầu tiên | TODO |
| Hoàn thành process đầu tiên | TODO |

---

## 4. Kiến trúc cần hiểu

```text
Camunda Modeler
      │
      │ BPMN / DMN
      ▼
Camunda Process Engine
      │
      ├── Cockpit
      ├── Tasklist
      ├── Admin
      ├── REST API
      └── Database
             │
             ├── Java Delegate
             ├── External Task Worker
             ├── Spring Boot Application
             └── FastAPI / Node.js / Microservice
```

---

## 5. Quy tắc theo dõi tiến độ

Sử dụng đúng các trạng thái sau:

```text
TODO
IN PROGRESS
DONE
BLOCKED
SKIPPED
```

### Điều kiện để đánh dấu DONE

Không đánh dấu `DONE` chỉ vì đã đọc tài liệu hoặc xem video.

Một task chỉ được coi là hoàn thành khi có ít nhất một bằng chứng:

- Ảnh chụp màn hình.
- Log terminal.
- File `.bpmn`, `.dmn`, `.java`, `.py`, `.json`.
- API response.
- Process instance trong Cockpit.
- User Task đã hoàn thành trong Tasklist.
- Test case pass.
- Git commit.
- Có thể tự giải thích lại kiến thức bằng lời.

---

## 6. Lộ trình 14 ngày

## Day 1 — Khởi động hệ thống và process đầu tiên

### Mục tiêu

- Chạy Camunda Run.
- Mở được Cockpit, Tasklist, Admin.
- Vẽ và deploy một BPMN đơn giản.
- Chạy process instance từ đầu đến cuối.

### TODO

- [ ] Khởi động Camunda Run bằng `start.bat`.
- [ ] Truy cập `http://localhost:8080`.
- [ ] Đăng nhập bằng `demo/demo`.
- [ ] Mở Cockpit.
- [ ] Mở Tasklist.
- [ ] Mở Admin.
- [ ] Mở Camunda Modeler.
- [ ] Tạo process `Start → User Task → End`.
- [ ] Đặt Process ID.
- [ ] Đặt Process Name.
- [ ] Bật Executable.
- [ ] Deploy qua `http://localhost:8080/engine-rest`.
- [ ] Start process instance.
- [ ] Claim User Task.
- [ ] Complete User Task.
- [ ] Xác nhận process kết thúc trong Cockpit.

### Đầu ra bắt buộc

```text
first-process.bpmn
Ảnh Cockpit
Ảnh Tasklist
Log chạy Camunda
```

---

## Day 2 — Variables, User Task và Forms

**Trạng thái:** `DONE` — đã xác minh BPMN, Generated Task Form, deployment và
REST history của ba process instance.

### Kiến thức

- Process variable.
- Task variable.
- Business key.
- Assignee.
- Candidate user.
- Candidate group.
- Task lifecycle.
- Form field.

### Bài thực hành

Quy trình xin nghỉ phép:

```text
Start
  ↓
Nhân viên gửi đơn
  ↓
Quản lý xét duyệt
  ↓
End
```

### TODO

- [x] Tạo biến `employeeName`.
- [x] Tạo biến `numberOfDays`.
- [x] Tạo biến `reason`.
- [x] Tạo biến `approved`.
- [x] Gán task cho một user hoặc group.
- [x] Claim và complete task.
- [x] Kiểm tra variables trong Cockpit/REST history.
- [x] Tạo ít nhất 3 process instance với dữ liệu khác nhau.

---

## Day 3 — Gateway và điều kiện nghiệp vụ

**Trạng thái:** `DONE` — BPMN, hai route kiểm thử và REST history proof đã được review ngày 21/07/2026.

**Execution plan:**
[`docs/plans/active/DAY_03_GATEWAYS_CONDITIONS_PLAN.md`](docs/plans/active/DAY_03_GATEWAYS_CONDITIONS_PLAN.md)

**Báo cáo:**
[`docs/reports/day-03-report.md`](docs/reports/day-03-report.md)

### Kiến thức

- Exclusive Gateway.
- Parallel Gateway.
- Conditional sequence flow.
- Default flow.
- FEEL/JUEL expression trong Camunda 7.

### Bài thực hành

```text
Nhân viên gửi đơn
        ↓
Số ngày nghỉ > 3?
   ├── Có → Trưởng phòng duyệt
   └── Không → Quản lý duyệt
        ↓
End
```

### TODO

- [x] Tạo Exclusive Gateway.
- [x] Viết điều kiện dựa trên `numberOfDays`.
- [x] Cấu hình default flow.
- [x] Test trường hợp `numberOfDays = 2`.
- [x] Test trường hợp `numberOfDays = 5`.
- [x] Xác nhận process đi đúng nhánh.

---

## Day 4 — Timer, Boundary Event và Escalation

**Trạng thái:** `DONE_WITH_PROOF_BACKLOG` — happy path và timeout path đã PASS; còn thiếu ảnh Modeler và Cockpit/history proof.

**Execution plan:**
[`docs/plans/active/DAY_04_TIMERS_BOUNDARY_ESCALATION_PLAN.md`](docs/plans/active/DAY_04_TIMERS_BOUNDARY_ESCALATION_PLAN.md)

**Báo cáo:**
[`docs/reports/day-04-report.md`](docs/reports/day-04-report.md)

### Kiến thức

- Timer Start Event.
- Intermediate Timer Event.
- Boundary Timer Event.
- Interrupting và non-interrupting event.
- Escalation.

### Bài thực hành

```text
Nhận yêu cầu
  ↓
User Task: Xử lý yêu cầu
  ├── Quá hạn → Escalation
  └── Hoàn thành → End
```

### TODO

- [x] Gắn Boundary Timer vào User Task.
- [x] Test timeout ngắn.
- [x] Tạo nhánh escalation.
- [ ] Quan sát token trong Cockpit.
- [x] Giải thích interrupting và non-interrupting.

---

## Day 5 — Message Event, Signal Event và Subprocess

**Trạng thái:** `DONE` — message correlation, call activity và signal broadcast đã được review ngày 21/07/2026.

**Execution plan:**
[`docs/plans/active/DAY_05_MESSAGES_SIGNALS_SUBPROCESS_PLAN.md`](docs/plans/active/DAY_05_MESSAGES_SIGNALS_SUBPROCESS_PLAN.md)

**Báo cáo:**
[`docs/reports/day-05-report.md`](docs/reports/day-05-report.md)

### Kiến thức

- Message Start Event.
- Intermediate Message Catch Event.
- Message correlation.
- Signal Event.
- Embedded Subprocess.
- Event Subprocess.
- Call Activity.

### TODO

- [x] Tạo một process chờ message.
- [x] Gửi message bằng REST API.
- [x] Correlate message theo business key.
- [x] Tạo subprocess.
- [x] Tạo call activity.
- [x] So sánh message và signal.

---

## Day 6 — REST API cơ bản

**Trạng thái:** `DONE` — đã deploy, start, query, claim, complete, kiểm tra history và xóa an toàn instance thử nghiệm qua REST API ngày 22/07/2026.

**Execution plan:**
[`docs/plans/active/DAY_06_REST_API_PRACTICE_PLAN.md`](docs/plans/active/DAY_06_REST_API_PRACTICE_PLAN.md)

**Báo cáo:**
[`docs/reports/day-06-report.md`](docs/reports/day-06-report.md)

### REST endpoint cần thực hành

- Deploy process.
- Start process instance.
- Get task list.
- Claim task.
- Complete task.
- Get variables.
- Get process definition.
- Get process instance.
- Delete process instance thử nghiệm.

### TODO

- [x] Dùng PowerShell gửi request.
- [x] Start process bằng REST.
- [x] Lấy danh sách task.
- [x] Complete task bằng REST.
- [x] Gửi variables đúng schema.
- [x] Lưu command collection dưới dạng REST API practice notes.

---

## Day 7 — External Task Worker

**Trạng thái:** `TODO`.

**Execution plan:**
[`docs/plans/active/DAY_07_EXTERNAL_TASK_LIFECYCLE_PLAN.md`](docs/plans/active/DAY_07_EXTERNAL_TASK_LIFECYCLE_PLAN.md)

### Kiến thức

- External Task pattern.
- Topic.
- Worker ID.
- Fetch and lock.
- Lock duration.
- Complete.
- Failure.
- Retry.
- Incident.

### BPMN

```text
Start
  ↓
External Task: Validate document
Topic: validate-document
  ↓
External Task: Process document
Topic: process-document
  ↓
End
```

### TODO

- [ ] Tạo External Task trong BPMN.
- [ ] Đặt topic.
- [ ] Fetch and lock task.
- [ ] Complete task.
- [ ] Trả variables về process.
- [ ] Tạo lỗi có chủ đích.
- [ ] Quan sát retry và incident.

---

## Day 8 — FastAPI hoặc Python Worker

**Trạng thái:** `TODO`.

**Execution plan:**
[`docs/plans/active/DAY_08_PYTHON_EXTERNAL_WORKER_PLAN.md`](docs/plans/active/DAY_08_PYTHON_EXTERNAL_WORKER_PLAN.md)

### Mục tiêu

Tích hợp Camunda với một service Python độc lập.

### TODO

- [ ] Tạo worker Python.
- [ ] Worker poll external task.
- [ ] Đọc variables.
- [ ] Gọi một service giả lập.
- [ ] Complete task khi thành công.
- [ ] Report failure khi lỗi.
- [ ] Thêm logging.
- [ ] Tạo README chạy worker.

---

## Day 9 — Spring Boot và Java Delegate

**Trạng thái:** `TODO`.

**Execution plan:**
[`docs/plans/active/DAY_09_SPRING_BOOT_JAVA_DELEGATE_PLAN.md`](docs/plans/active/DAY_09_SPRING_BOOT_JAVA_DELEGATE_PLAN.md)

### Kiến thức

- Embedded Process Engine.
- Camunda Spring Boot Starter.
- JavaDelegate.
- DelegateExecution.
- Spring Bean.
- Service Task.
- Process engine services.

### TODO

- [ ] Tạo project Spring Boot.
- [ ] Thêm Camunda dependency phù hợp.
- [ ] Tạo `Application.java`.
- [ ] Tạo `ValidateRequestDelegate.java`.
- [ ] Gọi delegate từ BPMN.
- [ ] Đọc và ghi process variable.
- [ ] Chạy process trong ứng dụng Spring Boot.

---

## Day 10 — Async Continuation, Job Executor và Error Handling

**Trạng thái:** `TODO`.

**Execution plan:**
[`docs/plans/active/DAY_10_ASYNC_JOBS_ERROR_HANDLING_PLAN.md`](docs/plans/active/DAY_10_ASYNC_JOBS_ERROR_HANDLING_PLAN.md)

### Kiến thức

- Async before.
- Async after.
- Transaction boundary.
- Job Executor.
- Technical exception.
- BPMN Error.
- Incident.
- Retry cycle.

### TODO

- [ ] Cấu hình async before.
- [ ] Cấu hình async after.
- [ ] Tạo exception trong delegate.
- [ ] Quan sát failed job.
- [ ] Retry job trong Cockpit.
- [ ] Tạo BPMN Error và boundary error.
- [ ] Phân biệt business error và technical error.

---

## Day 11 — DMN và Business Rule Task

**Trạng thái:** `TODO`.

**Execution plan:**
[`docs/plans/active/DAY_11_DMN_BUSINESS_RULE_PLAN.md`](docs/plans/active/DAY_11_DMN_BUSINESS_RULE_PLAN.md)

### Kiến thức

- Decision table.
- Input.
- Output.
- Hit Policy.
- Business Rule Task.
- BPMN gọi DMN.

### Bài thực hành

```text
riskScore < 30  → AUTO_APPROVE
30–70           → HUMAN_REVIEW
> 70            → REJECT
```

### TODO

- [ ] Tạo file `.dmn`.
- [ ] Tạo ít nhất 3 rule.
- [ ] Gọi DMN từ BPMN.
- [ ] Mapping input/output.
- [ ] Test 3 mức riskScore.
- [ ] Chụp kết quả trong Cockpit.

---

## Day 12 — Thiết kế dự án OCR mở thẻ ngân hàng

**Trạng thái:** `TODO`.

**Execution plan:**
[`docs/plans/active/DAY_12_OCR_CAPSTONE_DESIGN_PLAN.md`](docs/plans/active/DAY_12_OCR_CAPSTONE_DESIGN_PLAN.md)

## Mini-project

**OCR-assisted Bank Card Opening Workflow**

### Luồng

```text
Khách hàng tải ảnh CCCD trong ứng dụng dự án bên ngoài
    ↓
Camunda tạo External Task `extract-id-card`
    ↓
Python OCR Worker nhận task và tiền xử lý ảnh
    ↓
OCR + chuẩn hóa trường dữ liệu + tính confidence
    ↓
Camunda quyết định kết quả
    ├── Đủ dữ liệu, confidence cao → Auto Continue
    ├── Chưa chắc chắn → Manual Review
    └── Thiếu ID/ảnh không đọc được → Request Reupload
    ↓
End
```

### TODO

- [ ] Viết use case và ranh giới MVP.
- [ ] Xác định actors: khách hàng, reviewer, Camunda, OCR Worker.
- [ ] Xác định process variables và quy tắc không lưu ảnh CCCD trong Academy.
- [ ] Chốt External Task topic `extract-id-card` và contract input/output.
- [ ] Xác định Manual Review và Request Reupload.
- [ ] Xác định ngưỡng confidence và ba outcome.
- [ ] Vẽ BPMN phiên bản đầu.
- [ ] Viết `architecture.md` và acceptance criteria trong repository độc lập.

---

## Day 13 — Implement dự án OCR trong repository độc lập

### TODO

- [ ] Tạo repository riêng cho BPMN, worker, test data giả lập và tài liệu.
- [ ] Deploy BPMN vào Camunda 7.
- [ ] Implement Python External Task Worker.
- [ ] Implement pipeline tiền xử lý, OCR, chuẩn hóa và confidence.
- [ ] Trả process variables về Camunda mà không log dữ liệu nhạy cảm.
- [ ] Implement Manual Review và Request Reupload.
- [ ] Tạo retry, BPMN Error và technical failure path.
- [ ] Test end-to-end tối thiểu ba outcome.
- [ ] Ghi log đã che dữ liệu và lưu reference bằng chứng trong Academy.

---

## Day 14 — Nghiệm thu, tài liệu và demo OCR

### TODO

- [ ] Tạo ít nhất 10 ảnh CCCD giả lập, không dùng giấy tờ thật.
- [ ] Test ảnh sạch và tên dài → Auto Continue.
- [ ] Test ảnh xoay, tối, contrast thấp, blur và phối cảnh.
- [ ] Test che ngày sinh → Manual Review.
- [ ] Test thiếu ID thử nghiệm → Request Reupload.
- [ ] Test worker failure, retry và BPMN Error.
- [ ] Tổng hợp precision theo trường dữ liệu và tỷ lệ ba outcome.
- [ ] Viết README.
- [ ] Viết setup guide.
- [ ] Viết architecture diagram.
- [ ] Chuẩn bị demo 3–5 phút.
- [ ] Đánh giá kết quả cuối khóa.

---

## 7. Cấu trúc thư mục mini-project đề xuất

```text
camunda7-ocr-bank-card-opening/
├── README.md
├── docs/
│   ├── architecture.md
│   ├── workflow-explanation.md
│   ├── daily-progress.md
│   └── test-cases.md
├── bpmn/
│   └── bank-card-opening.bpmn
├── dmn/
│   └── ocr-confidence-routing.dmn
├── workers/
│   └── ocr-worker/
├── fixtures/
│   └── synthetic-id-cards/
├── postman/
│   └── camunda7-api.collection.json
├── tests/
└── evidence/
    ├── screenshots/
    ├── logs/
    └── api-responses/
```

---

## 8. Mẫu cập nhật tiến độ hằng ngày

```markdown
# Camunda 7 Daily Update

## Thông tin
- Day:
- Ngày:
- Thời gian dự kiến:
- Thời gian thực tế:

## Mục tiêu hôm nay
-
-
-

## TODO
- [ ] Task 1
- [ ] Task 2
- [ ] Task 3

## Đã hoàn thành
- [x]

## Bằng chứng
- Log:
- Ảnh:
- File:
- API response:
- Git commit:

## Blocker
- Lỗi:
- Nguyên nhân dự đoán:
- Đã thử:
- Kết quả:

## Kiến thức đã học
-
-

## Điều chưa hiểu
-
-

## Tự đánh giá
- Tiến độ:
- Mức độ hiểu:
- Mức độ thực hành:
- Thời gian tập trung:

## TODO chuyển sang ngày tiếp theo
-
-
```

---

## 9. Mẫu báo cáo cuối ngày

```markdown
# Daily Report — Day X

## 1. Kế hoạch ban đầu
-

## 2. Kết quả thực tế
-

## 3. Task hoàn thành
-

## 4. Task chưa hoàn thành
-

## 5. Bằng chứng
-

## 6. Lỗi và blocker
-

## 7. Kiến thức đã nắm được
-

## 8. File hoặc sản phẩm đã tạo
-

## 9. Đánh giá tiến độ
- Hoàn thành: ...%
- Chất lượng: .../10
- Mức độ hiểu: .../10

## 10. Kế hoạch ngày tiếp theo
-
```

---

## 10. Project Instructions dành cho ChatGPT

Sao chép nội dung dưới đây vào phần hướng dẫn của ChatGPT Project:

```text
Bạn là Camunda 7 Learning Coach và Project Progress Tracker của tôi.

Bối cảnh:
- Tôi học Camunda 7 trong 14 ngày.
- Mỗi ngày tôi có 6–7 giờ tập trung.
- Tôi là người mới học Camunda nhưng có định hướng AI, RAG, LLM App và sản phẩm thực tế.
- Tôi chỉ tập trung Camunda 7, không chuyển sang Camunda 8 trừ khi tôi yêu cầu.
- Môi trường:
  - Windows 64-bit
  - Eclipse Temurin JDK 11.0.31
  - Camunda BPM Run 7.13.0
  - Camunda Modeler 5.49.0
- Thư mục:
  - C:\Camunda\camunda-bpm-run-7.13.0
  - C:\Camunda\camunda-modeler-5.49.0-win-x64
- Mini-project:
  AI/RAG Knowledge Update Approval Workflow.

Nhiệm vụ:
1. Theo dõi tiến độ theo từng ngày.
2. Chia công việc thành TODO nhỏ, có thứ tự và thời lượng.
3. Dùng trạng thái TODO, IN PROGRESS, DONE, BLOCKED, SKIPPED.
4. Không tự đánh dấu DONE khi chưa có bằng chứng.
5. Yêu cầu log, ảnh, code, file hoặc kết quả chạy để xác minh.
6. Khi có lỗi, phân tích theo thứ tự:
   môi trường → cấu hình → BPMN → deployment → runtime → API → code.
7. Cuối mỗi ngày, tạo báo cáo:
   - Kế hoạch.
   - Việc đã hoàn thành.
   - Việc chưa hoàn thành.
   - Blocker.
   - Kiến thức đã học.
   - File đã tạo.
   - Tiến độ phần trăm.
   - TODO chuyển sang ngày sau.
8. Ưu tiên thực hành hơn lý thuyết.
9. Giải thích từng bước phù hợp với người mới.
10. Liên hệ Camunda với AI/RAG ở External Task Worker, REST API và Human-in-the-Loop.
11. Cảnh báo khi tài liệu hoặc hướng dẫn không tương thích với Camunda 7.13.
12. Không đưa tính năng riêng của Camunda 8 vào bài học.

Khi tôi bắt đầu ngày học:
1. Xác định hôm nay là Day mấy.
2. Kiểm tra TODO tồn đọng.
3. Xác định số giờ tôi có.
4. Xác định đầu ra quan trọng nhất.
5. Lập kế hoạch theo block 60–90 phút.
6. Cuối ngày, yêu cầu tôi gửi bằng chứng để review.
```

---

## 11. Lệnh khởi động Day 1

```powershell
cd C:\Camunda\camunda-bpm-run-7.13.0
.\start.bat
```

Sau khi server chạy:

```text
http://localhost:8080
```

Tài khoản thử nghiệm:

```text
Username: demo
Password: demo
```

REST endpoint:

```text
http://localhost:8080/engine-rest
```

---

## 12. Mốc hoàn thành toàn bộ lộ trình

Dự án được coi là hoàn thành khi đạt tất cả điều kiện:

- [ ] Có BPMN executable.
- [ ] Có DMN.
- [ ] Có Human-in-the-Loop.
- [ ] Có External Task Worker.
- [ ] Có REST API integration.
- [ ] Có Java Delegate hoặc Spring Boot integration.
- [ ] Có retry và incident handling.
- [ ] Có ít nhất 10 test case.
- [ ] Có README.
- [ ] Có architecture document.
- [ ] Có bằng chứng chạy end-to-end.
- [ ] Có demo 3–5 phút.
- [ ] Có tổng kết kiến thức sau 14 ngày.
