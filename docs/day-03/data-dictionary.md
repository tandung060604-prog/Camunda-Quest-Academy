# Day 3 — Data Dictionary

Process: `day-03-leave-request-routing`

| Variable | Camunda type | Được tạo/cập nhật tại | Được sử dụng tại | Ghi chú |
|---|---|---|---|---|
| `employeeName` | String | `employee_submit_task` | `manager_review_task`, `department_head_review_task` | Họ tên giả lập dùng trong bài thực hành |
| `numberOfDays` | Long | `employee_submit_task` | `leave_days_gateway` và hai review task | Giá trị lớn hơn `3` đi tới Trưởng phòng; còn lại đi default flow |
| `reason` | String | `employee_submit_task` | `manager_review_task`, `department_head_review_task` | Lý do nghỉ phép giả lập |
| `approved` | Boolean | Một trong hai review task | Lưu kết quả phê duyệt trước khi kết thúc | Day 3 chưa dùng biến này để rẽ nhánh |

## Contract của Gateway

- Điều kiện nhánh Trưởng phòng: `${numberOfDays > 3}`.
- Nhánh Quản lý: `flow_gateway_to_manager`, được đặt làm default flow và không có condition.
- `numberOfDays` phải được gửi dưới kiểu `Long`, không phải `String`.
