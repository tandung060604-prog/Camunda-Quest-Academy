---
id: day-10
order: 10
title: Async Continuation, Job Executor và Error Handling
objectives:
  - Thiết kế transaction boundary có khả năng retry.
  - Phân biệt business error, technical failure và incident.
prerequisite_day: day-09
estimated_minutes: 180
checklist:
  - Cấu hình async-before và async-after có chủ đích.
  - Tạo exception kỹ thuật trong activity.
  - Quan sát failed job và retry trong Cockpit.
  - Tạo BPMN Error với Boundary Error path.
required_evidence:
  - Screenshot async configuration.
  - Incident trước và sau khi recovery.
  - Bảng phân loại business/technical errors.
expected_artifacts:
  - resilient-service-task.bpmn
  - incident-recovery.md
review_rubric:
  - Transaction boundary có lý do cụ thể.
  - Retry hữu hạn, không retry business rejection.
  - Proof theo dõi cùng instance tới state mong đợi.
xp_reward: 100
module_ids: [module-08]
---
## Overview

Thiết kế process có thể phục hồi thay vì chỉ chạy happy path.

## Tasks

Tạo job failure, điều tra root cause, retry đúng instance và model một business error riêng.

## Evidence

Lưu exception an toàn, ảnh Cockpit trước/sau và commit BPMN.

## Review

Mentor kiểm tra error classification, retry policy và recovery proof.

## Summary

Chặng hoàn thành khi learner chứng minh được cả thất bại và phục hồi có kiểm soát.
