---
id: day-08
order: 8
title: Python External Task Worker
objectives:
  - Xây worker Python có logging và failure handling.
  - Giữ side effect idempotent khi task được giao lại.
prerequisite_day: day-07
estimated_minutes: 210
checklist:
  - Tạo worker poll External Task.
  - Đọc typed variables và gọi service giả lập.
  - Complete khi thành công, report failure khi lỗi.
  - Thêm structured logging và README chạy worker.
required_evidence:
  - Git commit worker Python.
  - Log success và failure đã che secret.
  - Screenshot process tiếp tục sau worker.
expected_artifacts:
  - worker.py
  - README.md
  - worker-test-results.md
review_rubric:
  - Worker ID/topic/lock nhất quán với BPMN.
  - Có timeout, retry và idempotency key hợp lý.
  - Log không chứa credential hoặc dữ liệu định danh thật.
xp_reward: 100
module_ids: [module-06, module-08, module-10]
---
## Overview

Hiện thực contract Day 7 bằng worker Python độc lập, nhỏ và dễ quan sát.

## Tasks

Poll task, xử lý dữ liệu, complete/fail đúng API và ghi log có cấu trúc.

## Evidence

Tham chiếu commit, log đã làm sạch và ảnh instance tiếp tục sau worker.

## Review

Mentor kiểm tra ownership, idempotency, retry và hướng dẫn chạy lại.

## Summary

Chặng chứng minh Python có thể thực thi một bước tự động trong quy trình Camunda.
