# Day 3 — Test Cases

Process: `day-03-leave-request-routing`

| Test case | Business key | Process instance ID trong proof | Input `numberOfDays` | Expected task | Actual task | Result |
|---|---|---|---:|---|---|---|
| `TC-D3-01` | Không ghi nhận trong proof | `97c5582c-84ac-11f1-b631-2e6dc137b103` | 2 | `manager_review_task` | `manager_review_task` | PASS |
| `TC-D3-02` | Không ghi nhận trong proof | `e96a123c-84ac-11f1-b631-2e6dc137b103` | 5 | `department_head_review_task` | `department_head_review_task` | PASS |

## Tổng hợp runtime

- Finished process instances: `2`.
- Runtime tasks còn lại: `0`.
- Mỗi instance chỉ đi qua một review task.
- Bằng chứng: `docs/reports/proofs/day-03/06-rest-history-routes.png`.

Business key không xuất hiện trong ảnh proof đã cung cấp nên không được suy đoán hoặc tự tạo trong tài liệu này.
