# Day 10 — Async, Job Executor và Error Handling

## 1. Mục tiêu trong ngày

Phân biệt và thực hành ba loại kết quả khi một bước xử lý gặp vấn đề:

1. **Business error:** dữ liệu hợp lệ về kỹ thuật nhưng vi phạm quy tắc nghiệp vụ; process phải đi theo nhánh BPMN được thiết kế.
2. **Technical failure:** lỗi tạm thời như timeout hoặc service unavailable; Camunda phải retry.
3. **Unrecoverable incident:** retries đã hết; người vận hành phải điều tra và phục hồi.

Sau Day 10, bạn cần giải thích được async continuation tạo transaction boundary ở đâu, Job Executor làm gì, và khi nào dùng BPMN Error thay vì exception/failure.

**Thời lượng dự kiến:** 6 giờ 35 phút.

## 2. Tài liệu chính thức

- [Transactions in Processes](https://docs.camunda.org/manual/7.13/user-guide/process-engine/transactions-in-processes/).
- [Error Handling](https://docs.camunda.org/manual/7.13/user-guide/process-engine/error-handling/).
- [External Tasks](https://docs.camunda.org/manual/7.13/user-guide/process-engine/external-tasks/).

Khi đọc, ghi lại sự khác nhau giữa:

- BPMN Error được model để process xử lý.
- Technical failure được retry.
- Incident cần vận hành can thiệp.
- `asyncBefore`/`asyncAfter` tạo điểm lưu trạng thái và job như thế nào.

## 3. Phạm vi

- Thực hành chính dùng External Task và Python worker từ Day 08.
- Không phụ thuộc vào việc Day 09 Track A có chạy được hay không.
- Nếu Java lab đã sẵn sàng, có thể quan sát thêm exception từ Java Delegate như bài mở rộng, nhưng không đưa Java vào repository Academy.
- Không triển khai OCR hoặc gọi dịch vụ ngoài.
- Chỉ tạo lỗi có chủ đích trên process instances của Day 10.

## 4. Sản phẩm cần tạo

```text
camunda/day-10/
├── resilient-document-processing.bpmn
├── README.md
└── proof/
    ├── 01-async-and-error-model.png
    ├── 02-business-error-caught.png
    ├── 03-technical-retry.png
    ├── 04-incident-created.png
    └── 05-incident-recovered.png

docs/reports/
└── day-10-report.md
```

Có thể mở rộng worker Day 08 trong phạm vi Day 10, nhưng không phá test/happy path đã có. Nếu cần behavior riêng, cấu hình bằng input variable thay vì hard-code thay đổi toàn bộ handler.

## 5. BPMN thực hành

```text
Start
  → Service Task: Risky document processing [External Task]
      └─ Boundary Error DOCUMENT_INVALID
           → User Task: Request corrected document
           → End reupload requested
  → User Task: Review processed result
  → End completed
```

### Định danh

| Thành phần | Giá trị |
|---|---|
| Process key | `day-10-resilient-document-processing` |
| Service Task ID | `risky_document_processing_task` |
| External topic | `risky-document-processing` |
| Boundary Error ID | `document_invalid_boundary_error` |
| Error code | `DOCUMENT_INVALID` |
| Manual task ID | `request_corrected_document_task` |
| Review task ID | `review_processed_result_task` |

Biến điều khiển lab:

| Biến | Giá trị | Hành vi worker |
|---|---|---|
| `testScenario` | `SUCCESS` | Complete với `processingStatus = PROCESSED` |
| `testScenario` | `BUSINESS_ERROR` | Report BPMN Error code `DOCUMENT_INVALID` |
| `testScenario` | `TECHNICAL_FAILURE` | Report failure và giảm retries theo policy |

## 6. Lịch thực hành chi tiết

### Chặng 1 — Transaction và async trên giấy (50 phút)

Vẽ hai phiên bản:

```text
Version A: Start → Service Task → User Task
Version B: Start → [asyncBefore] Service Task → User Task
```

Trả lời:

1. Engine lưu trạng thái ổn định trước bước nào?
2. Job Executor chịu trách nhiệm với job nào?
3. Nếu code thất bại trước/ở/sau save point thì phần nào bị rollback?
4. Vì sao `asyncBefore` hữu ích khi một bước có side effect hoặc dễ lỗi?

Đặt async continuation có chủ đích; không bật async trên mọi activity.

### Chặng 2 — Model BPMN Error (65 phút)

1. Tạo process theo mục 5.
2. Khai báo Error với code chính xác `DOCUMENT_INVALID`.
3. Gắn interrupting Boundary Error vào External Service Task.
4. Cấu hình Service Task là External, topic `risky-document-processing`.
5. Bật `asyncBefore` cho Service Task để quan sát job/transaction boundary nếu Modeler và engine hỗ trợ đúng cấu hình.
6. Validate và deploy.

Checkpoint: Boundary Error phải nằm trên task, không phải Boundary Message/Signal; error code phải khớp cả BPMN và worker.

### Chặng 3 — Mở rộng worker cho ba scenario (85 phút)

Thêm topic handler theo contract:

- `SUCCESS`: gọi endpoint `/external-task/{id}/complete`.
- `BUSINESS_ERROR`: gọi `/external-task/{id}/bpmnError` với `workerId`, `errorCode: DOCUMENT_INVALID`, thông báo ngắn và variables cần thiết.
- `TECHNICAL_FAILURE`: gọi `/external-task/{id}/failure` với `errorMessage`, `errorDetails` đã giảm nhạy cảm, `retries` và `retryTimeout`.

Quy tắc:

- Không gửi BPMN Error chỉ để che lỗi kỹ thuật.
- Không complete trước rồi mới thực hiện side effect.
- Log process business key/document ID giả lập ở mức vừa đủ để truy vết.
- Mọi side effect mô phỏng phải idempotent.

Thêm unit tests bảo đảm mỗi scenario gọi đúng endpoint và không gọi endpoint còn lại.

### Chặng 4 — Business error test (45 phút)

Start instance với:

```json
{
  "testScenario": {
    "value": "BUSINESS_ERROR",
    "type": "String"
  }
}
```

Kết quả mong đợi:

- Boundary Error bắt được `DOCUMENT_INVALID`.
- Token chuyển tới `Request corrected document`.
- Không có incident kỹ thuật.
- History thể hiện nhánh business error.

Nếu process tạo incident thay vì đi nhánh, kiểm tra error code, endpoint và vị trí boundary event.

### Chặng 5 — Retry, incident và recovery (95 phút)

1. Start instance `TECHNICAL_FAILURE`.
2. Worker báo failure với retries còn lại và retry timeout ngắn đủ để quan sát.
3. Chụp trạng thái sau lần lỗi đầu.
4. Cho retries về `0` để tạo incident.
5. Dừng worker hoặc đổi `testScenario` sang `SUCCESS` trước khi phục hồi, tránh incident lặp vô hạn.
6. Đặt lại retries thành `1` trong Cockpit hoặc REST.
7. Chạy worker và xác nhận process hoàn thành.

Recovery phải có ghi chú: nguyên nhân, hành động sửa, người thực hiện, thời điểm và kết quả. Đây là thói quen vận hành quan trọng hơn việc chỉ bấm “retry”.

### Chặng 6 — Report và reflection (55 phút)

Trong `day-10-report.md`, dùng bảng:

| Scenario | Cơ chế | Dấu hiệu trong Camunda | Cách xử lý |
|---|---|---|---|
| Business invalid | BPMN Error | Token đi boundary flow | Human/reupload branch |
| Temporary technical issue | Failure + retries | External task chờ retry | Worker thử lại |
| Retries exhausted | Incident | Cockpit incident | Sửa nguyên nhân, reset retry |

Nêu rõ một ví dụ business error và một ví dụ technical failure trong capstone OCR tương lai.

## 7. Ma trận kiểm thử

| Case | Scenario | Kết quả mong đợi |
|---|---|---|
| D10-01 | `SUCCESS` | Complete và tới review task |
| D10-02 | `BUSINESS_ERROR` | Boundary Error bắt và tới reupload task |
| D10-03 | `TECHNICAL_FAILURE`, retries > 0 | Chờ retry, không đi business branch |
| D10-04 | `TECHNICAL_FAILURE`, retries = 0 | Tạo incident |
| D10-05 | Sửa scenario + reset retries | Incident resolved, process hoàn tất |
| D10-06 | Error code worker không khớp | Test âm: không được báo là business flow thành công |

## 8. Definition of Done

- [ ] Giải thích được transaction boundary và mục đích của async continuation.
- [ ] BPMN có External Task, Boundary Error và error code đúng.
- [ ] Worker xử lý riêng SUCCESS, BUSINESS_ERROR, TECHNICAL_FAILURE.
- [ ] Business error đi đúng modeled flow, không tạo incident giả.
- [ ] Technical failure có retry rồi incident khi về 0.
- [ ] Incident được phục hồi sau khi sửa nguyên nhân.
- [ ] Unit tests của behavior mới đạt.
- [ ] Có năm proof và report ngắn.

## 9. Cầu nối sang Day 11

Day 10 đặt câu hỏi “lỗi được xử lý thế nào”. Day 11 tách quyết định nghiệp vụ ra khỏi code bằng DMN để các nhánh workflow dễ đọc, dễ test và dễ thay đổi hơn.
