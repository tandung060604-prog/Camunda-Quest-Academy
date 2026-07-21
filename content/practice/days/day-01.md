---
id: day-01
order: 1
title: Khởi động Camunda và process đầu tiên
objectives:
  - Phân biệt Modeler, Tasklist, Cockpit và Admin.
  - Deploy và chạy một BPMN executable tối giản.
prerequisite_day: null
estimated_minutes: 180
checklist:
  - Khởi động Camunda 7 và mở đủ ba webapp.
  - Vẽ Start Event → User Task → End Event.
  - Đặt Process ID, Name và bật Executable.
  - Deploy, start, claim, complete và xác nhận kết thúc.
required_evidence:
  - Screenshot BPMN executable trong Modeler.
  - Screenshot instance kết thúc trong Cockpit.
  - Git commit chứa file BPMN.
expected_artifacts:
  - first-process.bpmn
  - Báo cáo Day 1 ngắn gọn.
review_rubric:
  - BPMN hợp lệ và có stable Process ID.
  - Có bằng chứng deploy và hoàn thành User Task.
  - Báo cáo nêu đúng vai trò các công cụ Camunda 7.
xp_reward: 100
module_ids: [module-00, module-02, module-05]
---
## Overview

Hoàn thành một vòng đời thật của process từ model tới vận hành. Simulation của Academy không thay cho bằng chứng trong Camunda 7.

## Tasks

Mở Modeler, tạo process tối giản, deploy tới `engine-rest`, start instance rồi xử lý User Task trong Tasklist.

## Evidence

Lưu ảnh Modeler, Tasklist/Cockpit và đường dẫn HTTPS tới commit hoặc file bằng chứng.

## Review

Mentor kiểm tra model executable, instance đã kết thúc và phần giải thích ranh giới công cụ.

## Summary

Kết quả của chặng là một process Camunda 7 đầu tiên có thể chạy và được chứng minh bằng artifact thật.
