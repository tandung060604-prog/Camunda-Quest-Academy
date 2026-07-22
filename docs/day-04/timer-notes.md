# Day 4 Timer Notes

## Interrupting Boundary Timer

- Boundary Event có viền liền.
- `cancelActivity=true`; nếu không khai báo, giá trị mặc định vẫn là `true`.
- Khi timer kích hoạt, activity gốc bị hủy.
- Trong bài Day 4, `handle_request_task` bị hủy và token chuyển sang `escalation_review_task`.
- Phù hợp khi quá SLA đồng nghĩa tác vụ cũ không còn được tiếp tục.

## Non-interrupting Boundary Timer

- Boundary Event có viền nét đứt.
- `cancelActivity=false`.
- Activity gốc vẫn tồn tại.
- Timer tạo thêm một token cho nhánh cảnh báo hoặc escalation.
- Có thể tồn tại đồng thời task gốc và task escalation.

## ISO-8601 Duration

```text
PT1M
```

- `P`: period.
- `T`: bắt đầu phần thời gian.
- `1M`: một phút.

Timer bắt đầu khi token đi vào activity được gắn Boundary Timer.
