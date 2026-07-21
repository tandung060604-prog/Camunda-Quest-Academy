---
id: day-11
order: 11
title: DMN và Business Rule Task
objectives:
  - Tách quyết định thay đổi thường xuyên khỏi flow BPMN.
  - Kiểm thử hit policy và boundary của decision table.
prerequisite_day: day-10
estimated_minutes: 180
checklist:
  - Tạo DMN có ít nhất ba rule.
  - Gọi decision bằng Business Rule Task.
  - Mapping input/output rõ type.
  - Test ba mức riskScore và các giá trị biên.
required_evidence:
  - File DMN và BPMN gọi decision.
  - Test matrix với expected/actual.
  - Screenshot result trong Cockpit.
expected_artifacts:
  - risk-routing.dmn
  - dmn-caller.bpmn
  - dmn-test-results.md
review_rubric:
  - Hit policy khớp yêu cầu và không overlap ngoài ý muốn.
  - Decision key/input/output mapping ổn định.
  - Có test giá trị sát và đúng boundary.
xp_reward: 100
module_ids: [module-09]
---
## Overview

Đưa rule nghiệp vụ vào decision table có thể đọc và kiểm thử riêng.

## Tasks

Thiết kế rule, chọn hit policy, gọi từ BPMN và chạy test matrix quanh boundary.

## Evidence

Tham chiếu DMN/BPMN, kết quả test và ảnh runtime.

## Review

Mentor kiểm tra overlap/gap, mapping và tính deterministic của output.

## Summary

Kết quả là quyết định tách biệt, có version artifact và proof từ process.
