# Day 09 — Spring Boot và Java Delegate (Isolated Lab)

## 1. Mục tiêu trong ngày

Hiểu cách Java Delegate chạy bên trong Camunda process engine và so sánh nó với Python External Task Worker đã làm ở Day 08.

Day 09 là **lab tùy điều kiện, tách biệt khỏi repository Academy**. Repository này bắt buộc dùng Python-only, vì vậy không được thêm Java, Maven, Spring Boot hoặc Camunda Java dependencies vào đây.

**Thời lượng dự kiến:**

- Track A — có sẵn Java/Maven tương thích: 6 giờ 30 phút.
- Track B — thiếu toolchain: 3 giờ 30 phút học, thiết kế và ghi bằng chứng; phần runtime đánh dấu `BLOCKED` rõ ràng.

## 2. Quy tắc tương thích bắt buộc

### Repository Academy

- Vẫn ở `D:\AI Vin Thực Chiến\Side Project\camundai-instruction`.
- Không tạo `pom.xml`, `.java`, `.jar`, `target/` hoặc Spring configuration trong repo.
- Chỉ lưu plan/report/ảnh proof cần thiết; không copy toàn bộ project Java vào repo.

### Lab Spring Boot bên ngoài

Nếu toolchain đã có sẵn, dùng thư mục:

```text
C:\Camunda\practice\day-09-springboot\
```

Đây là lab học tập độc lập, không phải runtime của Academy app. Không cấu hình nó dùng SQLite của Academy hoặc chung database với Camunda Run.

### Preflight trước khi chọn track

Chạy các lệnh chỉ đọc:

```powershell
java -version
javac -version
mvn -version
```

Chọn:

- **Track A:** cả JDK và Maven đều chạy, phiên bản phù hợp với tutorial Camunda 7 đang theo.
- **Track B:** thiếu một công cụ hoặc có lỗi tương thích. Không tự động cài global và không thay đổi PATH chỉ để ép hoàn thành lab.

Ghi kết quả preflight vào report, che username/path cá nhân nếu cần.

## 3. Kiến thức bắt buộc cho cả hai track

Đọc:

- [Camunda 7 Spring Boot Getting Started](https://docs.camunda.org/get-started/spring-boot/).
- [Java Delegate Service Task](https://docs.camunda.org/get-started/spring/service-task/).

Tạo bảng so sánh trong report:

| Tiêu chí | Java Delegate | Python External Task Worker |
|---|---|---|
| Vị trí chạy | Trong JVM/process engine | Process riêng ngoài engine |
| Giao tiếp | Java API/delegate context | REST External Task protocol |
| Coupling | Chặt với engine/deployment | Lỏng hơn, độc lập ngôn ngữ |
| Failure kỹ thuật | Exception/job retry tùy async | `failure`, retries, incident |
| Business error | BPMN error từ delegate | Endpoint `bpmnError` |
| Phù hợp capstone OCR Python | Không phải lựa chọn chính | Lựa chọn chính |

Kết luận dự kiến: Java Delegate đáng học vì phổ biến trong hệ sinh thái Camunda 7, nhưng OCR capstone vẫn dùng Python External Task để tái sử dụng thư viện AI/Python và tách tải xử lý khỏi engine.

## 4. Bài toán lab

Process đơn giản:

```text
Start
  → Service Task: Validate request amount
  → XOR: Validation result
      ├─ ACCEPTED → User Task: Review accepted request → End
      └─ REJECTED → User Task: Review rejected request → End
```

Hợp đồng delegate:

| Trường | Giá trị |
|---|---|
| Process key | `day-09-request-validation` |
| Service Task ID | `validate_request_amount_task` |
| Delegate bean | `requestValidationDelegate` |
| Input | `requestAmount` kiểu Long |
| Output | `validationResult` kiểu String |
| Rule lab | `requestAmount <= 100000000` → `ACCEPTED`; còn lại → `REJECTED` |

Không coi rule này là chính sách ngân hàng thật; đây chỉ là dữ liệu giáo dục.

## 5. Track A — Full runtime lab

### Chặng A1 — Scaffold có kiểm soát (60 phút)

1. Làm theo official Spring Boot quickstart trong thư mục lab ngoài repo.
2. Chọn đúng Camunda 7 version tương thích với JDK hiện có; ghi version vào README lab.
3. Dùng H2 embedded của tutorial cho lab, không kết nối SQLite Academy.
4. Đổi server port sang `8081` nếu Camunda Run đang dùng `8080`.
5. Không đưa credential thật vào Git hoặc ảnh proof.

Checkpoint: ứng dụng start được và endpoint/webapp của lab mở ở port riêng.

### Chặng A2 — Tạo Java Delegate (75 phút)

Delegate cần:

1. Implement `JavaDelegate`.
2. Được đăng ký thành Spring bean `requestValidationDelegate`.
3. Đọc `requestAmount` từ `DelegateExecution`.
4. Kiểm tra null/type trước khi áp rule.
5. Set `validationResult` thành `ACCEPTED` hoặc `REJECTED`.
6. Dùng logger; không dùng `System.out.println` làm cơ chế quan sát chính.

Không đặt logic lớn trong delegate. Nếu rule phức tạp hơn, delegate nên gọi service riêng; Day 11 sẽ đưa rule sang DMN.

### Chặng A3 — Model BPMN và wiring (60 phút)

1. Vẽ process theo hợp đồng ở mục 4.
2. Service Task implementation dùng Delegate Expression `${requestValidationDelegate}`.
3. Gateway kiểm tra `validationResult`.
4. Validate diagram và deploy bằng cơ chế của Spring Boot tutorial.
5. Xác nhận không deploy nhầm sang Camunda Run port `8080`.

### Chặng A4 — Test và proof (90 phút)

| Case | Input | Kết quả mong đợi |
|---|---:|---|
| D09-01 | `50000000` | `ACCEPTED` |
| D09-02 | `100000000` | `ACCEPTED` tại boundary |
| D09-03 | `100000001` | `REJECTED` |
| D09-04 | Thiếu `requestAmount` | Lỗi được ghi rõ, không route âm thầm |

Ưu tiên có unit test cho rule/service thuần. Integration proof cần thể hiện:

- Version Java/Maven/Camunda.
- Application chạy ở port riêng.
- Delegate được gọi.
- Hai route ACCEPTED/REJECTED đúng.

### Chặng A5 — Tổng kết (45 phút)

Viết report và trả lời:

- Delegate chạy ở transaction nào?
- Nếu delegate gọi API chậm thì ảnh hưởng engine ra sao?
- Khi nào nên dùng `asyncBefore`?
- Vì sao capstone OCR không nên nhúng model trực tiếp vào Java Delegate?

## 6. Track B — Không có Java/Maven phù hợp

Track B vẫn tạo learning evidence, nhưng không giả vờ đã chạy runtime:

### Chặng B1 — Preflight và ghi blocker (30 phút)

Ghi chính xác lệnh, output lỗi và công cụ thiếu. Trạng thái phần runtime là `BLOCKED`, không phải `DONE`.

### Chặng B2 — Model BPMN (60 phút)

Vẽ process trong Camunda Modeler và cấu hình Service Task bằng Delegate Expression `${requestValidationDelegate}`. Chụp Properties Panel để chứng minh hiểu wiring.

### Chặng B3 — Pseudocode và contract (60 phút)

Trong report, viết pseudocode tối đa 25 dòng mô tả:

```text
execute(execution)
  amount = read requestAmount
  validate missing/type
  result = amount <= threshold ? ACCEPTED : REJECTED
  set validationResult
```

Không thêm file Java giả không chạy được vào repository.

### Chặng B4 — So sánh kiến trúc và review (60 phút)

Hoàn thiện bảng Java Delegate vs External Task, mô tả transaction boundary và xác định các bước cần có nếu sau này được cấp toolchain.

## 7. Sản phẩm lưu trong repository Academy

Chỉ lưu:

```text
camunda/day-09/
├── request-validation-delegate.bpmn
└── proof/
    ├── 01-toolchain-preflight.png
    ├── 02-modeler-delegate-expression.png
    ├── 03-runtime-or-blocker.png
    └── 04-result-or-architecture-review.png

docs/reports/
└── day-09-report.md
```

Nếu dùng Track A, source Java vẫn ở `C:\Camunda\practice\day-09-springboot`; report có thể ghi đường dẫn local và commit/hash riêng nếu lab đó là một repository riêng, nhưng không copy build output.

## 8. Definition of Done

### Phần bắt buộc

- [ ] Đã chạy và ghi preflight Java/Javac/Maven.
- [ ] BPMN có Delegate Expression đúng và validate thành công.
- [ ] Mô tả đúng input/output contract của delegate.
- [ ] So sánh được Java Delegate với Python External Task Worker.
- [ ] Nêu rõ track đã chọn; không báo runtime thành công nếu thực tế bị block.
- [ ] Report có proof và kết luận công nghệ cho capstone.

### Chỉ áp dụng Track A

- [ ] Spring Boot lab chạy ngoài repo ở port riêng.
- [ ] Delegate xử lý đúng ba boundary inputs.
- [ ] Missing input tạo lỗi quan sát được.
- [ ] Có test hoặc bằng chứng runtime đủ để mentor tái kiểm tra.

## 9. Cầu nối sang Day 10

Day 10 học transaction boundary, async continuation, job retries, BPMN Error và incident. Thực hành chính sẽ tiếp tục bằng Python External Task để mọi người đều chạy được; Track A của Day 09 chỉ là nhánh bổ sung nếu Java lab sẵn sàng.
