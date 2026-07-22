# Day 06 — Test Cases

| ID | Kịch bản | Kết quả thực tế | Trạng thái |
|---|---|---|---|
| TC-D6-01 | Deploy BPMN bằng REST | Tạo deployment và version 2 | PASS |
| TC-D6-02 | Start `D6-REST-001` | Có `employee_submit_task` | PASS |
| TC-D6-03 | Claim task | `assignee = demo` | PASS |
| TC-D6-04 | Complete với `numberOfDays=2` | Tới `manager_review_task` | PASS |
| TC-D6-05 | Complete manager với `approved=true` | Process kết thúc | PASS |
| TC-D6-06 | Đọc history variables | Đủ 4 biến đúng type/value | PASS |
| TC-D6-07 | Đọc activity history | Đi đúng route manager | PASS |
| TC-D6-08 | Xóa `D6-DELETE-ONLY-001` | Runtime instance/task bằng 0 | PASS |
