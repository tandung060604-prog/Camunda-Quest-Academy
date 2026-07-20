# Báo cáo Day 2 — Variables, User Task và Forms

## Trạng thái

- Ngày thực hiện: 20/07/2026.
- Process: `Day 2 - Leave Request`.
- Process key: `day-02-leave-request`.
- Kết quả: **DONE**.

## Nội dung đã nghiên cứu

- Process variable và cách truyền dữ liệu giữa nhiều User Task.
- Business key và process instance ID.
- Candidate User, Claim, Assignee và Complete trong vòng đời User Task.
- Generated Task Form của Camunda 7 và kiểu dữ liệu String, Long, Boolean.
- Kiểm tra dữ liệu process đã hoàn thành qua REST history.

## Kết quả thực hành

Đã xây dựng và deploy quy trình:

```text
Start → Nhân viên gửi đơn → Quản lý xét duyệt → End
```

- BPMN có hai User Task, Candidate User `demo` và bảy form field.
- Các biến đã xác minh: `employeeName` (String), `numberOfDays` (Long),
  `reason` (String) và `approved` (Boolean).
- Đã chạy ba process instance với business key riêng và dữ liệu khác nhau.
- Có cả trường hợp `approved=true` và `approved=false`.
- Day 2 chưa có Gateway, vì vậy cả hai kết quả đều đi tới End; việc rẽ nhánh
  thuộc Day 3.

## Bằng chứng

### Generated Task Form trong Modeler

![Generated Task Form](proofs/day-02/01-modeler-generated-form.png)

Ảnh chứng minh BPMN có hai User Task và form field `employeeName` được cấu hình
trong Camunda Modeler.

### Deployment trong Cockpit

![Cockpit Deployment](proofs/day-02/02-cockpit-deployment.png)

Ảnh chứng minh definition `day-02-leave-request` version 1 đã được deploy trên
Camunda Run 7.13 và không còn process instance đang chạy.

### REST history variables

![REST History Variables](proofs/day-02/03-rest-history-variables.png)

Ảnh chứng minh ba business key có đủ bốn variables với đúng kiểu Long, Boolean
và String. Tiếng Việt hiển thị sai trong PowerShell do console encoding, không
ảnh hưởng tên biến, kiểu dữ liệu hoặc logic của process.

## Sản phẩm đã tạo

- [`leave-request.bpmn`](../../camunda/day-02/leave-request.bpmn)
- [`data-dictionary.md`](../day-02/data-dictionary.md)
- [`test-cases.md`](../day-02/test-cases.md)

## Bước tiếp theo

Day 3 sẽ thêm Exclusive Gateway, default flow và điều kiện dựa trên
`numberOfDays` hoặc `approved`, sau đó kiểm thử từng nhánh nghiệp vụ.
