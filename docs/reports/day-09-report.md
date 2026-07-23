# Day 09 Report: Spring Boot và Java Delegate

## Trạng thái

**DONE: Track A, full runtime.**

Day 09 đã build và chạy Spring Boot application có Camunda Process Engine nhúng,
gọi Java Delegate thật, kiểm tra hai route và xác minh history của hai process
instance đã hoàn thành.

## BPMN và wiring

Process key: `day-09-request-validation`.

```text
Start
→ Service Task: Validate request amount
→ Exclusive Gateway: Validation result?
   ├─ ACCEPTED → Review accepted request → End Accepted
   └─ REJECTED → Review rejected request → End Rejected
```

Service Task dùng Delegate Expression `${requestValidationDelegate}`. Khi
token đến task, Camunda gọi Spring Bean, `JavaDelegate.execute()` đọc
`requestAmount`, ghi `validationResult`, rồi gateway chọn nhánh phù hợp.

## Runtime đã xác minh

- Camunda Platform 7.13.0 chạy trong Spring Boot 2.2.5.RELEASE.
- Java 11 và Maven portable build thành công.
- Process definition được deploy tự động.
- `50000000` tạo `ACCEPTED`, đi qua `review_accepted_request_task` và kết
  thúc `COMPLETED`.
- `100000001` tạo `REJECTED`, đi qua `review_rejected_request_task` và kết
  thúc `COMPLETED`.
- Assertions, historic variables và end-to-end history của cả hai case đều PASS.

## Evidence

- Maven/Java preflight.
- BPMN Delegate Expression `${requestValidationDelegate}`.
- Runtime Camunda và process definition.
- Java Delegate tests cho hai route ACCEPTED/REJECTED.
- History xác nhận hai instance đã hoàn thành với variables đúng.

## Kiến trúc rút ra

Java Delegate chạy trực tiếp trong JVM của process application nên phù hợp cho
logic Java nhỏ và nhanh. Với OCR, AI hoặc xử lý dài, Python External Task Worker
ở Day 08 vẫn phù hợp hơn vì tách rời process engine và dễ scale độc lập.

## Bước tiếp theo

Day 10 sẽ tiếp tục với async continuation, transaction boundary, Job Executor,
technical exception, retry, incident và BPMN Error.
