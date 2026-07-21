---
id: day-05
order: 5
title: Message Event, Signal Event và Subprocess
objectives:
  - Correlate message tới đúng process instance.
  - Phân biệt message, signal, subprocess và call activity.
prerequisite_day: day-04
estimated_minutes: 180
checklist:
  - Tạo process chờ message.
  - Gửi message bằng REST với business key.
  - Tạo embedded subprocess và Call Activity mẫu.
  - Ghi lại khác biệt giữa Message và Signal.
required_evidence:
  - REST request/response correlation.
  - Screenshot subscription hoặc instance state.
  - Git commit chứa BPMN.
expected_artifacts:
  - message-correlation.bpmn
  - event-comparison.md
review_rubric:
  - Correlation key đủ duy nhất.
  - Message Flow và Sequence Flow dùng đúng boundary.
  - So sánh reuse/isolation của subprocess rõ ràng.
xp_reward: 100
module_ids: [module-02, module-07]
---
## Overview

Thực hành giao tiếp bất đồng bộ và tổ chức model lớn thành thành phần có ranh giới.

## Tasks

Tạo message catch, correlate đúng instance rồi so sánh với broadcast Signal và hai loại subprocess.

## Evidence

Lưu request đã che secret, response, ảnh state đang chờ và commit.

## Review

Mentor kiểm tra correlation không mơ hồ và cách chọn event/subprocess đúng ngữ nghĩa.

## Summary

Kết quả chứng minh process có thể chờ và tiếp tục bằng thông điệp nghiệp vụ đúng đích.
