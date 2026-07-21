---
id: day-07
order: 7
title: External Task và worker contract
objectives:
  - Hiểu topic, worker ID, lock và complete contract.
  - Quan sát failure, retry và incident của External Task.
prerequisite_day: day-06
estimated_minutes: 180
checklist:
  - Tạo External Task và stable topic.
  - Fetch and lock bằng worker ID.
  - Complete với cùng worker ID và output variables.
  - Tạo failure có chủ đích rồi quan sát retry.
required_evidence:
  - BPMN External Task properties.
  - Fetch/complete hoặc failure responses.
  - Screenshot retry/incident.
expected_artifacts:
  - external-task-process.bpmn
  - worker-contract.md
review_rubric:
  - Topic và variable contract rõ.
  - Lock duration có lý do và complete giữ đúng ownership.
  - Phân biệt BPMN Error với technical failure.
xp_reward: 100
module_ids: [module-06, module-08]
---
## Overview

Tách business process khỏi code worker bằng External Task contract quan sát được.

## Tasks

Fetch, lock, complete, trả variable và thử failure path với retry hữu hạn.

## Evidence

Lưu properties, API response và ảnh incident đã che dữ liệu nhạy cảm.

## Review

Mentor đánh giá ownership, idempotency boundary và error semantics.

## Summary

Kết quả là contract đủ rõ để worker Python ở chặng sau triển khai độc lập.
