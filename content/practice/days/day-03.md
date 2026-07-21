---
id: day-03
order: 3
title: Exclusive Gateway và điều kiện nghiệp vụ
objectives:
  - Viết điều kiện JUEL an toàn cho nhánh XOR.
  - Chứng minh cả nhánh điều kiện và default flow.
prerequisite_day: day-02
estimated_minutes: 150
checklist:
  - Thêm Exclusive Gateway dựa trên numberOfDays.
  - Cấu hình condition expression và default flow.
  - Test numberOfDays bằng 2 và bằng 5.
  - Xác nhận token đi đúng nhánh.
required_evidence:
  - Screenshot gateway conditions.
  - Hai kết quả instance cho hai input.
  - Git commit chứa BPMN.
expected_artifacts:
  - conditional-routing.bpmn
  - day-03-test-results.md
review_rubric:
  - Các condition loại trừ rõ và có default flow.
  - Test data chứng minh được ít nhất hai outcome.
  - Không dùng Parallel Join sai sau XOR split.
xp_reward: 100
module_ids: [module-03, module-04]
---
## Overview

Mô hình hóa một quyết định nghiệp vụ bằng Exclusive Gateway thay vì giấu logic trong mô tả task.

## Tasks

Tạo gateway, viết expression, cấu hình fallback và chạy hai input ở hai phía ngưỡng.

## Evidence

Lưu ảnh properties của flow, history của hai instance và commit BPMN.

## Review

Mentor kiểm tra tính đầy đủ của nhánh, default flow và kết quả thực thi.

## Summary

Kết quả là một quyết định có thể đọc, chạy và kiểm thử ở boundary.
