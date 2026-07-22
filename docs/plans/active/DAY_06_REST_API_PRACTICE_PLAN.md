# Day 6 Execution Plan — Camunda 7 REST API

## Trạng thái và thời lượng

- Trạng thái: `DONE` — REST deployment, task lifecycle, typed variables,
  history và safe delete đã được thực hành, có report và 5 proof ảnh.
- Core practice: 2-3 giờ tập trung.
- Bản mở rộng: 5 giờ 50 phút thực hành và 3 × 10 phút nghỉ nếu thực hiện đầy
  đủ toàn bộ block, troubleshooting và notes.

## Goal

Điều khiển một process Camunda 7 hoàn toàn bằng PowerShell/curl: deploy, start,
query task, claim, complete, đọc variables/history và xóa đúng một instance thử
nghiệm.

## Đầu ra

```text
docs/day-06/rest-api-practice.md
docs/day-06/test-cases.md
docs/reports/proofs/day-06/
docs/reports/day-06-report.md
```

Không lưu password, cookie hoặc credential trong file. Chỉ dùng scalar REST
variables: String, Long, Boolean.

## Process dùng cho lab

Ưu tiên BPMN Day 3:

```text
Process key: day-03-leave-request-routing
```

Nếu Day 3 chưa deploy được, dùng process Day 2 và điều chỉnh expected task. Không
trộn hai process key trong cùng test case.

## Block 1 — REST fundamentals (40 phút)

Nắm:

- resource, method, path, query parameter, JSON body và HTTP status;
- runtime API khác history API;
- Camunda typed variable gồm `value` và `type`;
- business key là dữ liệu nghiệp vụ, instance ID là ID kỹ thuật;
- GET đọc, POST tạo/thực thi, DELETE là thao tác phá hủy.

Tham khảo:

- [Camunda 7 REST API](https://docs.camunda.org/manual/7.13/reference/rest/)
- [Deploy process quick start](https://docs.camunda.org/get-started/quick-start/deploy/)

## Block 2 — Preflight và deployment REST (55 phút)

```powershell
$camundaRest = 'http://localhost:8080/engine-rest'
Invoke-RestMethod "$camundaRest/version"
```

Windows có `curl.exe`; dùng nó cho multipart deployment:

```powershell
curl.exe -X POST `
  -F "deployment-name=day-06-rest-deployment" `
  -F "enable-duplicate-filtering=true" `
  -F "data=@camunda/day-03/leave-request-routing.bpmn" `
  "$camundaRest/deployment/create"
```

Sau đó query definition:

```powershell
Invoke-RestMethod `
  "$camundaRest/process-definition/key/day-03-leave-request-routing" |
  Select-Object id, key, name, version, deploymentId
```

Nếu dùng Windows PowerShell 5.1, không thay `curl.exe` bằng alias `curl` vì alias
có thể trỏ tới `Invoke-WebRequest`.

## Block 3 — Start, query, claim và complete (100 phút)

### Start instance

```powershell
$startBody = @{
    businessKey = 'D6-REST-001'
} | ConvertTo-Json

$instance = Invoke-RestMethod -Method Post `
    -Uri "$camundaRest/process-definition/key/day-03-leave-request-routing/start" `
    -ContentType 'application/json' -Body $startBody
```

### Query employee task

```powershell
$task = Invoke-RestMethod `
  "$camundaRest/task?processInstanceId=$($instance.id)"
$task | Select-Object id, name, taskDefinitionKey, assignee
```

### Claim

```powershell
$claimBody = @{ userId = 'demo' } | ConvertTo-Json
Invoke-RestMethod -Method Post `
  -Uri "$camundaRest/task/$($task.id)/claim" `
  -ContentType 'application/json' -Body $claimBody
```

### Complete với typed variables

```powershell
$completeBody = @{
    variables = @{
        employeeName = @{ value = 'REST Learner'; type = 'String' }
        numberOfDays = @{ value = 2; type = 'Long' }
        reason = @{ value = 'REST practice'; type = 'String' }
    }
} | ConvertTo-Json -Depth 5

Invoke-RestMethod -Method Post `
  -Uri "$camundaRest/task/$($task.id)/complete" `
  -ContentType 'application/json' -Body $completeBody
```

Query task tiếp theo và xác nhận route 2 ngày tới quản lý. Claim và complete với
Boolean `approved`.

## Block 4 — Variables, runtime và history (60 phút)

```powershell
Invoke-RestMethod "$camundaRest/process-instance/$($instance.id)/variables"

Invoke-RestMethod `
  "$camundaRest/history/variable-instance?processInstanceIdIn=$($instance.id)" |
  Select-Object name, type, value

Invoke-RestMethod `
  "$camundaRest/history/activity-instance?processInstanceId=$($instance.id)" |
  Select-Object activityId, activityName, activityType, startTime, endTime
```

Giải thích vì sao runtime variables không còn đọc được sau khi process kết thúc,
nhưng history variables vẫn tồn tại nếu history level cho phép.

## Block 5 — Delete đúng một test instance (45 phút)

Đây là thao tác phá hủy. Chỉ xóa instance mới tạo với business key riêng:

```text
D6-DELETE-ONLY-001
```

1. Start instance và lưu ID trả về vào `$deleteInstance`.
2. Query lại bằng đúng ID và business key.
3. Chỉ sau khi đối chiếu, chạy:

   ```powershell
   Invoke-RestMethod -Method Delete `
     -Uri "$camundaRest/process-instance/$($deleteInstance.id)"
   ```

4. Query runtime count phải về 0 cho đúng ID.
5. Không dùng wildcard, không xóa deployment, không xóa history hàng loạt.

## Block 6 — Collection và report (30 phút)

`rest-api-practice.md` phải lưu các request đã chạy dưới dạng template, không
lưu instance ID tạm hoặc credential. Ghi expected status:

| API | Method | Expected |
|---|---|---|
| `/version` | GET | 200 |
| `/deployment/create` | POST | 200 |
| `/process-definition/key/.../start` | POST | 200 |
| `/task?...` | GET | 200 |
| `/task/{id}/claim` | POST | 204 |
| `/task/{id}/complete` | POST | 204 |
| `/history/variable-instance` | GET | 200 |
| `/process-instance/{id}` | DELETE | 204 |

Proof:

```text
01-rest-deployment.png
02-start-and-task-query.png
03-claim-complete.png
04-history-variables.png
05-delete-test-instance.png
```

## Troubleshooting

- 404 definition: process key sai hoặc chưa deploy.
- 400 complete: JSON typed-variable schema sai.
- 500 expression: `numberOfDays` thiếu hoặc sai type.
- Claim 204 nhưng không có body là bình thường.
- Complete instance cũ: task ID đã hết hiệu lực.
- `curl` chạy khác mong đợi: dùng chính xác `curl.exe`.
- Không xóa được: kiểm tra instance đã kết thúc hay ID thuộc history thay vì
  runtime.

## Definition of Done

- [x] Deploy bằng REST.
- [x] Start bằng REST với business key.
- [x] Query, claim và complete đủ task.
- [x] Variables có đúng type.
- [x] Đọc được history sau khi kết thúc.
- [x] Xóa an toàn đúng một runtime test instance.
- [x] Có collection Markdown, test cases, proof và report.
