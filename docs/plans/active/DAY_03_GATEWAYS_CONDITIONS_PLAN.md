# Day 3 Execution Plan — Gateway và điều kiện nghiệp vụ

## Trạng thái

- Ngày thực hiện: sau khi Day 2 đã được xác minh.
- Trạng thái: `TODO`.
- Môi trường: Camunda Run 7.13, Camunda Modeler 5.49, JDK 11.
- Thời gian thực hành: khoảng 6 giờ.
- Thời gian nghỉ: 3 lần, mỗi lần 10 phút.
- Tổng thời gian dự kiến: khoảng 6 giờ 30 phút.
- Quy tắc: không đánh dấu `DONE` nếu chưa có BPMN, hai test route và proof.

## Goal

Mở rộng quy trình xin nghỉ phép của Day 2 bằng Exclusive Gateway để Camunda tự
chọn cấp phê duyệt dựa trên số ngày nghỉ:

```text
Start
  → Nhân viên gửi đơn
  → Số ngày nghỉ > 3?
      ├─ Có      → Trưởng phòng duyệt
      └─ Default → Quản lý duyệt
  → End
```

Cuối Day 3, bạn phải giải thích và chứng minh được:

- Exclusive Gateway chỉ chọn một nhánh;
- Conditional Sequence Flow dùng JUEL trong BPMN Camunda 7;
- Default Flow được dùng khi không có condition nào đúng;
- `numberOfDays=2` và `numberOfDays=5` đi tới hai User Task khác nhau;
- process kết thúc bình thường ở cả hai nhánh.

## Liên hệ với dự án OCR cuối khóa

Day 3 là phiên bản đơn giản của quyết định sẽ dùng trong dự án OCR:

```text
Day 3: numberOfDays > 3
Capstone: confidence >= threshold
```

Sau này Gateway có thể chọn `AUTO_CONTINUE`, `MANUAL_REVIEW` hoặc
`REQUEST_REUPLOAD`. Vì vậy cần hiểu đúng variable type, condition và default
flow trước khi tích hợp Python OCR Worker.

## In scope

- Kế thừa Generated Task Form và variables của Day 2.
- Một Exclusive Gateway dựa trên `numberOfDays`.
- Một Conditional Sequence Flow dùng `${numberOfDays > 3}`.
- Một Default Flow đi tới quản lý.
- Hai User Task phê duyệt khác nhau.
- Test bắt buộc với `numberOfDays=2` và `numberOfDays=5`.
- Quan sát route bằng Tasklist, Cockpit và REST history.

## Out of scope

- Không sửa đè BPMN Day 2.
- Không dùng `approved` để tạo Gateway thứ hai.
- Không thêm Parallel Gateway vào process chính.
- Không thêm Timer, Message, DMN, Java Delegate hoặc External Task Worker.
- Không sửa ứng dụng FastAPI của Camunda Quest Academy.
- Không dùng FEEL cho Sequence Flow của bài này.
- Không xóa deployment hoặc history cũ để làm đẹp số liệu.

## Quyết định kỹ thuật

### File và process identity

| Thuộc tính | Giá trị |
|---|---|
| File | `camunda/day-03/leave-request-routing.bpmn` |
| Process ID | `day-03-leave-request-routing` |
| Process Name | `Day 3 - Leave Request Routing` |
| Executable | `true` |
| Candidate User | `demo` |

Không dùng lại process key Day 2. Process key riêng giúp Cockpit, REST history
và proof không bị trộn với các instance đã chạy trước đó.

### Stable BPMN IDs

| Element | ID |
|---|---|
| Start Event | `start_event` |
| Nhân viên gửi đơn | `employee_submit_task` |
| Exclusive Gateway | `leave_days_gateway` |
| Quản lý duyệt | `manager_review_task` |
| Trưởng phòng duyệt | `department_head_review_task` |
| End Event | `end_event` |
| Start → Nhân viên | `flow_start_to_employee` |
| Nhân viên → Gateway | `flow_employee_to_gateway` |
| Gateway → Trưởng phòng | `flow_gateway_to_department_head` |
| Gateway → Quản lý | `flow_gateway_to_manager` |
| Quản lý → End | `flow_manager_to_end` |
| Trưởng phòng → End | `flow_department_head_to_end` |

### Gateway rule

| Flow | Loại | Cấu hình |
|---|---|---|
| `flow_gateway_to_department_head` | Conditional | `${numberOfDays > 3}` |
| `flow_gateway_to_manager` | Default | Không có condition |

Chỉ đặt condition cho nhánh Trưởng phòng. Nhánh Quản lý phải được đánh dấu là
Default Flow và không chứa condition expression.

### JUEL và FEEL

- Sequence Flow của BPMN Camunda 7 trong bài này dùng Java Unified Expression
  Language: `${numberOfDays > 3}`.
- Không nhập `numberOfDays > 3` mà thiếu `${...}`.
- Không dùng một dấu bằng như `${numberOfDays = 3}`.
- FEEL sẽ được học trong DMN ở Day 11; không trộn FEEL vào bài Gateway này.

Camunda Quick Start chính thức cũng cấu hình Sequence Flow bằng Condition Type
`Expression` và biểu thức `${...}`:

- [Camunda 7 — Add Gateways to the Process](https://docs.camunda.org/get-started/quick-start/gateway/)

## Gate 0 — Chuẩn bị và bảo toàn Day 2

### Thời lượng

25 phút.

### Việc phải làm

1. Xác nhận các file Day 2 còn nguyên:

   ```text
   camunda/day-02/leave-request.bpmn
   docs/reports/day-02-report.md
   docs/reports/proofs/day-02/
   ```

2. Khởi động Camunda Run bên ngoài ChatGPT nếu engine chưa chạy:

   ```powershell
   Set-Location 'C:\Camunda\camunda-bpm-run-7.13.0'
   .\start.bat
   ```

3. Mở terminal PowerShell khác và kiểm tra REST:

   ```powershell
   $camundaRest = 'http://localhost:8080/engine-rest'
   Invoke-RestMethod "$camundaRest/version"
   ```

4. Tạo các folder đầu ra nếu chưa có:

   ```text
   camunda/day-03/
   docs/day-03/
   docs/reports/proofs/day-03/
   ```

5. Mở `camunda/day-02/leave-request.bpmn` trong Modeler và dùng **Save As**:

   ```text
   camunda/day-03/leave-request-routing.bpmn
   ```

6. Không tiếp tục nếu file Day 2 bị thay đổi ngoài ý muốn.

### Acceptance criteria

- [ ] REST `/version` trả kết quả.
- [ ] Day 2 vẫn giữ nguyên.
- [ ] Có bản sao Day 3 ở đúng folder.

## Milestone 1 — Hiểu Exclusive và Parallel Gateway

### Thời lượng

45 phút.

### Kiến thức cần nắm

#### Exclusive Gateway — XOR

- Chọn đúng một outgoing Sequence Flow.
- Engine đánh giá các condition theo thứ tự trong BPMN XML.
- Flow đầu tiên có condition đúng được chọn.
- Nếu không condition nào đúng, engine lấy Default Flow.
- Nếu không condition nào đúng và không có Default Flow, process có thể lỗi tại
  Gateway.

#### Parallel Gateway — AND

- Không đánh giá condition để chọn một nhánh.
- Khi split, nó tạo token cho mọi outgoing flow.
- Khi join, nó chờ token từ các incoming flow cần thiết.

#### Cảnh báo deadlock

Không đặt Parallel Gateway để join hai nhánh sau Exclusive Gateway trong bài
này. XOR chỉ chạy một nhánh, nhưng Parallel Join có thể chờ token từ cả hai
nhánh và không bao giờ tiếp tục. Hai User Task có thể nối trực tiếp vào cùng một
End Event vì mỗi instance chỉ tạo một token sau XOR split.

### Câu hỏi tự kiểm tra

1. Vì sao bài toán chọn một cấp phê duyệt dùng Exclusive Gateway?
2. Nếu dùng Parallel Gateway ở vị trí split, điều gì sẽ xảy ra?
3. Default Flow có được đặt condition không?
4. Vì sao điều kiện của hai nhánh không nên chồng lấn?

### Acceptance criteria

- [ ] Giải thích được XOR chọn một nhánh.
- [ ] Giải thích được Parallel split chạy mọi nhánh.
- [ ] Giải thích được nguy cơ XOR split → Parallel join.

## Milestone 2 — Dựng BPMN Day 3

### Thời lượng

70 phút.

### Các bước trong Modeler

1. Đổi Process ID thành:

   ```text
   day-03-leave-request-routing
   ```

2. Đổi Process Name thành:

   ```text
   Day 3 - Leave Request Routing
   ```

3. Giữ `isExecutable=true`.

4. Giữ User Task `employee_submit_task` và ba form field:

   | Field ID | Type | Validation |
   |---|---|---|
   | `employeeName` | String | required |
   | `numberOfDays` | Long | required |
   | `reason` | String | required |

5. Xóa Sequence Flow trực tiếp từ `employee_submit_task` sang
   `manager_review_task` trong bản Day 3.

6. Thêm Exclusive Gateway sau task nhân viên:

   ```text
   ID: leave_days_gateway
   Name: Số ngày nghỉ > 3?
   ```

7. Nối `employee_submit_task` tới Gateway và đặt ID:

   ```text
   flow_employee_to_gateway
   ```

8. Giữ task Quản lý và chuẩn hóa:

   ```text
   ID: manager_review_task
   Name: Quản lý duyệt
   Candidate Users: demo
   ```

9. Nhân bản task Quản lý để tạo task Trưởng phòng:

   ```text
   ID: department_head_review_task
   Name: Trưởng phòng duyệt
   Candidate Users: demo
   ```

10. Cả hai task review dùng cùng các process variable:

    | Field ID | Type | Vai trò |
    |---|---|---|
    | `employeeName` | String | Hiển thị dữ liệu nhân viên |
    | `numberOfDays` | Long | Hiển thị số ngày nghỉ |
    | `reason` | String | Hiển thị lý do |
    | `approved` | Boolean | Ghi nhận quyết định, chưa dùng để rẽ nhánh |

11. Nối Gateway tới hai task và đặt đúng flow ID trong bảng quyết định kỹ
    thuật.

12. Nối cả hai task review trực tiếp tới cùng `end_event`.

13. Đổi toàn bộ BPMN element ID và Sequence Flow ID sang các giá trị đã định
    nghĩa. Không cần sửa ID của phần đồ họa `BPMNShape`/`BPMNEdge` nếu Modeler
    tự sinh.

### Cấu trúc mong đợi

- 1 Start Event.
- 3 User Task.
- 1 Exclusive Gateway.
- 1 End Event.
- 6 Sequence Flow.
- Không có Parallel Gateway.

### Acceptance criteria

- [ ] Process key mới, không dùng key Day 2.
- [ ] Diagram đúng cấu trúc mong đợi.
- [ ] Ba User Task có Candidate User `demo`.
- [ ] `numberOfDays` vẫn là Long.
- [ ] Cả hai review task có Boolean `approved`.
- [ ] File mở lại trong Modeler không báo lỗi.

### Proof

```text
docs/reports/proofs/day-03/01-modeler-gateway-overview.png
```

Ảnh cần thấy toàn bộ diagram và Properties Panel có Process ID.

## Milestone 3 — Cấu hình condition và default flow

### Thời lượng

50 phút.

### Nhánh Trưởng phòng

1. Chọn Sequence Flow từ Gateway tới Trưởng phòng.
2. Đặt Name:

   ```text
   Trên 3 ngày
   ```

3. Trong Properties Panel:

   ```text
   Condition Type: Expression
   Expression: ${numberOfDays > 3}
   ```

4. Không nhập dấu ngoặc kép quanh biểu thức.

### Nhánh Quản lý

1. Chọn Sequence Flow từ Gateway tới Quản lý.
2. Đặt Name:

   ```text
   Tối đa 3 ngày
   ```

3. Đánh dấu flow này là Default Flow trong Modeler.
4. Không đặt expression `${numberOfDays <= 3}` cho default flow.

### Kiểm tra bằng XML tab

Chỉ đọc để xác minh, không cần gõ XML thủ công. Kết quả phải tương đương:

```xml
<bpmn:exclusiveGateway
  id="leave_days_gateway"
  default="flow_gateway_to_manager" />

<bpmn:sequenceFlow
  id="flow_gateway_to_department_head"
  sourceRef="leave_days_gateway"
  targetRef="department_head_review_task">
  <bpmn:conditionExpression xsi:type="bpmn:tFormalExpression">${numberOfDays &gt; 3}</bpmn:conditionExpression>
</bpmn:sequenceFlow>

<bpmn:sequenceFlow
  id="flow_gateway_to_manager"
  sourceRef="leave_days_gateway"
  targetRef="manager_review_task" />
```

Modeler có thể trình bày namespace hoặc xuống dòng khác; các ID, default
attribute và nội dung condition mới là phần cần đối chiếu.

### Acceptance criteria

- [ ] Flow Trưởng phòng có đúng một condition.
- [ ] Biểu thức là `${numberOfDays > 3}`.
- [ ] Flow Quản lý là Default Flow.
- [ ] Default Flow không có condition expression.
- [ ] Gateway chỉ có hai outgoing flow.

### Proof

```text
docs/reports/proofs/day-03/02-high-days-condition.png
docs/reports/proofs/day-03/03-manager-default-flow.png
```

## Milestone 4 — Deploy và chạy hai test bắt buộc

### Thời lượng

90 phút.

### Deploy

1. Lưu BPMN.
2. Deploy từ Modeler tới:

   ```text
   http://localhost:8080/engine-rest
   ```

3. Deployment name:

   ```text
   day-03-leave-request-routing
   ```

4. Mở Cockpit và xác nhận Definition Name/Key đúng Day 3.
5. Nếu deploy lại sau khi sửa, start instance mới để chạy definition version
   mới; instance đã start trước đó không tự đổi version.

### Chuẩn bị PowerShell

```powershell
$camundaRest = 'http://localhost:8080/engine-rest'
```

### TC-D3-01 — Hai ngày, đi tới Quản lý

1. Start process:

   ```powershell
   $lowBody = @{
       businessKey = 'LEAVE-D3-LOW-001'
   } | ConvertTo-Json

   $lowInstance = Invoke-RestMethod `
       -Method Post `
       -Uri "$camundaRest/process-definition/key/day-03-leave-request-routing/start" `
       -ContentType 'application/json' `
       -Body $lowBody

   $lowInstance.id
   ```

2. Trong Tasklist, mở task **Nhân viên gửi đơn** của business key
   `LEAVE-D3-LOW-001`.
3. Claim bằng `demo`.
4. Nhập:

   | Field | Value |
   |---|---|
   | `employeeName` | Nguyễn An |
   | `numberOfDays` | 2 |
   | `reason` | Khám bệnh |

5. Complete task nhân viên.
6. Query task hiện tại:

   ```powershell
   $lowTask = Invoke-RestMethod `
       "$camundaRest/task?processInstanceId=$($lowInstance.id)"

   $lowTask | Select-Object id, name, taskDefinitionKey, assignee
   ```

7. Kỳ vọng:

   ```text
   name              = Quản lý duyệt
   taskDefinitionKey = manager_review_task
   ```

8. Chụp proof, sau đó Claim, đặt `approved=true` và Complete task.

### TC-D3-02 — Năm ngày, đi tới Trưởng phòng

1. Start process:

   ```powershell
   $highBody = @{
       businessKey = 'LEAVE-D3-HIGH-001'
   } | ConvertTo-Json

   $highInstance = Invoke-RestMethod `
       -Method Post `
       -Uri "$camundaRest/process-definition/key/day-03-leave-request-routing/start" `
       -ContentType 'application/json' `
       -Body $highBody

   $highInstance.id
   ```

2. Trong Tasklist, Claim task nhân viên và nhập:

   | Field | Value |
   |---|---|
   | `employeeName` | Trần Bình |
   | `numberOfDays` | 5 |
   | `reason` | Việc gia đình |

3. Complete task nhân viên.
4. Query task hiện tại:

   ```powershell
   $highTask = Invoke-RestMethod `
       "$camundaRest/task?processInstanceId=$($highInstance.id)"

   $highTask | Select-Object id, name, taskDefinitionKey, assignee
   ```

5. Kỳ vọng:

   ```text
   name              = Trưởng phòng duyệt
   taskDefinitionKey = department_head_review_task
   ```

6. Chụp proof, sau đó Claim, đặt `approved=true` và Complete task.

### Test biên khuyến nghị

| ID | `numberOfDays` | Route mong đợi | Bắt buộc |
|---|---:|---|---|
| TC-D3-03 | 3 | `manager_review_task` | Khuyến nghị |
| TC-D3-04 | 4 | `department_head_review_task` | Khuyến nghị |

Hai test biên chứng minh toán tử `>` hoạt động đúng: 3 không lớn hơn 3, còn 4
lớn hơn 3.

### Acceptance criteria

- [ ] Definition Day 3 deploy thành công.
- [ ] `numberOfDays=2` đi tới Quản lý.
- [ ] `numberOfDays=5` đi tới Trưởng phòng.
- [ ] Không có instance nào tạo đồng thời cả hai review task.
- [ ] Hai instance bắt buộc đều đi tới End.

### Proof

```text
docs/reports/proofs/day-03/04-low-days-manager-route.png
docs/reports/proofs/day-03/05-high-days-department-head-route.png
```

Ảnh có thể là Tasklist hoặc PowerShell REST, nhưng phải nhìn rõ business key,
task name hoặc `taskDefinitionKey`.

## Milestone 5 — Xác minh route bằng history

### Thời lượng

45 phút.

### Low-days history

```powershell
$lowHistory = Invoke-RestMethod `
    "$camundaRest/history/activity-instance?processInstanceId=$($lowInstance.id)&activityType=userTask"

$lowHistory |
    Sort-Object startTime |
    Select-Object activityId, activityName, startTime, endTime |
    Format-Table -AutoSize
```

Kỳ vọng có:

```text
employee_submit_task
manager_review_task
```

Không được có `department_head_review_task`.

### High-days history

```powershell
$highHistory = Invoke-RestMethod `
    "$camundaRest/history/activity-instance?processInstanceId=$($highInstance.id)&activityType=userTask"

$highHistory |
    Sort-Object startTime |
    Select-Object activityId, activityName, startTime, endTime |
    Format-Table -AutoSize
```

Kỳ vọng có:

```text
employee_submit_task
department_head_review_task
```

Không được có `manager_review_task`.

### Finished count

```powershell
Invoke-RestMethod `
    "$camundaRest/history/process-instance/count?processDefinitionKey=day-03-leave-request-routing&finished=true"

Invoke-RestMethod `
    "$camundaRest/task/count?processDefinitionKey=day-03-leave-request-routing"
```

Kết quả tối thiểu:

```text
FinishedInstances >= 2
RuntimeTasks = 0
```

Nếu đã chạy test biên, finished count có thể lớn hơn 2. Không xóa history; dùng
business key để phân biệt test case.

REST Task Query hỗ trợ lọc theo process instance hoặc business key, phù hợp để
chứng minh task hiện tại của từng case:

- [Camunda 7 REST API — Task Query](https://docs.camunda.org/rest/camunda-bpm-platform/7.22/#tag/Task)

### Acceptance criteria

- [ ] History low-days chỉ có task nhân viên và task quản lý.
- [ ] History high-days chỉ có task nhân viên và task trưởng phòng.
- [ ] Có ít nhất hai finished instance.
- [ ] Runtime task count bằng 0 sau khi hoàn thành test.

### Proof

```text
docs/reports/proofs/day-03/06-rest-history-routes.png
```

## Milestone 6 — Đóng gói kiến thức và báo cáo

### Thời lượng

35 phút.

### File đầu ra

```text
camunda/day-03/leave-request-routing.bpmn
docs/day-03/data-dictionary.md
docs/day-03/test-cases.md
docs/reports/day-03-report.md
docs/reports/proofs/day-03/
```

### Nội dung `data-dictionary.md`

Tối thiểu ghi:

| Variable | Type | Tạo ở đâu | Dùng ở đâu |
|---|---|---|---|
| `employeeName` | String | Employee form | Hai review task |
| `numberOfDays` | Long | Employee form | Gateway + review task |
| `reason` | String | Employee form | Review task |
| `approved` | Boolean | Một review task | Lưu quyết định, chưa rẽ nhánh |

### Nội dung `test-cases.md`

Ghi business key, input, expected task, actual task và PASS/FAIL cho ít nhất
TC-D3-01 và TC-D3-02.

### Báo cáo mentor ngắn

`docs/reports/day-03-report.md` chỉ cần:

1. Trạng thái và process key.
2. Kiến thức đã nghiên cứu.
3. Hai route đã test.
4. Ảnh proof.
5. Lỗi đã gặp và cách xử lý.
6. Bước tiếp theo Day 4.

Không chép lại toàn bộ plan vào report.

### Tám câu hỏi tự giải thích

1. Exclusive Gateway khác Parallel Gateway thế nào?
2. Conditional Sequence Flow được đánh giá vào lúc nào?
3. Default Flow chạy trong trường hợp nào?
4. Vì sao `numberOfDays` phải là Long thay vì String?
5. Vì sao `numberOfDays=3` đi tới Quản lý?
6. Vì sao không cần Gateway merge trước End Event?
7. Điều gì xảy ra nếu không condition nào đúng và không có default?
8. JUEL của BPMN khác FEEL trong DMN ở điểm nào?

### Acceptance criteria

- [ ] Trả lời đúng ý chính ít nhất 7/8 câu.
- [ ] Report ngắn gọn và có proof thật.
- [ ] Proof không lộ password, cookie hoặc dữ liệu cá nhân thật.

## Checklist Day 3 và proof tương ứng

| ID | TODO | Trạng thái | Proof chấp nhận |
|---|---|---|---|
| D3-01 | Tạo Exclusive Gateway | DONE | BPMN/XML đã review |
| D3-02 | Viết condition từ `numberOfDays` | DONE | `${numberOfDays > 3}` trong BPMN |
| D3-03 | Cấu hình Default Flow | DONE | `flow_gateway_to_manager` là default |
| D3-04 | Test `numberOfDays=2` | DONE | REST proof: `manager_review_task` |
| D3-05 | Test `numberOfDays=5` | DONE | REST proof: `department_head_review_task` |
| D3-06 | Xác minh history từng route | DONE | `06-rest-history-routes.png` |

## Definition of Done

Day 3 chỉ được đánh dấu `DONE` khi:

- [x] Day 2 BPMN vẫn không bị sửa.
- [x] `camunda/day-03/leave-request-routing.bpmn` tồn tại.
- [x] Process ID là `day-03-leave-request-routing`.
- [x] Có đúng một Exclusive Gateway và không có Parallel Gateway.
- [x] Nhánh Trưởng phòng dùng `${numberOfDays > 3}`.
- [x] Nhánh Quản lý là Default Flow và không có condition.
- [x] Test 2 ngày đi tới `manager_review_task`.
- [x] Test 5 ngày đi tới `department_head_review_task`.
- [x] Hai instance bắt buộc đã kết thúc.
- [x] History chứng minh mỗi instance chỉ chạy một review task.
- [x] Có BPMN, test cases, data dictionary, proof và report.
- [x] Codex đã review bằng chứng ngày 21/07/2026.

## Checkpoint gửi Codex để tiết kiệm token

### Checkpoint A — sau Milestone 3

Gửi:

- `leave-request-routing.bpmn`;
- ảnh diagram;
- ảnh condition và default flow.

Codex sẽ kiểm tra cấu trúc trước khi bạn deploy.

### Checkpoint B — sau Milestone 4

Gửi:

- kết quả query task cho case 2 ngày;
- kết quả query task cho case 5 ngày.

### Checkpoint C — sau Milestone 5

Gửi:

- REST history của hai instance;
- finished count và runtime task count;
- các ảnh proof cuối.

Codex sẽ cập nhật tracker và viết report Day 3.

## Troubleshooting order

```text
1. Camunda Run
→ 2. BPMN version đã deploy
→ 3. Process key
→ 4. Variable name/type
→ 5. Gateway type
→ 6. Condition expression
→ 7. Default flow
→ 8. Tasklist filter
→ 9. History proof
```

### Gateway không tạo task tiếp theo

- Kiểm tra Cockpit có incident hay không.
- Kiểm tra biến là `numberOfDays`, không phải `numberOfDay`.
- Kiểm tra form field type là Long.
- Kiểm tra condition có đủ `${...}`.
- Kiểm tra Default Flow đã được cấu hình.

### Process đi sai nhánh

- Kiểm tra instance có chạy definition version mới nhất không.
- Kiểm tra giá trị thật trong Cockpit/REST, không chỉ giá trị đã nhập trên form.
- Kiểm tra toán tử là `>`; giá trị 3 phải đi default.
- Kiểm tra flow Trưởng phòng không bị đánh dấu default nhầm.

### Cả hai review task cùng xuất hiện

- Kiểm tra bạn có dùng nhầm Parallel Gateway hay không.
- Kiểm tra hai task có thuộc hai instance khác nhau hay không.
- Query theo `processInstanceId` thay vì xem toàn bộ Tasklist.

### Lỗi “no outgoing sequence flow”

- Không condition nào đúng và Gateway chưa có Default Flow.
- Hoặc default flow được vẽ nhưng chưa được đánh dấu là default trong
  Properties Panel.

### Tasklist vẫn hiển thị form cũ

- Bạn có thể đang xử lý instance được start trước lần deploy mới.
- Complete hoặc bỏ instance thử cũ, sau đó start instance mới từ definition
  version mới.

### PowerShell hiển thị sai tiếng Việt

Lỗi console encoding không thay đổi route hoặc variable type. Có thể dùng:

```powershell
chcp 65001
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
```

Khi chụp proof, ưu tiên `activityId`, `taskDefinitionKey`, Boolean và Long vì
đây là dữ liệu kỹ thuật không phụ thuộc việc console render dấu tiếng Việt.

## Final validation trước khi gửi proof

1. XML parse được và không có DTD/entity.
2. Process key dùng kebab-case.
3. BPMN element ID dùng snake_case.
4. Không có duplicate BPMN element ID hoặc reference hỏng.
5. Có 1 Start, 3 User Task, 1 Exclusive Gateway, 1 End và 6 Sequence Flow.
6. Gateway có đúng một conditional flow và một default flow.
7. `numberOfDays` là Long.
8. Hai test bắt buộc có business key khác nhau.
9. REST history chứng minh đúng route.
10. Git diff không có credential, log runtime, database hoặc file tạm.
