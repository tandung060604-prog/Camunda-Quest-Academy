---
id: day-14
order: 14
title: Nghiệm thu, báo cáo và demo dự án OCR
objectives:
  - Đánh giá pipeline trên test matrix ảnh giả lập.
  - Hoàn thiện tài liệu và demo 3–5 phút.
prerequisite_day: day-13
estimated_minutes: 360
checklist:
  - Tạo ít nhất 10 ảnh CCCD giả lập có nhãn rõ.
  - Test sạch, xoay, tối, contrast, blur, phối cảnh và che dữ liệu.
  - Test worker failure/retry và ba routing outcome.
  - Tổng hợp metric, README, setup, architecture và demo.
required_evidence:
  - Test report và bảng expected/actual.
  - Demo video hoặc slide/link HTTPS.
  - Release commit/tag của repository ngoài.
expected_artifacts:
  - test-cases.md
  - final-report.md
  - README.md
  - demo 3–5 phút
review_rubric:
  - Có ít nhất 10 case, gồm cả degraded images và failure path.
  - Báo cáo nêu kết quả thật, limitation và hướng cải tiến.
  - Proof chỉ dùng dữ liệu giả lập và không lộ credential.
xp_reward: 100
module_ids: [module-08, module-09, module-11]
---
## Overview

Đóng vòng dự án bằng test có cấu trúc, báo cáo ngắn và demo có bằng chứng.

## Tasks

Chạy test matrix, tổng hợp metric theo field/outcome, hoàn thiện tài liệu và quay demo.

## Evidence

Tham chiếu report, release và demo bên ngoài. Academy không nhận binary proof hoặc ảnh định danh.

## Review

Mentor nghiệm thu theo expected/actual, privacy, failure handling và khả năng chạy lại.

## Summary

Chặng cuối chứng minh không chỉ happy path mà cả chất lượng, giới hạn và khả năng vận hành của đề tài.
