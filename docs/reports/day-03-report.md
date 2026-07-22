# Daily Report — Day 3: Gateway và điều kiện nghiệp vụ

## 1. Thông tin

- **Ngày thực hiện:** 21/07/2026
- **Nền tảng:** Camunda Platform 7
- **Runtime:** Camunda Run 7.13
- **Modeler:** Camunda Modeler 5.49
- **Process ID:** `day-03-leave-request-routing`
- **Process Name:** `Day 3 - Leave Request Routing`
- **Trạng thái:** `DONE`

## 2. Mục tiêu

Mở rộng quy trình xin nghỉ phép của Day 2 bằng **Exclusive Gateway** để tự động lựa chọn cấp phê duyệt dựa trên biến `numberOfDays`.

```text
Start
→ Nhân viên gửi đơn
→ Số ngày nghỉ > 3?
   ├── Có       → Trưởng phòng duyệt
   └── Mặc định → Quản lý xét duyệt
→ End
```

## 3. Công việc đã hoàn thành

- [x] Tạo Exclusive Gateway `leave_days_gateway`.
- [x] Giữ biến `numberOfDays` ở kiểu `Long`.
- [x] Cấu hình nhánh điều kiện tới Trưởng phòng.
- [x] Cấu hình nhánh mặc định tới Quản lý.
- [x] Deploy BPMN lên Camunda Run.
- [x] Chạy test với `numberOfDays = 2`.
- [x] Chạy test với `numberOfDays = 5`.
- [x] Hoàn thành cả hai process instance.
- [x] Xác minh route bằng REST API và PowerShell.
- [x] Xác nhận không còn runtime task.

## 4. Logic Gateway

### Nhánh Trưởng phòng

```text
${numberOfDays > 3}
```

Khi `numberOfDays` lớn hơn `3`, process đi tới:

```text
department_head_review_task
```

### Nhánh Quản lý

Sequence Flow `flow_gateway_to_manager` được cấu hình là **Default Flow** và không có condition expression.

Khi điều kiện `${numberOfDays > 3}` không đúng, process đi tới:

```text
manager_review_task
```

## 5. Kết quả kiểm thử

| Test case | `numberOfDays` | Task mong đợi | Task thực tế | Kết quả |
|---|---:|---|---|---|
| TC-D3-01 | 2 | `manager_review_task` | `manager_review_task` | PASS |
| TC-D3-02 | 5 | `department_head_review_task` | `department_head_review_task` | PASS |

Kết quả tổng hợp từ REST API:

```text
FinishedInstances : 2
RuntimeTasks      : 0
```

Điều này chứng minh:

- Hai instance đã hoàn thành từ Start tới End.
- Exclusive Gateway chỉ chọn đúng một nhánh cho mỗi instance.
- Không còn User Task đang chờ xử lý.
- Không xảy ra trường hợp đồng thời tạo cả task Quản lý và Trưởng phòng trong cùng một instance.

## 6. Bằng chứng

![PowerShell proof Day 3](./proofs/day-03/06-rest-history-routes.png)

Ảnh PowerShell thể hiện:

```text
2 → manager_review_task → PASS
5 → department_head_review_task → PASS
FinishedInstances = 2
RuntimeTasks = 0
```

## 7. Kiến thức đã nắm được

### Exclusive Gateway

Exclusive Gateway, hay XOR Gateway, chỉ chọn **một** outgoing Sequence Flow dựa trên condition.

### Conditional Sequence Flow

Camunda 7 sử dụng JUEL để đánh giá điều kiện trên Sequence Flow:

```text
${numberOfDays > 3}
```

### Default Flow

Default Flow được sử dụng khi không có conditional flow nào trả về `true`.

### Kiểu dữ liệu biến

`numberOfDays` phải là kiểu số `Long`. Nếu lưu thành `String`, việc so sánh số có thể sai hoặc gây lỗi expression.

### Exclusive và Parallel Gateway

- Exclusive Gateway chọn một nhánh.
- Parallel Gateway kích hoạt tất cả các nhánh.
- Vì bài toán chỉ cần chọn một cấp phê duyệt nên Exclusive Gateway là lựa chọn đúng.

## 8. Lỗi và cách xử lý

Trong quá trình dựng BPMN, đã phát hiện và sửa các vấn đề:

1. **Còn Sequence Flow cũ đi thẳng từ Nhân viên tới Quản lý**
   - Nguy cơ tạo thêm task ngoài Gateway.
   - Đã xóa flow cũ để task Nhân viên chỉ đi tới Gateway.

2. **ID Gateway và ID Sequence Flow bị đặt nhầm**
   - Đã chuẩn hóa:
     - Gateway: `leave_days_gateway`
     - Flow vào Gateway: `flow_employee_to_gateway`

3. **Thiếu condition expression**
   - Đã thêm `${numberOfDays > 3}` cho nhánh Trưởng phòng.

4. **Thiếu Default Flow**
   - Đã đặt `flow_gateway_to_manager` làm Default Flow.

## 9. File đầu ra

```text
camunda/day-03/leave-request-routing.bpmn
docs/day-03/data-dictionary.md
docs/day-03/test-cases.md
docs/reports/day-03-report.md
docs/reports/proofs/day-03/06-rest-history-routes.png
```

## 10. Đánh giá

- **Tiến độ:** 100%
- **Kết quả kiểm thử:** 2/2 PASS
- **Runtime task còn lại:** 0
- **Mức độ hoàn thành:** Đạt Definition of Done của Day 3

## 11. Kế hoạch Day 4

Tiếp tục mở rộng Leave Request Workflow với:

- Boundary Timer Event.
- Timeout ngắn để kiểm thử.
- Nhánh escalation khi task xử lý quá hạn.
- Phân biệt interrupting và non-interrupting boundary event.
- Quan sát token và trạng thái process trong Cockpit.
