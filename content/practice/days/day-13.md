---
id: day-13
order: 13
title: Implement OCR Worker trong repository độc lập
objectives:
  - Kết nối Camunda External Task với pipeline OCR Python.
  - Trả normalized variables và failure semantics an toàn.
prerequisite_day: day-12
estimated_minutes: 360
checklist:
  - Deploy BPMN và chạy Python External Task Worker.
  - Tiền xử lý, OCR, chuẩn hóa và tính confidence.
  - Implement Manual Review và Request Reupload.
  - Test success, BPMN Error và technical failure.
required_evidence:
  - Git commit trong repository OCR độc lập.
  - Log đã che dữ liệu và process variables mẫu giả lập.
  - Screenshot ba outcome end-to-end.
expected_artifacts:
  - ocr-worker source code
  - worker contract tests
  - end-to-end-results.md
review_rubric:
  - Worker idempotent và không log dữ liệu nhạy cảm.
  - Output field/confidence đúng contract Day 12.
  - Error path không biến technical failure thành business rejection.
xp_reward: 100
module_ids: [module-06, module-08, module-10]
---
## Overview

Triển khai dự án ngoài Academy; trang học chỉ theo dõi trạng thái và reference.

## Tasks

Nối worker Python, pipeline OCR và ba outcome, rồi chạy end-to-end với dữ liệu giả lập.

## Evidence

Gửi commit, log đã làm sạch và ảnh process; tuyệt đối không đưa ảnh CCCD thật vào Academy.

## Review

Mentor kiểm tra runtime proof, contract, idempotency và error handling.

## Summary

Kết quả chứng minh AI Worker thực hiện một bước tự động và trả quyền điều phối về Camunda.
