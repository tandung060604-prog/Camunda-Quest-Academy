# Day 12 — Thiết kế Capstone OCR-Assisted Bank Card Opening

## 1. Mục tiêu trong ngày

Chốt một blueprint đủ rõ để nhóm có thể bắt đầu capstone ở giai đoạn sau, nhưng **không viết OCR worker, không tích hợp model và không triển khai project trong Day 12**.

Đề tài được thiết kế:

> Trong quy trình mở thẻ ngân hàng giả lập bằng Camunda 7, người dùng tải ảnh giấy tờ định danh thử nghiệm. Python External Task Worker chạy OCR, trả trường dữ liệu và confidence. Workflow quyết định tự động tiếp tục, chuyển manual review hoặc yêu cầu upload lại.

**Thời lượng dự kiến:** 6 giờ.

## 2. Kết quả đầu ra Day 12

Cuối ngày cần có bộ hồ sơ thiết kế:

```text
docs/projects/ocr-bank-card-opening/
├── PROJECT_BRIEF.md
├── ARCHITECTURE.md
├── VARIABLE_CONTRACT.md
├── TEST_MATRIX.md
├── RISK_REGISTER.md
└── DEFINITION_OF_READY.md

camunda/day-12/
├── ocr-bank-card-opening-v0.bpmn
└── proof/
    ├── 01-scope-review.png
    ├── 02-bpmn-v0.png
    ├── 03-variable-contract.png
    └── 04-team-design-review.png

docs/reports/
└── day-12-report.md
```

Có thể tham chiếu hình kiến trúc đã tạo tại `docs/reports/assets/capstone-ocr-camunda-workflow-v2.png` nếu file đang tồn tại và đúng với scope cuối cùng.

## 3. Scope MVP phải giữ nhỏ

### Trong scope

- Một ảnh mặt trước của giấy tờ định danh **giả lập/được phép sử dụng**.
- Một process mở thẻ giả lập.
- Python External Task Worker.
- Tiền xử lý ảnh cơ bản.
- OCR bốn trường: `idNumber`, `fullName`, `dateOfBirth`, `address`.
- Confidence tổng và confidence theo trường nếu engine hỗ trợ.
- Ba kết quả: `AUTO_CONTINUE`, `MANUAL_REVIEW`, `REQUEST_REUPLOAD`.
- User Task để người kiểm tra xác nhận/sửa dữ liệu.
- 10–20 ảnh fixture synthetic/test có điều kiện khác nhau.
- Log và report không chứa ảnh/PII thật.

### Ngoài scope MVP

- Xác thực giấy tờ thật hoặc phát hiện CCCD giả.
- Face matching, liveness, NFC/chip reading.
- AML/KYC production, credit scoring hoặc quyết định cấp thẻ thật.
- Nhận dạng cả mặt trước và mặt sau trong vòng đầu.
- Mobile app, cloud deployment, microservices, message broker.
- GPU requirement, model training từ đầu hoặc MLOps pipeline.
- Lưu trữ giấy tờ thật lâu dài.

Scope này là proof of concept học tập, không phải hệ thống eKYC production.

## 4. Luồng BPMN v0

Thiết kế ở mức sau:

```text
Start
  → User Task: Upload test ID image
  → External Task: Extract ID fields with OCR
      ├─ Boundary Error OCR_INPUT_INVALID
      │    → User Task: Request reupload
      │    → loop về Upload hoặc End reupload requested
      └─ success
           → Business Rule Task: Evaluate OCR result
           → XOR: reviewDecision
                ├─ AUTO_CONTINUE
                │    → User Task: Review card application
                ├─ MANUAL_REVIEW
                │    → User Task: Verify extracted fields
                │    → XOR confirmed?
                │         ├─ Yes → Review card application
                │         └─ No  → Request reupload
                └─ REQUEST_REUPLOAD → Request reupload
  → End
```

### Định danh dự kiến

| Thành phần | Giá trị |
|---|---|
| Process key | `ocr-assisted-card-opening` |
| OCR Service Task ID | `extract_id_fields_task` |
| External Task topic | `extract-id-fields` |
| Decision ID | `ocr-review-decision` |
| Boundary error code | `OCR_INPUT_INVALID` |
| Manual review task ID | `verify_extracted_fields_task` |

Day 12 chỉ tạo BPMN v0 để review. Chưa coi diagram là production-ready và chưa cần worker chạy.

## 5. Hợp đồng dữ liệu sơ bộ

Không truyền raw image base64 trực tiếp trong process variables ở MVP nếu có thể tránh. BPMN nên truyền một reference tới file tạm đã được kiểm soát.

| Variable | Kiểu | Nguồn | Ý nghĩa |
|---|---|---|---|
| `applicationId` | String | Start/form | ID hồ sơ giả lập, dùng làm business key |
| `documentReference` | String | Upload step | Reference nội bộ tới file test, không phải public URL |
| `documentType` | String | Form | `TEST_ID_FRONT` |
| `idNumber` | String | OCR worker | Mã định danh trích xuất |
| `fullName` | String | OCR worker | Họ tên trích xuất |
| `dateOfBirth` | String | OCR worker | Ngày sinh dạng chuẩn đã thống nhất |
| `address` | String | OCR worker | Địa chỉ trích xuất |
| `fieldConfidences` | JSON/String | OCR worker | Confidence theo trường, nếu hỗ trợ |
| `overallConfidence` | Double | OCR worker | Confidence tổng chuẩn hóa `0..1` |
| `missingFields` | JSON/String | OCR worker | Danh sách trường bắt buộc thiếu |
| `ocrStatus` | String | OCR worker | `SUCCESS`, `PARTIAL`, `INVALID_INPUT`, `TECHNICAL_ERROR` |
| `reviewDecision` | String | DMN | Auto/manual/reupload |
| `reviewConfirmed` | Boolean | Human Task | Người kiểm tra xác nhận kết quả |

Trong `VARIABLE_CONTRACT.md`, mỗi variable phải có type, producer, consumer, required/optional, ví dụ hợp lệ và quy tắc không log.

## 6. Decision contract sơ bộ

Chưa chốt threshold production. Dùng giá trị lab để test và ghi rõ cần hiệu chỉnh bằng dữ liệu:

| Điều kiện | Kết quả |
|---|---|
| `ocrStatus == INVALID_INPUT` hoặc thiếu ID bắt buộc | `REQUEST_REUPLOAD` |
| Đủ trường và `overallConfidence >= 0.90` | `AUTO_CONTINUE` |
| Đủ/thiếu có thể sửa và confidence từ `0.60` đến dưới `0.90` | `MANUAL_REVIEW` |
| Confidence dưới `0.60` | `REQUEST_REUPLOAD` |

Các threshold trên là giả thuyết thiết kế, không phải accuracy claim. Khi triển khai phải đo trên test set rồi điều chỉnh.

## 7. Bộ 10 test cases bắt buộc

| Ảnh | Điều kiện | Kết quả thiết kế mong đợi |
|---|---|---|
| 001 | Ảnh sạch, font lớn | `AUTO_CONTINUE` |
| 002 | Ảnh sạch, tên dài | `AUTO_CONTINUE` |
| 003 | Xoay +3° | `AUTO_CONTINUE` |
| 004 | Xoay -5° | Auto hoặc `MANUAL_REVIEW`, xác định bằng số đo |
| 005 | Ánh sáng tối | Auto hoặc `MANUAL_REVIEW`, xác định bằng số đo |
| 006 | Contrast thấp | `MANUAL_REVIEW` |
| 007 | Gaussian blur | `MANUAL_REVIEW` |
| 008 | Biến dạng phối cảnh | `MANUAL_REVIEW` |
| 009 | Che một phần ngày sinh | `MANUAL_REVIEW` hoặc reupload nếu thiếu bắt buộc |
| 010 | Thiếu ID thử nghiệm | `REQUEST_REUPLOAD` |

Mỗi fixture phải có metadata/ground truth tách riêng để tính field accuracy. Không dùng hình do AI sinh để tuyên bố hiệu năng trên CCCD thật; dữ liệu synthetic chỉ chứng minh pipeline và workflow logic khả thi.

## 8. Kiến trúc đề xuất

```text
Browser/Jinja form
  → Academy upload boundary
  → local temporary file under ignored var/
  → Camunda process variable chứa documentReference
  → Python External Task Worker
       → input validation
       → image preprocessing
       → OCR adapter
       → field parsing/normalization
       → confidence calculation
       → complete / bpmnError / failure
  → DMN review decision
  → auto / manual review / reupload
```

Nguyên tắc:

- BPMN điều phối; worker xử lý ảnh; DMN giữ rule; human task xử lý ngoại lệ.
- OCR engine nằm sau adapter để có thể thay Pillow/Tesseract/PaddleOCR hoặc dịch vụ khác mà không đổi BPMN contract.
- File upload và output chứa PII phải nằm dưới `var/`, bị Git ignore, có retention ngắn.
- Simulation Mode vẫn là default trong Academy; Live Camunda là integration tùy cấu hình.

## 9. Lịch làm việc Day 12

### Chặng 1 — Chốt problem statement và non-goals (50 phút)

Viết `PROJECT_BRIEF.md` gồm:

- Người dùng và vấn đề.
- Demo story dài tối đa 3 phút.
- Success criteria đo được.
- In-scope/out-of-scope.
- Disclaimer: educational proof of concept, không phải eKYC thật.

### Chặng 2 — Vẽ BPMN v0 (75 phút)

1. Vẽ luồng ở mục 4.
2. Dùng đúng External Task, Boundary Error, Business Rule Task, XOR và User Tasks.
3. Validate diagram.
4. Review happy path và hai exception paths trên giấy.
5. Không viết worker để “thử nhanh” trong Day 12.

### Chặng 3 — Chốt contracts (70 phút)

Viết:

- Variable contract.
- External topic contract: input/output/error/retry/idempotency.
- Decision contract.
- File handling và retention rule.

Đây là bước quyết định việc sau này có phải đập kiến trúc hay không. Model OCR có thể thay, còn contract nên ổn định.

### Chặng 4 — Test matrix và acceptance metrics (65 phút)

Trong `TEST_MATRIX.md`:

- Ghi 10 fixtures ở mục 7.
- Thêm ground truth cho bốn trường.
- Chọn metric: exact/normalized field match, required-field completeness, route accuracy và processing time.
- Không đặt mục tiêu accuracy thiếu căn cứ. Ban đầu ghi baseline cần đo.
- Tách pipeline success khỏi OCR accuracy: workflow có thể route đúng dù OCR confidence thấp.

### Chặng 5 — Risk register (45 phút)

Tối thiểu có:

| Risk | Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Không có dữ liệu CCCD thật hợp pháp | Không đo được production accuracy | Dùng synthetic/permitted fixtures; không claim production |
| OCR tiếng Việt sai dấu | Sai field | Normalize + manual review |
| Ảnh xấu/thiếu trường | Process không đủ dữ liệu | Precheck + reupload route |
| PII lọt vào Git/log | Rủi ro bảo mật | `var/`, Git ignore, log redaction, retention |
| Worker xử lý lặp | Duplicate side effect | Business key + idempotency |
| OCR engine thay đổi | Coupling | Adapter + stable variable contract |
| Scope phình to | Không kịp demo | Giữ bốn fields, một mặt, local-only |

### Chặng 6 — Team design review và Definition of Ready (55 phút)

Review cùng nhóm/mentor nếu có:

1. Demo có kể được từ upload đến outcome trong 3 phút không?
2. Ba route có phân biệt rõ không?
3. Có dùng dữ liệu thật trái phép không?
4. Contract có đủ để một người viết BPMN và một người viết worker độc lập không?
5. Những gì phải đo trước khi điều chỉnh threshold?

Chỉ đánh dấu dự án “Ready for implementation” khi checklist mục 10 đạt. Việc implementation được lên lịch sau, không bắt đầu trong Day 12.

## 10. Definition of Ready cho capstone

- [ ] Problem statement, demo story và non-goals được nhóm thống nhất.
- [ ] BPMN v0 validate thành công.
- [ ] Process key, topic, error code và decision ID đã chốt.
- [ ] Variable contract có producer/consumer/type/security rule.
- [ ] Có 10 test cases và kế hoạch ground truth.
- [ ] Success metrics không đưa claim thiếu dữ liệu.
- [ ] Risk register có privacy, accuracy, retry và scope risks.
- [ ] Dữ liệu thật không nằm trong repository.
- [ ] Vai trò nhóm và thứ tự implementation được thống nhất.
- [ ] Chưa có code/dependency OCR được thêm trong Day 12.

## 11. Phân công gợi ý cho giai đoạn sau

Nếu nhóm có 3–4 người:

| Vai trò | Trách nhiệm chính |
|---|---|
| BPMN/DMN owner | Process model, decision table, test routes |
| Python/OCR owner | Preprocessing, OCR adapter, parsing, confidence |
| Integration owner | External Task protocol, retry/error, variable mapping |
| QA/report owner | Fixtures, ground truth, metrics, proof và demo report |

Một người có thể kiêm nhiều vai trò, nhưng mỗi artifact phải có một owner rõ ràng.

## 12. Day 12 report

`docs/reports/day-12-report.md` chỉ cần ngắn:

- Đề tài và scope MVP đã chốt.
- Kiến trúc và contracts đã thiết kế.
- Bằng chứng BPMN/test matrix/review.
- Rủi ro lớn nhất và cách giảm thiểu.
- Trạng thái: `DESIGN READY` hoặc `NEEDS REVISION`; không ghi `PROJECT COMPLETED`.
