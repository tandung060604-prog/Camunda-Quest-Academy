---
id: day-06
order: 6
title: Camunda 7 REST API cơ bản
objectives:
  - Điều khiển vòng đời process qua engine-rest.
  - Gửi typed variables và lưu collection tái sử dụng.
prerequisite_day: day-05
estimated_minutes: 150
checklist:
  - Start process bằng REST.
  - Lấy danh sách task theo process instance hoặc business key.
  - Complete task bằng REST.
  - Gửi variables đúng schema và không log credential.
required_evidence:
  - API collection hoặc script PowerShell.
  - Bounded request/response examples.
  - Screenshot instance hoàn thành.
expected_artifacts:
  - camunda7-api.collection.json
  - api-results.md
review_rubric:
  - Base URL kết thúc tại engine-rest.
  - Request dùng stable process definition key.
  - Evidence không chứa password hoặc Authorization header.
xp_reward: 100
module_ids: [module-10]
---
## Overview

Thay thao tác tay bằng API calls có thể chạy lại và kiểm tra.

## Tasks

Start instance, query task, complete task và xác nhận state cuối qua REST.

## Evidence

Đính kèm reference tới collection/script, response đã giới hạn và ảnh Cockpit.

## Review

Mentor kiểm tra endpoint, variable type, truy vấn đúng instance và vệ sinh secret.

## Summary

Chặng hoàn thành khi vòng đời process có thể được điều khiển lặp lại qua API.
