# Day 5 Execution Plan — Message, Signal và Subprocess

## Trạng thái và thời lượng

- Trạng thái: `DONE`.
- Thời gian làm việc: 6 giờ 10 phút.
- Nghỉ: 3 × 10 phút.
- Tổng dự kiến: 6 giờ 40 phút.

## Goal

Thực hành correlation và phạm vi process bằng hai lab nhỏ:

1. Message correlation theo business key, có Embedded Subprocess và Call
   Activity.
2. Signal broadcast tới nhiều process instance đang chờ.

## Đầu ra

```text
camunda/day-05/message-subprocess.bpmn
camunda/day-05/archive-request.bpmn
camunda/day-05/signal-listener.bpmn
docs/day-05/correlation-test-cases.md
docs/reports/proofs/day-05/
docs/reports/day-05-report.md
```

## Thiết kế Lab A — Message + Subprocess + Call Activity

```text
Start
→ Embedded Subprocess: Chuẩn bị yêu cầu
→ Catch Message: Chờ xác nhận
→ Call Activity: Lưu hồ sơ
→ End
```

| Thành phần | Giá trị |
|---|---|
| Main process | `day-05-message-subprocess` |
| Message name | `leave-confirmed-message` |
| Catch event | `wait_for_confirmation_event` |
| Embedded subprocess | `prepare_request_subprocess` |
| Call Activity | `archive_request_call` |
| Called process | `day-05-archive-request` |

Business key dùng để chọn đúng instance đang chờ message.

## Block 1 — Lý thuyết correlation (45 phút)

Nắm rõ:

- Message có tên và được correlate tới một execution/process phù hợp.
- Business key là khóa nghiệp vụ để chọn đúng instance.
- Signal là broadcast; nhiều listener có thể nhận cùng một signal.
- Embedded Subprocess dùng cùng process instance.
- Call Activity gọi một process definition riêng và tạo called instance.
- Event Subprocess được trigger bởi event bên trong scope; chỉ học khái niệm hôm
  nay, không bắt buộc triển khai.

Tham khảo:

- [Camunda 7 Message Events](https://docs.camunda.org/manual/7.13/reference/bpmn20/events/message-events/)
- [Camunda 7 Signal Events](https://docs.camunda.org/manual/7.13/reference/bpmn20/events/signal-events/)
- [Camunda 7 Call Activity](https://docs.camunda.org/manual/7.13/reference/bpmn20/subprocesses/call-activity/)

## Block 2 — Tạo called process (45 phút)

1. Tạo `archive-request.bpmn`.
2. Process ID `day-05-archive-request`, executable.
3. Luồng: Start → User Task `archive_request_task` → End.
4. Candidate User `demo`.
5. Form field `archiveNote`: String.
6. Deploy thử và xác nhận definition tồn tại.

Không dùng chung process key với main process.

## Block 3 — Main process và message catch (85 phút)

1. Tạo process `day-05-message-subprocess`.
2. Thêm Embedded Subprocess `prepare_request_subprocess`.
3. Bên trong subprocess:
   - Start Event;
   - User Task `prepare_request_task`, Candidate User `demo`;
   - fields `requestCode` và `requestNote`;
   - End Event.
4. Sau subprocess, thêm Intermediate Message Catch Event.
5. Tạo message global:

   ```text
   ID: leave_confirmed_message
   Name: leave-confirmed-message
   ```

6. Gán message cho `wait_for_confirmation_event`.
7. Thêm Call Activity `archive_request_call`.
8. Called Element:

   ```text
   day-05-archive-request
   ```

9. Variable mapping dùng `all` nếu Modeler hỗ trợ; nếu không, giữ mặc định và
   kiểm tra biến trong called instance.
10. Nối tới End và chuẩn hóa ID.

### Acceptance

- [x] Message name dùng kebab-case.
- [x] Catch Event tham chiếu đúng message.
- [x] Embedded Subprocess có Start/Task/End riêng.
- [x] Call Activity tham chiếu đúng called process key.

## Block 4 — Test message correlation (75 phút)

1. Deploy cả main BPMN và called BPMN.
2. Start hai main instances:

   ```text
   D5-MSG-001
   D5-MSG-002
   ```

3. Complete `prepare_request_task` ở cả hai; cả hai phải chờ message.
4. Correlate chỉ instance 001:

   ```powershell
   $camundaRest = 'http://localhost:8080/engine-rest'
   $body = @{
       messageName = 'leave-confirmed-message'
       businessKey = 'D5-MSG-001'
       resultEnabled = $true
   } | ConvertTo-Json

   Invoke-RestMethod -Method Post -Uri "$camundaRest/message" `
       -ContentType 'application/json' -Body $body
   ```

5. Kỳ vọng:
   - instance 001 đi tới Call Activity/called process;
   - instance 002 vẫn chờ message.
6. Complete archive task của called instance 001.
7. Correlate instance 002 và complete archive task.

Proof phải thấy hai business key có trạng thái khác nhau sau lần correlate đầu.

## Thiết kế Lab B — Signal broadcast

```text
Start → Catch Signal: Chờ thông báo chung → End
```

| Thành phần | Giá trị |
|---|---|
| Process | `day-05-signal-listener` |
| Signal name | `leave-broadcast-signal` |
| Catch event | `wait_for_broadcast_event` |

## Block 5 — Test signal (55 phút)

1. Tạo và deploy `signal-listener.bpmn`.
2. Start hai instance `D5-SIGNAL-001` và `D5-SIGNAL-002`.
3. Xác nhận cả hai chờ tại Signal Catch Event.
4. Gửi signal:

   ```powershell
   $signalBody = @{
       name = 'leave-broadcast-signal'
   } | ConvertTo-Json

   Invoke-RestMethod -Method Post -Uri "$camundaRest/signal" `
       -ContentType 'application/json' -Body $signalBody
   ```

5. Kỳ vọng cả hai instance cùng kết thúc.
6. Giải thích vì sao signal không dùng business key để chọn một instance.

## Block 6 — Tài liệu (25 phút)

Test cases tối thiểu:

| ID | Input | Kỳ vọng |
|---|---|---|
| TC-D5-01 | Message + key 001 | Chỉ instance 001 tiếp tục |
| TC-D5-02 | Message + key 002 | Instance 002 tiếp tục sau đó |
| TC-D5-03 | Một signal | Cả hai signal listener kết thúc |
| TC-D5-04 | Call Activity | Called process được tạo và hoàn thành |

Proof naming:

```text
01-message-subprocess-model.png
02-two-message-waiting-instances.png
03-message-correlation-one-instance.png
04-call-activity-called-process.png
05-signal-broadcast-result.png
```

## Troubleshooting

- Message không correlate: kiểm tra message **Name**, không dùng message ID.
- Correlation matches 0: instance chưa tới Catch Event hoặc business key sai.
- Correlation matches nhiều: thiếu business key hoặc có nhiều execution phù hợp.
- Call Activity lỗi: called process chưa deploy hoặc Called Element sai key.
- Signal không kết thúc tất cả: một instance chưa tới Catch Event lúc signal được
  gửi; signal không được lưu để giao sau.
- Instance cũ dùng model cũ: start lại sau deployment mới.

## Definition of Done

- [x] Message correlate đúng từng business key.
- [x] Embedded Subprocess chạy trong main process.
- [x] Call Activity tạo called process.
- [x] Signal broadcast tới hai listener đang chờ.
- [x] Giải thích được Message vs Signal.
- [x] Có ba BPMN, test cases, proof và report ngắn.

### Review evidence ngày 21/07/2026

- Năm file proof đã được nhập và toàn bộ hash khớp package nguồn.
- Proof `03` và `04` là cùng một capture; nó có đủ evidence cho cả selective
  message correlation và called process instance.
