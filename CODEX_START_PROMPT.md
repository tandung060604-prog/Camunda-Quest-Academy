# Prompt khởi động dành cho Codex

Bạn đang làm việc trong repository **Camunda Quest Academy**.

Hãy xây dựng một website học **Camunda 7.24 LTS** chạy local theo phong cách học mà chơi, giúp người mới đi từ kiến thức BPMN cơ bản đến khả năng tự xây dựng, giải thích và kiểm thử một workflow Camunda 7 hoàn chỉnh. Cuối khóa, người học hoàn thành mini project **Smart Lab Purchase Approval** và nhận chứng chỉ hoàn thành được tạo dưới dạng PDF.

## 1. Bắt buộc đọc trước khi làm

Đọc theo đúng thứ tự:

1. `AGENTS.md`
2. `docs/CONTEXT_INDEX.md`
3. `docs/PROJECT_SNAPSHOT.md`
4. `docs/plans/active/MVP_EXECUTION_PLAN.md`
5. Các tài liệu source of truth được map cho milestone hiện tại
6. Nested `AGENTS.md` gần khu vực sắp sửa nhất

Không quét toàn bộ repository theo mặc định.

## 2. Ràng buộc môi trường tuyệt đối

- Chỉ sử dụng Python cho application runtime.
- Tạo `.venv` ngay trong repository.
- Mọi Python dependency phải được cài trong `.venv`.
- Không cài package global.
- Không dùng Conda, Poetry, Pipenv, Docker, Kubernetes, Redis, PostgreSQL hoặc dịch vụ cloud.
- Không dùng Node.js, npm, pnpm, yarn, React, Vue hoặc JavaScript bundler.
- Frontend sử dụng Jinja2, HTML semantic, CSS thuần và vanilla JavaScript.
- Database sử dụng SQLite.
- Không tự động tải hoặc chạy Camunda engine.
- Simulation Mode là mặc định và phải hoạt động độc lập.
- Live Camunda 7 Mode chỉ là adapter REST tùy chọn, tắt khi chưa cấu hình.
- Không thêm Java runtime hoặc Java build pipeline vào website; các khái niệm Java Delegate chỉ được học qua giải thích và mô phỏng.
- Ưu tiên Python standard library.
- Chỉ thêm dependency khi thật sự cần và ghi lý do trong execution plan.
- Không dùng thư viện nặng nếu có giải pháp nhẹ hơn.

## 3. Dependency budget

Bắt đầu với tập dependency nhỏ:

Runtime đề xuất:

```text
fastapi
uvicorn
jinja2
sqlalchemy
pydantic-settings
python-multipart
httpx
reportlab
qrcode
pillow
```

Development đề xuất:

```text
pytest
pytest-asyncio
ruff
mypy
```

Không thêm dependency ngoài danh sách nếu chưa:

1. Tìm giải pháp bằng standard library.
2. Kiểm tra dependency hiện có.
3. Ghi rõ lý do.
4. Xác nhận package không kéo theo hạ tầng nặng.

## 4. Mục tiêu chức năng

Website phải có:

- Onboarding và local learner profile.
- Dashboard.
- Bản đồ 12 vùng học.
- Lesson reader.
- Quiz có feedback nhiều cấp.
- Lab theo từng module.
- XP, level, badge, quest và streak.
- BPMN learning playground nhẹ.
- Expression playground cho subset Unified EL/JUEL dùng trong bài BPMN.
- FEEL playground giới hạn cho bài DMN, với phạm vi hỗ trợ được công bố rõ.
- DMN decision-table simulator.
- Workflow token simulator.
- Mini project cuối khóa.
- Final assessment.
- Backend xác minh điều kiện cấp chứng chỉ.
- PDF certificate và trang verify.
- Simulation Mode không cần Camunda.
- Optional Live Camunda 7 `engine-rest` health check và REST adapter.

Không tạo landing page giả hoặc màn hình chỉ để trình diễn.

## 5. Mục tiêu đào tạo

Sau khi hoàn thành, người học phải chứng minh được:

- Hiểu BPM và workflow orchestration.
- Phân tích As-Is và To-Be.
- Chọn đúng BPMN element.
- Dùng gateway đúng ngữ nghĩa.
- Hiểu variables, scope, mapping, Unified EL/JUEL cho BPMN và FEEL cho DMN.
- Hiểu User Task, Forms và Tasklist.
- Hiểu Service Task, Java Delegate và External Task worker.
- Hiểu timer, message correlation và boundary event.
- Phân biệt business error với technical error.
- Hiểu Job Executor, retry, incident và Cockpit.
- Xây DMN decision table.
- Viết test case cho workflow.
- Hoàn thành Smart Lab Purchase Approval.

Không tuyên bố đây là chứng chỉ Camunda chính thức.

## 6. Mini project cuối khóa

Tên: **Smart Lab Purchase Approval**

Luồng bắt buộc:

```text
Submit Request
→ Validate Request
→ Determine Approval Level
→ Manager Approval
→ Finance Approval when required
→ Request Vendor Quotation
→ Wait for Vendor Message
→ Handle Timeout
→ Persist Result
→ Send Notification
→ End
```

Phải đánh giá:

- Process discovery.
- BPMN design.
- Variables.
- Forms.
- Unified EL/JUEL conditions và FEEL trong DMN.
- DMN.
- Java Delegate hoặc External Task worker design.
- Message correlation.
- Timeout.
- Error handling.
- Automated test thinking.
- Final explanation.

## 7. Chứng chỉ

Chỉ cấp chứng chỉ khi backend xác minh:

- Hoàn thành 100% bài bắt buộc.
- Quiz average từ 80%.
- Hoàn thành lab bắt buộc.
- Final assessment từ 80%.
- Capstone đạt từ 80%.
- Tổng điểm từ 80%.

Certificate gồm:

- Learner name.
- Course name.
- Completion date.
- Final score.
- Classification.
- Certificate ID.
- Verification hash.
- QR code.
- Skills.
- Capstone name.
- Disclaimer.

## 8. Cách triển khai

Thực hiện đúng `docs/plans/active/MVP_EXECUTION_PLAN.md`.

Trước milestone đầu tiên:

1. Kiểm tra repository hiện tại.
2. Không xóa các file project-memory.
3. Tạo source layout tối thiểu.
4. Tạo `.gitignore`.
5. Tạo `.env.example`.
6. Tạo `requirements.txt` và `requirements-dev.txt`.
7. Tạo scripts thiết lập nhẹ cho Windows và Linux/macOS.
8. Tạo `.venv`, nhưng không commit.
9. Cài dependency vào `.venv`.
10. Chạy một FastAPI health endpoint đầu tiên.

Sau mỗi milestone:

- Chạy validation nhỏ nhất.
- Sửa lỗi trước khi tiếp tục.
- Cập nhật progress trong active plan.
- Cập nhật `CURRENT_STATE.md`.
- Không mở rộng scope.

## 9. Tiêu chí chất lượng

- Source code tổ chức theo domain.
- Route handler mỏng.
- Business logic nằm trong service.
- Template không chứa logic phức tạp.
- Không có file khổng lồ chứa nhiều domain.
- Không hard-code secret.
- Không trả đáp án quiz trước submit.
- Backend tự tính XP và certificate eligibility.
- Không dùng `eval()` với dữ liệu người dùng.
- Không thực thi code người dùng trên host.
- Có loading, empty và error state.
- Có keyboard accessibility.
- Có reduced-motion setting.
- Không autoplay âm thanh.
- Không có button giả.
- Không có lorem ipsum.

## 10. Kết quả Codex phải báo cáo sau mỗi milestone

```text
Milestone:
Files changed:
Behavior delivered:
Validation executed:
Validation result:
Documentation updated:
Known limitations:
Next milestone:
```

## 11. Bắt đầu ngay

Bắt đầu với **Milestone 0 — Bootstrap nhẹ và repository hygiene** trong execution plan.

Không chỉ giải thích. Hãy tạo file, thiết lập `.venv`, cài dependency tối thiểu, chạy ứng dụng, chạy validation và sửa lỗi cho đến khi milestone đạt acceptance criteria.
