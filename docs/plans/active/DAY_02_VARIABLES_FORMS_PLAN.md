# Day 2 Execution Plan — Variables, User Task và Forms

## Trạng thái

- Ngày dự kiến thực hiện: 2026-07-20, sau khi đóng proof Day 1.
- Trạng thái: `DONE` — phạm vi kỹ thuật Day 2 đã được Codex xác minh bằng BPMN,
  Modeler, Cockpit và REST history proof.
- Chế độ: tăng tốc để hoàn thành trong hôm nay.
- Thời gian thực hành: khoảng 5 giờ 45 phút.
- Thời gian nghỉ: 3 lần, mỗi lần 10 phút.
- Tổng thời gian dự kiến: khoảng 6 giờ 15 phút.
- Quy tắc: không đánh dấu `DONE` nếu chưa có BPMN, ảnh hoặc REST proof.

## Goal

Thiết kế và chạy một quy trình xin nghỉ phép trên Camunda Run 7.13 để thực hành:

- process variable và task-local variable;
- business key;
- assignee, candidate user và candidate group;
- vòng đời User Task;
- Generated Task Form;
- kiểm tra variables trong Cockpit và REST API;
- chạy ít nhất ba process instance với dữ liệu khác nhau.

## User-visible outcome

Cuối Day 2, người học có thể tự tạo và chứng minh quy trình:

```text
Start Event
→ Nhân viên gửi đơn
→ Quản lý xét duyệt
→ End Event
```

Ba hồ sơ nghỉ phép có business key và dữ liệu khác nhau đều phải chạy tới End.
Biến `approved` chỉ được lưu để quan sát; việc rẽ nhánh Approve/Reject thuộc Day 3.

## Gate 0 — Đóng proof Day 1 trước khi học Day 2

### Thời lượng

25 phút.

### Việc phải làm

1. Mở file đã chuẩn hóa:

   ```text
   camunda/day-01/first-process.bpmn
   ```

2. Xác nhận Modeler vẫn mở diagram bình thường sau khi element ID được chuẩn hóa.

3. Deploy lại file tới:

   ```text
   http://localhost:8080/engine-rest
   ```

4. Chụp ít nhất:

   - Modeler có diagram và Process ID;
   - deployment success;
   - Cockpit có definition;
   - Tasklist có task hoặc lịch sử thao tác;
   - terminal Camunda Run.

5. Gửi proof cho Codex. Nếu thiếu ảnh Admin nhưng đã chứng minh được đăng nhập và
   dùng đủ Cockpit/Tasklist, ghi rõ để Codex đánh giá thay vì tự đánh dấu `DONE`.

### Điều kiện qua gate

- [ ] BPMN Day 1 mở được sau chuẩn hóa ID.
- [ ] Deploy lại thành công.
- [ ] Proof mới đã được lưu hoặc gửi cho Codex.

Nếu deploy lại thất bại, dừng Day 2 và sửa Day 1 trước.

## In scope

- BPMN Platform 7 tương thích Camunda Run 7.13.
- Hai User Task theo quy trình xin nghỉ phép.
- Generated Task Forms cấu hình trực tiếp trong BPMN.
- Bốn biến bắt buộc: `employeeName`, `numberOfDays`, `reason`, `approved`.
- Candidate User `demo` để thực hành Claim.
- Ba business key rõ nghĩa.
- Ba bộ dữ liệu khác nhau.
- Quan sát process variables qua Cockpit và REST.
- Một bài quan sát task-local variable ở mức tùy chọn.

## Out of scope

- Không thêm Exclusive Gateway hoặc điều kiện `${approved}`; đó là Day 3.
- Không tạo Java Delegate, External Task Worker hoặc Spring Boot.
- Không thêm form framework, JavaScript form hoặc package mới.
- Không bật Live Camunda Mode của website Camunda Quest Academy.
- Không thay đổi `.env` của website.
- Không lưu credential trong BPMN, report hoặc Git.
- Không dùng Camunda 8 Form, Zeebe property hoặc FEEL của Camunda 8.

## Relevant context

- `CAMUNDA7_14_DAY_PROJECT_TRACKER.md` — Day 2.
- `camunda/AGENTS.md` — quy ước ID và tài sản Camunda.
- `docs/plans/active/DAY_01_CAMUNDA_RUN_PLAN.md` — gate hoàn tất Day 1.
- `camunda/day-01/first-process.bpmn` — ví dụ BPMN tối giản đã chạy.
- `camunda/day-02/leave-request.bpmn` — đầu ra BPMN Day 2.
- `docs/reports/proofs/day-02/` — ảnh proof.
- `docs/reports/day-02-report.md` — chỉ tạo sau khi review proof.

Tài liệu Camunda 7 chính thức tham khảo:

- [Generated Task Forms](https://docs.camunda.org/manual/7.13/user-guide/task-forms/#generated-task-forms)
- [Process Variables](https://docs.camunda.org/manual/7.13/user-guide/process-engine/variables/)
- [User Task](https://docs.camunda.org/manual/7.13/reference/bpmn20/tasks/user-task/)
- [Start Process Instance REST API](https://docs.camunda.org/manual/7.13/reference/rest/process-definition/post-start-process-instance/)

## Dependency impact

- Không thêm dependency.
- Chỉ dùng Camunda Run 7.13, Modeler 5.49, trình duyệt và PowerShell đã có.
- Runtime tiếp tục nằm tại `C:\Camunda`; sản phẩm học tập nằm trong repository.

## Decisions

### Process và element IDs

- File: `camunda/day-02/leave-request.bpmn`.
- Process ID: `day-02-leave-request`.
- Process Name: `Day 2 - Leave Request`.
- Element IDs:
  - `start_event`;
  - `employee_submit_task`;
  - `manager_review_task`;
  - `end_event`;
  - `flow_start_to_employee`;
  - `flow_employee_to_manager`;
  - `flow_manager_to_end`.

Process-definition key dùng kebab-case; BPMN element ID dùng snake_case.

### Task assignment

- Cả hai task dùng Candidate User `demo` để có thể thực hành Claim.
- Không đặt Assignee cố định trong bài chính vì task đã có assignee sẽ không còn
  đúng trải nghiệm Claim ban đầu.
- Candidate Group được học về khái niệm; việc tạo group mới trong Admin là bài
  tùy chọn, không phải điều kiện hoàn thành Day 2.

### Variables

| Variable | Type | Tạo ở đâu | Phạm vi mong đợi |
|---|---|---|---|
| `employeeName` | String | Form “Nhân viên gửi đơn” | Process variable |
| `numberOfDays` | Long | Form “Nhân viên gửi đơn” | Process variable |
| `reason` | String | Form “Nhân viên gửi đơn” | Process variable |
| `approved` | Boolean | Form “Quản lý xét duyệt” | Process variable |
| `reviewNote` | String | REST task local, tùy chọn | Task-local variable |

### Business keys và test data

| Business key | employeeName | numberOfDays | reason | approved |
|---|---|---:|---|---|
| `LEAVE-20260720-001` | Nguyễn An | 1 | Khám bệnh | true |
| `LEAVE-20260720-002` | Trần Bình | 3 | Việc gia đình | false |
| `LEAVE-20260720-003` | Lê Chi | 5 | Du lịch | true |

Day 2 không rẽ nhánh theo `approved`; cả ba instance đều đi tới End.

## Milestone 1 — Hiểu khái niệm và dựng BPMN skeleton

### Thời lượng

55 phút.

### Outcome

Có BPMN Platform 7 với hai User Task, ID ổn định và chưa cần form.

### Các bước

1. Tạo BPMN Diagram mới trong Camunda Modeler.

2. Xác nhận execution platform là Camunda Platform 7. Nếu chỉ chọn được version
   7.15, vẫn dùng 7.15 metadata nhưng chỉ dùng tính năng cơ bản đã có trên 7.13.

3. Vẽ:

   ```text
   Start Event
   → User Task: Nhân viên gửi đơn
   → User Task: Quản lý xét duyệt
   → End Event
   ```

4. Đặt Process ID, Process Name và bật Executable theo mục Decisions.

5. Đổi toàn bộ element ID và Sequence Flow ID sang các giá trị snake_case đã
   định nghĩa.

6. Đặt Candidate Users là `demo` cho cả hai User Task.

7. Lưu file:

   ```text
   D:\AI Vin Thực Chiến\Side Project\camundai-instruction\camunda\day-02\leave-request.bpmn
   ```

### Acceptance criteria

- [ ] Đúng một Start Event, hai User Task và một End Event.
- [ ] Đúng ba Sequence Flow, không có Gateway.
- [ ] Process ID là `day-02-leave-request`.
- [ ] Process Name là `Day 2 - Leave Request`.
- [ ] `isExecutable=true`.
- [ ] Hai task có Candidate User `demo`.
- [ ] Element ID ổn định, không giữ ID ngẫu nhiên của Modeler.
- [ ] File mở lại trong Modeler không có lỗi.

### Proof

- `camunda/day-02/leave-request.bpmn`.
- `docs/reports/proofs/day-02/01-modeler-leave-request.png`.

## Milestone 2 — Cấu hình Generated Task Forms

### Thời lượng

65 phút.

### Outcome

Tasklist có form nhập dữ liệu nhân viên và form xét duyệt của quản lý.

### Form “Nhân viên gửi đơn”

Trong Properties Panel của `employee_submit_task`, mở Forms/Form Fields và thêm:

| ID | Label | Type | Validation |
|---|---|---|---|
| `employeeName` | Họ và tên | String | required |
| `numberOfDays` | Số ngày nghỉ | Long | required, min 1, max 30 nếu Modeler hỗ trợ |
| `reason` | Lý do | String | required |

Không đặt Form Key nếu đang dùng Generated Task Form từ Form Fields.

### Form “Quản lý xét duyệt”

Trong `manager_review_task`, thêm:

| ID | Label | Type | Validation |
|---|---|---|---|
| `employeeName` | Nhân viên | String | readonly nếu Modeler hỗ trợ |
| `numberOfDays` | Số ngày nghỉ | Long | readonly nếu Modeler hỗ trợ |
| `reason` | Lý do | String | readonly nếu Modeler hỗ trợ |
| `approved` | Đồng ý phê duyệt | Boolean | required |

Nếu Modeler 5.49 không cung cấp validator `readonly`, giữ ba trường hiện hữu và
không thay đổi giá trị khi review; đồng thời kiểm tra biến trong Cockpit.

### Acceptance criteria

- [ ] Form nhân viên có đúng ba field ID và type.
- [ ] Form quản lý đọc được ba biến đã tạo trước đó.
- [ ] Form quản lý tạo Boolean `approved`.
- [ ] Không có field ID viết hoa hoặc chứa khoảng trắng.
- [ ] Không dùng Camunda 8 Form schema.
- [ ] BPMN vẫn mở được sau khi lưu.

### Validation tại chỗ

Mở XML tab hoặc text editor và xác nhận có `camunda:formData` cùng các
`camunda:formField` tương ứng. Không chỉnh XML nếu chưa hiểu reference.

### Proof

- Ảnh Properties Panel của hai form.
- File BPMN sau khi lưu.

## Milestone 3 — Deploy và tạo ba instance có business key

### Thời lượng

45 phút.

### Outcome

Definition được deploy và có ba instance đang chờ tại task nhân viên.

### Các bước

1. Deploy `leave-request.bpmn` qua Modeler tới:

   ```text
   http://localhost:8080/engine-rest
   ```

2. Deployment name:

   ```text
   day-02-leave-request
   ```

3. Xác nhận definition trong Cockpit.

4. Trong PowerShell, tạo ba instance có business key. Thực hiện từng payload
   riêng để dễ chụp proof và phát hiện lỗi:

   ```powershell
   $body = @{
       businessKey = "LEAVE-20260720-001"
   } | ConvertTo-Json

   Invoke-RestMethod `
       -Method Post `
       -Uri "http://localhost:8080/engine-rest/process-definition/key/day-02-leave-request/start" `
       -ContentType "application/json" `
       -Body $body
   ```

5. Lặp lại với `LEAVE-20260720-002` và `LEAVE-20260720-003`.

6. Không truyền form variables tại bước start. Các biến sẽ được tạo khi hoàn
   thành task “Nhân viên gửi đơn”.

7. Xác minh số instance active:

   ```powershell
   Invoke-RestMethod "http://localhost:8080/engine-rest/process-instance/count?processDefinitionKey=day-02-leave-request"
   ```

### Acceptance criteria

- [ ] Deploy thành công.
- [ ] Cockpit hiển thị definition `day-02-leave-request`.
- [ ] Ba business key là duy nhất và đúng bảng test data.
- [ ] Có đúng ba active instance trước khi xử lý task.
- [ ] Tasklist hiển thị ba task “Nhân viên gửi đơn”.

### Proof

- `02-deployment-success.png`.
- `03-three-business-keys.png` hoặc REST response tương đương.

## Milestone 4 — Claim, nhập form và complete sáu User Task

### Thời lượng

80 phút.

### Outcome

Ba instance đi qua cả hai User Task với bốn process variables đúng type/value.

### Giai đoạn nhân viên

Với từng business key:

1. Mở task “Nhân viên gửi đơn”.
2. Claim bằng user `demo`.
3. Nhập đúng dòng dữ liệu trong bảng test data, trừ `approved`.
4. Chụp một ảnh form đầy đủ cho instance đầu tiên; hai instance sau chỉ cần ảnh
   tổng hợp hoặc REST proof.
5. Complete task.

Sau khi hoàn thành cả ba, Tasklist phải có ba task “Quản lý xét duyệt”.

### Giai đoạn quản lý

Với từng business key:

1. Mở task “Quản lý xét duyệt”.
2. Kiểm tra `employeeName`, `numberOfDays`, `reason` có giữ đúng giá trị.
3. Claim bằng user `demo`.
4. Đặt `approved` theo bảng test data.
5. Complete task.

### Vòng đời task cần ghi nhớ

```text
Created
→ Candidate task
→ Claimed/Assigned
→ Completed
→ Removed from runtime task list
```

### Acceptance criteria

- [ ] Claim và Complete đủ ba task nhân viên.
- [ ] Claim và Complete đủ ba task quản lý.
- [ ] Mỗi manager task nhìn thấy dữ liệu từ employee task.
- [ ] Có cả giá trị `approved=true` và `approved=false` trong ba case.
- [ ] Không sửa business key giữa chừng.
- [ ] Sau khi complete, không còn runtime task của process Day 2.

### Proof

- `04-employee-form-instance-001.png`.
- `05-manager-form-variables.png`.
- `06-tasklist-claimed.png`.

## Milestone 5 — Kiểm tra variables, scope và history

### Thời lượng

45 phút.

### Outcome

Xác minh ba instance finished và hiểu sự khác nhau giữa process variable với
task-local variable.

### Kiểm tra bằng Cockpit

1. Khi manager task của instance đầu tiên còn active, mở instance trong Cockpit.
2. Kiểm tra Variables có:

   ```text
   employeeName
   numberOfDays
   reason
   approved
   ```

3. Chụp ảnh variables, tránh chụp cookie hoặc credential.

### Kiểm tra bằng REST sau khi complete

```powershell
Invoke-RestMethod `
    "http://localhost:8080/engine-rest/history/process-instance/count?processDefinitionKey=day-02-leave-request&finished=true"

Invoke-RestMethod `
    "http://localhost:8080/engine-rest/task/count?processDefinitionKey=day-02-leave-request"

Invoke-RestMethod `
    "http://localhost:8080/engine-rest/history/variable-instance?processInstanceIdIn=<PROCESS_INSTANCE_ID>"
```

Kết quả cuối tối thiểu:

```text
FinishedInstances >= 3
RuntimeTasks = 0
```

Nếu process đã được chạy nhiều lần do thử lại, finished count có thể lớn hơn 3;
business key và history variables mới là proof phân biệt ba case bắt buộc.

### Bài tùy chọn: task-local variable

Chỉ thực hiện khi một manager task còn active:

1. Lấy task ID theo business key.
2. Tạo biến local `reviewNote` qua endpoint:

   ```text
   PUT /engine-rest/task/{taskId}/localVariables/reviewNote
   ```

3. Quan sát biến local thuộc task, trong khi bốn biến bắt buộc thuộc process
   instance.

Không giữ bài tùy chọn này nếu nó làm chậm mục tiêu hoàn thành ba instance.

### Acceptance criteria

- [ ] Cockpit hoặc REST hiển thị đúng bốn process variables.
- [ ] `numberOfDays` là kiểu số, không phải String.
- [ ] `approved` là Boolean.
- [ ] Có ít nhất ba finished instance thuộc đúng process key.
- [ ] Runtime task count bằng 0.
- [ ] Người học giải thích được process variable và task-local variable.

### Proof

- `07-cockpit-variables.png`.
- `08-rest-final-state.png`.
- REST history variables của ít nhất một instance.

## Milestone 6 — Đóng gói proof và tự giải thích

### Thời lượng

30 phút.

### Câu hỏi tự kiểm tra

Trả lời ngắn bằng lời của bạn:

1. Process variable tồn tại ở scope nào?
2. Task-local variable khác process variable ra sao?
3. Business key khác process instance ID ở điểm nào?
4. Assignee khác Candidate User và Candidate Group ra sao?
5. Claim thay đổi trạng thái/ownership của task như thế nào?
6. Complete task làm engine thực hiện hành động gì?
7. Vì sao `numberOfDays` nên là Long thay vì String?
8. Vì sao `approved` chưa làm process rẽ nhánh trong Day 2?

### Gửi cho Codex

- File `camunda/day-02/leave-request.bpmn`.
- Ảnh proof theo danh sách.
- Ba business key và ba bộ dữ liệu đã dùng.
- REST final state.
- Thời gian thực tế.
- Câu trả lời tám câu hỏi.
- Blocker hoặc lỗi đã gặp.

### Acceptance criteria

- [ ] Tối thiểu 7/8 câu trả lời đúng ý chính.
- [ ] Proof không lộ password hoặc dữ liệu riêng tư thật.
- [ ] File BPMN trong repo khớp phiên bản đã deploy cuối cùng.

## Checklist Day 2 và proof tương ứng

| ID | TODO | Trạng thái | Proof chấp nhận |
|---|---|---|---|
| D2-01 | Tạo `employeeName` | DONE | Form field + REST history variable |
| D2-02 | Tạo `numberOfDays` | DONE | Form field type Long + REST history value |
| D2-03 | Tạo `reason` | DONE | Form field + REST history variable |
| D2-04 | Tạo `approved` | DONE | Form field Boolean + REST history value |
| D2-05 | Gán task cho user/group | DONE | BPMN candidate user `demo` |
| D2-06 | Claim và complete task | DONE | Ba instance đã đi qua hai User Task và có history |
| D2-07 | Kiểm tra variables trong Cockpit | DONE | REST history proof xác minh đủ bốn biến |
| D2-08 | Tạo ít nhất ba instance khác dữ liệu | DONE | Ba business key và ba bộ history variables |

## Definition of Done

Day 2 chỉ được đánh dấu `DONE` khi:

- [x] Gate Day 1 có ghi chú backlog rõ ràng trong `docs/reports/day-01-report.md`.
- [x] D2-01 đến D2-08 đều có proof.
- [x] `camunda/day-02/leave-request.bpmn` tồn tại và mở được trong Modeler.
- [x] BPMN cuối cùng đã deploy thành công lên engine 7.13.
- [x] Ba case dữ liệu khác nhau có business key rõ ràng.
- [x] Có ít nhất ba finished instance.
- [x] Không còn runtime task của process Day 2.
- [x] Bốn variables có đúng type và value.
- [x] Codex đã review proof và lưu `docs/reports/day-02-report.md`.

## Proof naming

```text
docs/reports/proofs/day-02/
├── 01-modeler-leave-request.png
├── 02-deployment-success.png
├── 03-three-business-keys.png
├── 04-employee-form-instance-001.png
├── 05-manager-form-variables.png
├── 06-tasklist-claimed.png
├── 07-cockpit-variables.png
└── 08-rest-final-state.png
```

Không bắt buộc đủ tám ảnh nếu một ảnh rõ ràng chứng minh nhiều TODO, nhưng bốn
nhóm bằng chứng BPMN, form/task, variables và ba finished instances đều phải có.

## Fast-track checkpoints trong hôm nay

Để giảm token và không phải gửi ảnh sau từng thao tác, chỉ cần quay lại ChatGPT
ở ba checkpoint:

### Checkpoint A — sau Milestone 2

Gửi BPMN và một ảnh Modeler/Form Fields. Codex kiểm tra cấu trúc trước deploy.

### Checkpoint B — sau Milestone 4

Gửi ảnh employee form, manager form và mô tả ba business key.

### Checkpoint C — sau Milestone 5

Gửi Cockpit Variables và REST final state. Codex chốt tracker/report.

## Troubleshooting order

```text
1. Day 1 gate
→ 2. Camunda startup
→ 3. BPMN XML/platform
→ 4. Generated Form fields
→ 5. Deployment
→ 6. Candidate/Tasklist filter
→ 7. Variable types/values
→ 8. History count
```

### Form không hiện

- Kiểm tra đang dùng Form Fields/Generated Task Form, không đặt nhầm Form Key.
- Kiểm tra task đã được deploy từ phiên bản BPMN mới nhất.
- Kiểm tra XML có `camunda:formData` và `camunda:formField`.
- Nếu vừa sửa BPMN, deploy lại và start instance mới; instance cũ vẫn chạy theo
  process definition version cũ.

### Task không xuất hiện trong Tasklist

- Refresh filter.
- Kiểm tra task có Candidate User `demo`.
- Kiểm tra token trong Cockpit.
- Kiểm tra ba instance có đúng process definition key.

### Variable sai type

- `numberOfDays` phải dùng Long.
- `approved` phải dùng Boolean.
- Không nhập chuỗi `"true"` hoặc `"false"` nếu form yêu cầu Boolean.
- Kiểm tra type trong Cockpit/REST, không chỉ nhìn giá trị hiển thị.

### Finished count không bằng 3

- Kiểm tra còn task nhân viên hoặc manager chưa complete.
- Query runtime task theo process key.
- Dùng business key để tìm case bị thiếu.
- Nếu count lớn hơn 3 do chạy thử, xác minh đúng ba business key bắt buộc thay vì
  xóa history.

## Risks

- Làm Day 1 và Day 2 cùng ngày dễ dẫn tới bỏ proof hoặc nhầm process version.
- Deploy lại cùng process key tạo version mới; instance cũ không tự chuyển sang
  version mới.
- Generated Task Form khác Camunda 8 Form; chọn nhầm platform sẽ làm bài lệch.
- Một user `demo` đóng cả vai nhân viên và quản lý chỉ nhằm học kỹ thuật; đây
  không phải mô hình phân quyền production.
- Không có Gateway nên `approved=false` vẫn đi tới End; đây là hành vi có chủ ý
  của Day 2.

## Progress

| Milestone | Trạng thái | Proof | Ghi chú |
|---|---|---|---|
| Gate 0 — đóng Day 1 | SKIPPED | Backlog được ghi trong báo cáo Day 1 | Không chặn việc xác minh độc lập Day 2 |
| 1. BPMN skeleton | DONE | `camunda/day-02/leave-request.bpmn` | XML và ID/reference hợp lệ |
| 2. Generated Forms | DONE | `01-modeler-generated-form.png` + BPMN XML | Có 7 form field đúng scope |
| 3. Deploy và start ba instance | DONE | `02-cockpit-deployment.png` + REST history | Definition version 1 và ba business key |
| 4. Xử lý sáu User Task | DONE | `03-rest-history-variables.png` | Ba instance có đủ dữ liệu sau hai task |
| 5. Variables và history | DONE | `03-rest-history-variables.png` | String, Long và Boolean đúng type |
| 6. Proof và tự giải thích | DONE | `docs/reports/day-02-report.md` | Có kiến thức, lỗi encoding và kế hoạch Day 3 |

## Final validation

1. XML parse thành công, không có DTD/entity.
2. Process ID đúng kebab-case và element ID đúng snake_case.
3. Không có duplicate ID hoặc reference hỏng.
4. Có đúng hai User Task và ba Sequence Flow, không có Gateway.
5. Bốn form field có đúng ID/type.
6. Deploy BPMN cuối cùng thành công trên Camunda Run 7.13.
7. Ba business key có history riêng và dữ liệu khác nhau.
8. Finished instance count tối thiểu 3; runtime task count bằng 0.
9. Git diff không có credential, log runtime hoặc file tạm.

## Documentation updates sau khi hoàn thành

Sau khi nhận đủ proof, Codex sẽ:

1. Cập nhật D2-01 đến D2-08 dựa trên bằng chứng.
2. Cập nhật bảng Progress.
3. Tạo `docs/reports/day-02-report.md` ngắn gọn.
4. Nhúng ảnh proof bằng đường dẫn tương đối.
5. Ghi rõ kiến thức đã học, proof, blocker và bước chuyển sang Day 3.
6. Chỉ commit/push khi người học yêu cầu.
