---
id: day-02
order: 2
title: Variables, User Task và Form
objectives:
  - Thiết kế process variables có type và ý nghĩa rõ.
  - Thu thập và kiểm tra dữ liệu qua User Task form.
prerequisite_day: day-01
estimated_minutes: 180
checklist:
  - Bổ sung requesterName, amount và approved.
  - Cấu hình form cho User Task.
  - Start instance với variables đúng type.
  - Complete task và kiểm tra variables trong Cockpit.
required_evidence:
  - Screenshot form và task đã hoàn thành.
  - API response hoặc Cockpit variables.
  - Git commit chứa BPMN và data dictionary.
expected_artifacts:
  - variables-user-task.bpmn
  - data-dictionary.md
  - test-cases.md
review_rubric:
  - Variable name, type và ownership nhất quán.
  - Form không thay thế validation có thẩm quyền ở backend.
  - Có ít nhất một test hợp lệ và một test dữ liệu sai.
xp_reward: 100
module_ids: [module-04, module-05]
---
## Overview

Mở rộng process đầu tiên bằng dữ liệu có type và điểm nhập liệu của con người.

## Tasks

Định nghĩa data dictionary, cấu hình form, chạy các case hợp lệ và không hợp lệ, rồi quan sát dữ liệu bền vững.

## Evidence

Tham chiếu file BPMN, data dictionary, test case và ảnh proof đã lưu ngoài Academy.

## Review

Mentor đánh giá contract dữ liệu, form behavior và khả năng truy vết variables.

## Summary

Chặng hoàn thành khi dữ liệu đi qua User Task có contract rõ và có proof trong runtime.
