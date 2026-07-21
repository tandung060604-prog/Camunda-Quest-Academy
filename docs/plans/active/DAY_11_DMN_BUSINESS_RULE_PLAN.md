# Day 11 — DMN và Business Rule Task

## 1. Mục tiêu trong ngày

Tách một quyết định nghiệp vụ khỏi gateway/code thành bảng quyết định DMN, gọi bảng đó từ BPMN Business Rule Task và kiểm tra các boundary values.

Sau Day 11, bạn cần:

- Hiểu input, output, rule, hit policy và FEEL unary tests.
- Deploy BPMN và DMN cùng nhau.
- Map kết quả DMN thành process variable.
- Test được các khoảng giá trị và ranh giới, không chỉ happy path.
- Giải thích khi nào nên dùng DMN thay vì chuỗi gateway hoặc `if/else` trong worker.

**Thời lượng dự kiến:** 6 giờ 15 phút.

## 2. Tài liệu chính thức

Thực hành theo [Camunda 7 Decision Automation Quickstart](https://docs.camunda.org/get-started/quick-start/decision-automation/).

Ghi lại bốn khái niệm:

- Decision ID là contract BPMN dùng để tham chiếu DMN.
- Hit policy quyết định số rule được phép match và cách tổng hợp kết quả.
- FEEL unary tests mô tả điều kiện trong input entries.
- Result mapping quyết định hình dạng variable mà BPMN nhận được.

## 3. Bài toán thực hành

Phân luồng hồ sơ giả lập theo `riskScore`:

| Khoảng điểm | Decision output | Route |
|---|---|---|
| Nhỏ hơn 30 | `AUTO_APPROVE` | Tự động chấp thuận lab |
| Từ 30 đến 70 | `HUMAN_REVIEW` | Người dùng review |
| Lớn hơn 70 | `REJECT` | Từ chối lab |

Đây là rule giáo dục, không phải chính sách chấm điểm tín dụng hoặc ngân hàng thật.

## 4. Sản phẩm cần tạo

```text
camunda/day-11/
├── document-risk-routing.bpmn
├── document-risk.dmn
├── README.md
└── proof/
    ├── 01-dmn-table.png
    ├── 02-business-rule-properties.png
    ├── 03-auto-approve-result.png
    ├── 04-human-review-result.png
    └── 05-reject-and-history.png

docs/reports/
└── day-11-report.md
```

## 5. Hợp đồng BPMN–DMN

### DMN

| Trường | Giá trị |
|---|---|
| Decision ID | `document-risk-decision` |
| Decision name | `Document Risk Decision` |
| Hit policy | `UNIQUE` |
| Input expression | `riskScore` |
| Input type | `long` |
| Output name | `decision` |
| Output type | `string` |

Rules:

| Input entry | Output entry |
|---|---|
| `< 30` | `"AUTO_APPROVE"` |
| `[30..70]` | `"HUMAN_REVIEW"` |
| `> 70` | `"REJECT"` |

### BPMN

| Thành phần | Giá trị |
|---|---|
| Process key | `day-11-document-risk-routing` |
| Business Rule Task ID | `evaluate_document_risk_task` |
| Decision reference | `document-risk-decision` |
| Result variable | `riskDecision` |
| Map decision result | `singleEntry` |
| Gateway ID | `risk_decision_gateway` |

Gateway routes:

- `${riskDecision == 'AUTO_APPROVE'}`.
- `${riskDecision == 'HUMAN_REVIEW'}`.
- `${riskDecision == 'REJECT'}`.

Không tạo một default flow che giấu output lạ. Nếu dùng default để process không kẹt, route mặc định phải tới task điều tra “Unknown decision”, không được auto-approve.

## 6. Lịch thực hành chi tiết

### Chặng 1 — Học và phác thảo decision (45 phút)

1. Viết rule bằng ngôn ngữ tự nhiên.
2. Xác định input/output types.
3. Kiểm tra ba khoảng không overlap và không có gap.
4. Giải thích vì sao `UNIQUE` phù hợp.
5. Liệt kê boundary inputs: `29`, `30`, `70`, `71`.

Checkpoint: với mọi số nguyên hợp lệ chỉ đúng một rule.

### Chặng 2 — Tạo DMN (65 phút)

1. Tạo `document-risk.dmn` trong Modeler.
2. Đặt Decision ID chính xác; không dùng display name làm reference.
3. Cấu hình input/output types.
4. Nhập ba rules và validate.
5. Dùng built-in test/evaluation nếu phiên bản Modeler hỗ trợ; nếu không, test sau khi deploy.
6. Chụp toàn bộ decision table đọc được rõ ràng.

### Chặng 3 — Tạo BPMN Business Rule Task (70 phút)

Process đề xuất:

```text
Start
  → Business Rule Task: Evaluate document risk
  → XOR: riskDecision
      ├─ AUTO_APPROVE → End auto approved
      ├─ HUMAN_REVIEW → User Task: Review application → End reviewed
      └─ REJECT → User Task: Notify rejection → End rejected
```

1. Cấu hình Decision Ref và result mapping theo hợp đồng.
2. Tạo gateway conditions chính xác về kiểu String.
3. Validate BPMN.
4. Deploy BPMN và DMN trong cùng deployment để tránh thiếu decision definition.

### Chặng 4 — Test decision và boundary values (100 phút)

Chạy tối thiểu:

| Case | `riskScore` | Mong đợi |
|---|---:|---|
| D11-01 | 10 | `AUTO_APPROVE` |
| D11-02 | 29 | `AUTO_APPROVE` |
| D11-03 | 30 | `HUMAN_REVIEW` |
| D11-04 | 50 | `HUMAN_REVIEW` |
| D11-05 | 70 | `HUMAN_REVIEW` |
| D11-06 | 71 | `REJECT` |
| D11-07 | 90 | `REJECT` |
| D11-08 | Thiếu `riskScore` | Lỗi quan sát được; không auto-approve |
| D11-09 | `riskScore` sai kiểu | Lỗi contract rõ ràng |

Với mỗi nhóm route, kiểm tra:

- `riskDecision` trong process variables.
- Activity mà token đang/đã đi qua.
- Decision instance trong Cockpit/history nếu edition hỗ trợ hiển thị.

Không cần chụp cả chín cases; ảnh proof phải bao quát ba route, còn kết quả đầy đủ ghi trong bảng report.

### Chặng 5 — REST evaluation tùy chọn (45 phút)

Nếu muốn củng cố contract, dùng Decision Definition REST API để evaluate DMN trực tiếp. Luôn query đúng decision key/version trước, không hard-code deployment ID cũ.

Mục tiêu của phần này là phân biệt:

- Test decision độc lập.
- Test integration BPMN gọi decision.

Một decision pass độc lập chưa đủ chứng minh BPMN mapping và gateway đúng.

### Chặng 6 — Report và reflection (50 phút)

Report trả lời ngắn:

1. DMN tốt hơn hard-coded `if/else` ở điểm nào?
2. UNIQUE hit policy bảo vệ rule table ra sao?
3. Boundary-value testing phát hiện loại lỗi nào?
4. Trong capstone OCR, confidence có thể được đưa vào DMN để quyết định Auto/Manual/Reupload như thế nào?

## 7. Lỗi thường gặp

- `no decision definition deployed`: Decision Ref sai hoặc DMN chưa được deploy.
- Nhiều rules cùng match với UNIQUE: interval overlap.
- Không rule nào match: có gap hoặc input null/sai kiểu.
- `riskDecision` có cấu trúc khác dự kiến: result mapping không phải `singleEntry`.
- Gateway không match: output có quote/space khác hoặc variable name sai.
- Sửa DMN nhưng instance vẫn dùng version cũ: kiểm tra deployment/version đang được BPMN gọi.

## 8. Definition of Done

- [ ] DMN có đúng Decision ID, types, UNIQUE và ba rules không overlap/gap.
- [ ] BPMN Business Rule Task gọi đúng decision và map `singleEntry`.
- [ ] Ba route chính hoạt động.
- [ ] Bốn boundary values `29/30/70/71` đúng.
- [ ] Missing/wrong-type input không bị auto-approve.
- [ ] Có proof cho DMN, task configuration và ba kết quả.
- [ ] Report nêu kiến thức, test evidence và ứng dụng cho capstone.

## 9. Cầu nối sang Day 12

Day 12 sẽ dùng chính pattern này để thiết kế decision contract cho capstone: OCR worker trả trường dữ liệu và confidence; DMN hoặc gateway quyết định tự động tiếp tục, manual review hay yêu cầu upload lại. Day 12 chỉ thiết kế, chưa tích hợp OCR.
