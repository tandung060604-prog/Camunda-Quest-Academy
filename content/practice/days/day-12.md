---
id: day-12
order: 12
title: Thiết kế workflow OCR mở thẻ ngân hàng
objectives:
  - Chốt scope và architecture boundary của dự án ngoài Academy.
  - Thiết kế ba outcome theo chất lượng OCR.
prerequisite_day: day-11
estimated_minutes: 240
checklist:
  - Viết use case, actor và out-of-scope.
  - Chốt topic extract-id-card và variable contract.
  - Thiết kế Auto Continue, Manual Review và Request Reupload.
  - Vẽ BPMN v1 và acceptance criteria.
required_evidence:
  - Link HTTPS tới repository dự án độc lập.
  - BPMN hoặc architecture diagram.
  - Use case và acceptance criteria.
expected_artifacts:
  - bank-card-opening.bpmn
  - architecture.md
  - acceptance-criteria.md
review_rubric:
  - Academy không chứa OCR runtime, worker hoặc ảnh CCCD.
  - Camunda/OCR boundary và input/output contract rõ.
  - Không dùng giấy tờ thật trong fixtures hoặc proof công khai.
xp_reward: 100
module_ids: [module-02, module-06, module-07, module-08]
---
## Overview

Chuyển kiến thức Camunda thành thiết kế dự án OCR ở repository độc lập. Academy chỉ lưu reference bằng chứng.

## Tasks

Chốt scope, actor, data contract, BPMN và tiêu chí cho ba outcome theo confidence/dữ liệu bắt buộc.

## Evidence

Chỉ gửi HTTPS reference tới tài liệu đã làm sạch; không upload hoặc link dữ liệu định danh thật.

## Review

Mentor kiểm tra kiến trúc khả thi, privacy boundary và acceptance criteria đo được.

## Summary

Kết quả là bản thiết kế đủ rõ để implement mà không làm Academy phình thành OCR platform.
