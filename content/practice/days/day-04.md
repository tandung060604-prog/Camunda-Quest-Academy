---
id: day-04
order: 4
title: Timer Boundary Event và Escalation
objectives:
  - Phân biệt timer interrupting và non-interrupting.
  - Mô hình hóa SLA timeout quan sát được.
prerequisite_day: day-03
estimated_minutes: 150
checklist:
  - Gắn Boundary Timer vào User Task.
  - Dùng timeout ngắn cho test.
  - Tạo nhánh escalation có outcome rõ.
  - Quan sát token và task trong Cockpit/Tasklist.
required_evidence:
  - Screenshot timer configuration.
  - Screenshot timeout path.
  - Giải thích interrupting so với non-interrupting.
expected_artifacts:
  - approval-timeout.bpmn
  - day-04-report.md
review_rubric:
  - ISO 8601 timer expression hợp lệ.
  - Loại boundary event khớp ý nghĩa nghiệp vụ.
  - Proof cho thấy task bị hủy hoặc giữ đúng thiết kế.
xp_reward: 100
module_ids: [module-07, module-08]
---
## Overview

Biến SLA từ một câu mô tả thành timer có hành vi kiểm chứng được.

## Tasks

Cấu hình timer, chạy quá hạn và giải thích token behavior của loại boundary đã chọn.

## Evidence

Tham chiếu ảnh cấu hình, instance timeout và báo cáo ngắn.

## Review

Mentor kiểm tra timer syntax, interruption semantics và outcome escalation.

## Summary

Chặng tạo ra một SLA path vận hành được, không chỉ là chú thích trên sơ đồ.
