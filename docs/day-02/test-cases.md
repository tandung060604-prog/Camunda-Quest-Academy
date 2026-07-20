# Day 2 — Test Cases

| ID | Business key | Dữ liệu | Kỳ vọng | Kết quả |
|---|---|---|---|---|
| TC-D2-01 | `LEAVE-20260720-001` | `numberOfDays=1`, `approved=true` | Đi qua đủ hai User Task, lưu đúng 4 variables, kết thúc process | PASS |
| TC-D2-02 | `LEAVE-20260720-002` | Dữ liệu khác case 001 | Đi qua đủ hai User Task, lưu đúng kiểu biến, kết thúc process | PASS |
| TC-D2-03 | `LEAVE-20260720-003` | Dữ liệu khác hai case trước, có `approved=false` | Đi qua đủ hai User Task, vẫn kết thúc vì chưa có Gateway | PASS |
| TC-D2-04 | Kiểm tra type | `numberOfDays` và `approved` | `numberOfDays=Long`, `approved=Boolean` trong history variables | PASS |

## Ghi chú

Console Windows PowerShell hiển thị tiếng Việt lỗi encoding, nhưng tên biến, type và giá trị logic vẫn được REST API trả về đúng. Đây là lỗi hiển thị console, không phải lỗi Camunda.
