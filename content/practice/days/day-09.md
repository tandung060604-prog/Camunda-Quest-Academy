---
id: day-09
order: 9
title: Spring Boot và Java Delegate
objectives:
  - So sánh embedded Java Delegate với External Task Worker.
  - Đọc và ghi process variables trong delegate.
prerequisite_day: day-08
estimated_minutes: 240
checklist:
  - Tạo project Spring Boot riêng theo hướng dẫn Camunda 7.
  - Implement ValidateRequestDelegate.
  - Gọi delegate từ BPMN.
  - Chạy một instance và kiểm tra output variable.
required_evidence:
  - Git commit Java Delegate.
  - Log ứng dụng và screenshot instance.
  - Bảng so sánh delegate với external worker.
expected_artifacts:
  - Application.java
  - ValidateRequestDelegate.java
  - delegate-vs-worker.md
review_rubric:
  - Delegate expression và bean name khớp.
  - Variable access có kiểm tra type/null.
  - Nêu đúng trade-off deployment coupling.
xp_reward: 100
module_ids: [module-06]
---
## Overview

Khảo sát execution style chạy trong JVM để hiểu ranh giới kiến trúc, không thay worker Python của dự án OCR.

## Tasks

Tạo delegate nhỏ, nối vào BPMN, chạy process và so sánh lifecycle với External Task.

## Evidence

Lưu commit repository phù hợp, log và bảng trade-off.

## Review

Mentor kiểm tra integration thực sự chạy và phần so sánh không đánh đồng hai kiểu worker.

## Summary

Kết quả giúp lựa chọn execution pattern dựa trên coupling, vận hành và ngôn ngữ.
