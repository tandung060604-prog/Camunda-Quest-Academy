# Day 4 Execution Plan — Timer, Boundary Event và Escalation

## Trạng thái và thời lượng

- Trạng thái: `DONE_WITH_PROOF_BACKLOG`.
- Thời gian làm việc: 5 giờ 45 phút.
- Nghỉ: 3 × 10 phút.
- Tổng dự kiến: 6 giờ 15 phút.
- Điều kiện bắt đầu: Day 3 đã có BPMN hoặc ít nhất đã hiểu User Task/Gateway.

## Goal

Xây một quy trình xử lý yêu cầu có thời hạn. Nếu người xử lý không hoàn thành
trong một phút, Boundary Timer ngắt task hiện tại và chuyển sang nhánh
escalation.

```text
Start → Gửi yêu cầu → Xử lý yêu cầu → End bình thường
                         │
                         └─ Boundary Timer PT1M
                              → Xử lý quá hạn → End quá hạn
```

## Đầu ra

```text
camunda/day-04/timed-request.bpmn
docs/day-04/test-cases.md
docs/day-04/timer-notes.md
docs/reports/proofs/day-04/
docs/reports/day-04-report.md
```

## Thiết kế cố định

| Thành phần | ID / giá trị |
|---|---|
| Process | `day-04-timed-request` |
| Gửi yêu cầu | `submit_request_task` |
| Xử lý yêu cầu | `handle_request_task` |
| Boundary Timer | `handling_timeout_event` |
| Xử lý quá hạn | `escalation_review_task` |
| Timer duration | `PT1M` |
| Candidate User | `demo` |

Boundary Timer chính phải là **interrupting**. Khi timer nổ, User Task
`handle_request_task` bị hủy và chỉ còn task escalation.

## Block 1 — Lý thuyết có mục tiêu (45 phút)

Nắm bốn khái niệm:

- Timer Start Event: start process theo lịch.
- Intermediate Timer Catch Event: token dừng chờ một khoảng thời gian.
- Boundary Timer: gắn vào activity đang chạy.
- Interrupting vs non-interrupting: hủy activity gốc hoặc tạo thêm nhánh song
  song.

Tự trả lời:

1. Timer `PT1M` khác một mốc ngày giờ cụ thể thế nào?
2. Vì sao escalation SLA thường dùng Boundary Timer?
3. Non-interrupting timer có thể tạo nhiều task đang chạy ra sao?

Tham khảo chính thức:

- [Camunda 7 Timer Events](https://docs.camunda.org/manual/7.13/reference/bpmn20/events/timer-events/)

## Block 2 — Dựng BPMN (75 phút)

1. Tạo BPMN mới, không sửa file Day 3.
2. Đặt Process ID `day-04-timed-request`, name `Day 4 - Timed Request` và
   `isExecutable=true`.
3. Vẽ happy path gồm Start, hai User Task và End.
4. Cả hai User Task dùng Candidate User `demo`.
5. Task gửi yêu cầu tạo:
   - `requestTitle`: String, required;
   - `requestDetails`: String, required.
6. Task xử lý yêu cầu hiển thị lại hai biến và tạo `resolution`: String.
7. Gắn Boundary Timer vào `handle_request_task`.
8. Chọn Timer Definition Type `Duration`, value `PT1M`.
9. Bảo đảm ô **Cancel Activity** được bật.
10. Tạo `escalation_review_task`, Candidate User `demo`, form field
    `escalationNote`: String.
11. Nối nhánh timeout tới một End Event riêng để history dễ đọc.
12. Chuẩn hóa element ID và sequence-flow ID sang snake_case.

### Acceptance

- [ ] Boundary Event thật sự gắn vào viền task.
- [ ] Timer là `PT1M`, không phải `1M`.
- [ ] Boundary Timer interrupting.
- [ ] Happy path và timeout path đều tới End.
- [ ] BPMN mở lại không lỗi.

## Block 3 — Deploy và happy path (60 phút)

1. Deploy tới `http://localhost:8080/engine-rest`.
2. Xác nhận definition `day-04-timed-request` trong Cockpit.
3. Start instance với business key `D4-HAPPY-001`.
4. Claim và complete `submit_request_task`.
5. Ngay lập tức claim và complete `handle_request_task` trước 60 giây.
6. Xác nhận:
   - không có `escalation_review_task`;
   - process đã kết thúc;
   - history chứa happy path.

Proof:

```text
docs/reports/proofs/day-04/01-modeler-boundary-timer.png
docs/reports/proofs/day-04/02-happy-path-history.png
```

## Block 4 — Timeout path (80 phút)

1. Start instance `D4-TIMEOUT-001`.
2. Complete task gửi yêu cầu.
3. Để `handle_request_task` chờ hơn 60 giây; không claim/complete nó.
4. Quan sát token/job trong Cockpit.
5. Sau khi timer nổ, kiểm tra Tasklist hoặc REST:

   ```powershell
   $camundaRest = 'http://localhost:8080/engine-rest'
   Invoke-RestMethod "$camundaRest/task?processInstanceBusinessKey=D4-TIMEOUT-001" |
       Select-Object name, taskDefinitionKey, assignee
   ```

6. Kỳ vọng chỉ còn `escalation_review_task`.
7. Claim, nhập `escalationNote` và complete.
8. Xác nhận process kết thúc.

Proof:

```text
docs/reports/proofs/day-04/03-timer-active-cockpit.png
docs/reports/proofs/day-04/04-escalation-task.png
docs/reports/proofs/day-04/05-timeout-history.png
```

## Block 5 — So sánh interrupting/non-interrupting (35 phút)

Không sửa bản chính. Dùng Save As một bản nháp ngoài artifact cuối, bỏ chọn
Cancel Activity và giải thích kết quả mong đợi:

- task xử lý gốc vẫn tồn tại;
- timer tạo thêm task escalation;
- cả hai nhánh có thể cùng hoạt động.

Không cần deploy bản nháp nếu thời gian không đủ. Proof bằng ảnh Properties
Panel và phần giải thích trong `timer-notes.md` là đủ.

## Block 6 — Tài liệu và đóng ngày (30 phút)

`test-cases.md` tối thiểu có:

| ID | Kịch bản | Kỳ vọng |
|---|---|---|
| TC-D4-01 | Complete dưới 60 giây | Happy end, không escalation |
| TC-D4-02 | Chờ quá 60 giây | Task gốc bị hủy, escalation xuất hiện |

Report mentor chỉ ghi kiến thức, hai kết quả, proof, lỗi và Day 5.

## Troubleshooting

- Timer không nổ: kiểm tra `PT1M`, Job Executor, deployment version và system
  time.
- Hai task cùng tồn tại: Boundary Timer đang non-interrupting.
- Task timeout không xuất hiện: kiểm tra sequence flow từ Boundary Event.
- Instance cũ không đổi: start instance mới sau khi deploy version mới.
- Proof khó chụp: query task bằng business key thay vì dùng Tasklist filter rộng.

## Definition of Done

- [x] Có BPMN Day 4 riêng.
- [x] Timer `PT1M` interrupting.
- [x] Happy path pass.
- [x] Timeout path pass.
- [ ] History chứng minh task gốc bị hủy khi timeout.
- [x] Giải thích được interrupting/non-interrupting.
- [ ] Có test cases, ít nhất bốn proof hữu ích và report ngắn.

### Review evidence ngày 21/07/2026

- Đã có ba proof: happy-path Tasklist, escalation task qua REST và timeout final state.
- BPMN/XML xác nhận Boundary Timer `PT1M` gắn vào `handle_request_task` và
  dùng interrupting behavior mặc định.
- Cần bổ sung `01-modeler-boundary-timer.png` và Cockpit/history proof để đóng
  toàn bộ evidence checklist.
