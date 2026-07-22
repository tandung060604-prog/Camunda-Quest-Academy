# Day 06 — Camunda 7 REST API Practice

## Mục tiêu

Điều khiển process `day-03-leave-request-routing` hoàn toàn qua REST API bằng PowerShell.

## Endpoint đã dùng

| Hành động | Method | Endpoint | Expected |
|---|---|---|---|
| Đọc version | GET | `/version` | 200 |
| Deploy BPMN | POST | `/deployment/create` | 200 |
| Đọc definition | GET | `/process-definition/key/{key}` | 200 |
| Start process | POST | `/process-definition/key/{key}/start` | 200 |
| Query task | GET | `/task?processInstanceId={id}` | 200 |
| Claim task | POST | `/task/{id}/claim` | 204 |
| Complete task | POST | `/task/{id}/complete` | 204 |
| Đọc variables history | GET | `/history/variable-instance` | 200 |
| Đọc activity history | GET | `/history/activity-instance` | 200 |
| Xóa runtime instance | DELETE | `/process-instance/{id}` | 204 |

## Kết quả chính

```text
Deployment: day-06-rest-deployment
Process version: 2
Business key chính: D6-REST-001
Route: employee_submit_task → leave_days_gateway → manager_review_task
History variables:
- employeeName = REST Learner (String)
- numberOfDays = 2 (Long)
- reason = REST practice (String)
- approved = True (Boolean)
```

## Safe delete

Instance thử nghiệm riêng:

```text
D6-DELETE-ONLY-001
```

Sau khi DELETE:

```text
RuntimeInstanceCount = 0
RuntimeTaskCount = 0
```

## Kiến thức chính

- PowerShell chỉ là HTTP client.
- Camunda typed variable gồm `value` và `type`.
- Business key là khóa nghiệp vụ; instance ID là định danh kỹ thuật.
- Runtime API dành cho dữ liệu đang chạy.
- History API dùng để audit và debug sau khi process kết thúc.
- Claim/Complete/Delete trả `204 No Content` là bình thường.
