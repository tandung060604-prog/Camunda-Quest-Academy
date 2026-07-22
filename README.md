# Camunda Quest Academy

Camunda Quest Academy là một ứng dụng học **Camunda 7.24 LTS** chạy hoàn toàn
trên máy cá nhân. Dự án kết hợp bài học BPMN, quiz, mô phỏng workflow, lộ trình
thực hành 14 chặng, gamification, capstone và chứng nhận hoàn thành khóa học.

Ứng dụng được thiết kế theo hướng **local-first, nhẹ, dễ chạy và phù hợp với
người mới**. Toàn bộ hành trình mặc định hoạt động bằng Simulation Mode; người
dùng không cần cài Camunda Engine, Java, Docker hoặc Node.js để bắt đầu học.

> Đây là nền tảng học tập độc lập, không phải sản phẩm hoặc chứng chỉ chính thức
> của Camunda.

## Trạng thái dự án

- MVP và bản mở rộng Practice/Quiz/Project Showcase đã hoàn thành.
- 12 module, 45 bài học và 120 câu hỏi quiz đã được kiểm tra nội dung.
- 14 chặng thực hành có cơ chế nộp bằng chứng và mentor/admin review.
- Lab cũ vẫn được giữ làm bài luyện tập tùy chọn, không chặn tiến độ khóa học.
- Assessment policy v2 và hành trình cấp chứng nhận PDF đã hoạt động.
- OCR Bank Card Opening hiện là project showcase, chưa nhúng OCR runtime vào app.
- Bộ kiểm tra hiện tại: **78 tests pass**, Ruff, MyPy, content validation và
  smoke test đều pass.

Chi tiết cập nhật mới nhất nằm tại
[`docs/status/CURRENT_STATE.md`](docs/status/CURRENT_STATE.md).

## Mục tiêu

Dự án giúp người học:

- hiểu BPM, BPMN và vai trò của workflow orchestration;
- phân biệt mô hình BPMN với process instance đang chạy;
- sử dụng Events, Tasks, Gateways, Variables, Forms và DMN;
- hiểu External Task, Java Delegate, Job Executor, retry và incident;
- luyện REST API và tư duy tích hợp Camunda 7;
- thiết kế, kiểm thử và giải thích một workflow hoàn chỉnh;
- lưu lại tiến độ, XP, badge và bằng chứng học tập trên máy cá nhân;
- hoàn thành capstone và nhận chứng nhận nội bộ có mã xác minh.

## Tính năng chính

| Nhóm | Chức năng |
|---|---|
| Học thuật | 12 module, 45 bài học, glossary và learning map có prerequisite |
| Quiz | 120 câu hỏi, đúng 10 câu/module, chấm điểm backend và feedback bốn cấp |
| Practice Track | 14 chặng có prerequisite, proof HTTPS và mentor/admin review |
| Lab | 15 lab tùy chọn với validator và hint được kiểm soát ở backend |
| Simulation | BPMN trainer, workflow trace, JUEL/FEEL subset, DMN và incident simulator |
| Gamification | XP, 6 level, 6 cảnh giới tu vi, badge, quest, streak và scholarly artifacts |
| Capstone | Smart Lab Purchase Approval gồm 8 milestone và rubric 100 điểm |
| Assessment | Quiz, practice, boss challenge, final assessment và capstone |
| Certificate | PDF một trang, QR verification, HMAC và trạng thái valid/revoked |
| Quản trị | Dashboard riêng, leaderboard cục bộ, thống kê và hàng chờ review practice |
| Project Showcase | Hồ sơ dự án OCR mở thẻ ngân hàng, workflow, milestone và test matrix |
| Camunda REST | Adapter tùy chọn, tắt mặc định, có timeout và không giả lập kết nối thành công |

Mọi điểm số, trạng thái hoàn thành, XP và quyền mở khóa đều do backend quyết
định. Trình duyệt không được tự gửi tổng XP hoặc tự đánh dấu bài thực hành là
`passed`.

## Nội dung khóa học

| Module | Chủ đề chính |
|---:|---|
| 0 | Orientation, Camunda 7, Process Engine, Tasklist, Cockpit và Simulation Mode |
| 1 | BPM, As-Is, To-Be, actor, happy path và exception path |
| 2 | BPMN Events, Tasks, Sequence Flow, Pool, Lane và Subprocess |
| 3 | Exclusive, Parallel, Inclusive, Event-based Gateway và deadlock |
| 4 | Process Variables, scope, mapping, Unified EL/JUEL và FEEL |
| 5 | User Task, assignee, candidate group, Tasklist và Forms |
| 6 | Service Task, Java Delegate, External Task và worker lifecycle |
| 7 | Timer, Message, correlation, Boundary Event và timeout |
| 8 | Async continuation, Job Executor, BPMN Error, retry và incident |
| 9 | DMN, hit policy, FEEL unary test và Business Rule Task |
| 10 | `engine-rest`, deployment, process start, message và External Task API |
| 11 | Testing, observability, versioning và production readiness |

Sau 12 module, người học tiếp tục với:

1. 14 chặng thực hành Camunda 7 có mentor review.
2. Ba boss challenge.
3. Final assessment.
4. Capstone **Smart Lab Purchase Approval**.
5. Chứng nhận hoàn thành khóa học nếu đủ điều kiện.

## Lộ trình thực hành 14 chặng

Practice Track là một hành trình độc lập song song với curriculum. “Day” là đơn
vị bài học theo thứ tự, không phải deadline theo ngày lịch. Người học không bị
trừ XP hoặc mất streak khi hoàn thành chậm hơn 14 ngày.

Luồng xử lý một chặng:

```text
Đọc nhiệm vụ
→ thực hành trên Camunda/Modeler/repository phù hợp
→ gửi tóm tắt và tối đa 10 HTTPS evidence references
→ mentor/admin review
→ passed hoặc changes_requested
→ backend cấp XP một lần khi passed
```

- Mỗi chặng được duyệt đạt: **100 XP**.
- Hoàn thành đủ 14 chặng: thưởng thêm **300 XP**.
- Day sau chỉ mở khi Day trước đã được duyệt đạt.
- App không nhận binary upload và không lưu ảnh CCCD thật.
- Proof nên là Git commit, GitHub file, ảnh báo cáo đã lưu bên ngoài hoặc URL
  HTTPS có thể truy vết.

Nội dung Practice Track nằm tại [`content/practice/`](content/practice/).

## Public practice track

Phiên bản landing page public-safe của lộ trình nằm tại
[`public-track/`](public-track/). Site tĩnh này chỉ công bố overview, roadmap
và link source đã chọn lọc; không xuất bản Academy local runtime, database hoặc
toàn bộ thư mục `docs/`. Hướng dẫn viết series và kiểm tra privacy nằm tại
[`docs/PUBLIC_TRACK_PUBLICATION_GUIDE.md`](docs/PUBLIC_TRACK_PUBLICATION_GUIDE.md).

## Quiz và feedback

Mỗi module có đúng 10 câu hỏi:

- 3 câu `foundation`;
- 5 câu `scenario`;
- 2 câu `debugging`.

Validator sẽ từ chối content nếu một quiz không đúng tỷ lệ trên hoặc toàn khóa
không đủ 120 câu. Correct answer, explanation và private feedback không xuất
hiện trong public curriculum API.

Feedback khi trả lời sai được mở dần:

1. Giải thích misconception.
2. Đưa conceptual hint.
3. Cho similar example.
4. Hiển thị full solution.

## Gamification

### Cách nhận XP

| Hoạt động | XP |
|---|---:|
| Hoàn thành required lesson | 20 |
| Mỗi câu quiz đúng lần đầu | 10 |
| Lần đầu vượt qua một quiz | 40 bonus |
| Hoàn thành optional lab | 100 |
| Hoàn thành lab không dùng hint | 30 bonus |
| Practice stage được admin xác minh | 100 |
| Hoàn thành 14 practice stage | 300 bonus |
| Hoàn thành boss challenge | 300 |
| Hoàn thành capstone | 1000 |

XP sử dụng unique ledger nên thao tác lặp lại không tạo phần thưởng trùng.

### Level

| Level | Tên | XP tối thiểu |
|---:|---|---:|
| 1 | Process Explorer | 0 |
| 2 | BPMN Apprentice | 120 |
| 3 | Workflow Builder | 300 |
| 4 | Automation Engineer | 600 |
| 5 | Process Orchestrator | 1000 |
| 6 | Camunda Practitioner | 1600 |

Giao diện còn biểu diễn hành trình tu vi từ **Khai Mạch** đến **Hóa Thần**.
Khác với level chỉ dựa trên XP, đột phá cảnh giới yêu cầu cả XP và module mastery
tương ứng. Người dùng không thể chỉ cày XP để bỏ qua kiến thức bắt buộc.

## Assessment và chứng nhận

### Trọng số Assessment Policy v2

| Thành phần | Trọng số |
|---|---:|
| Quiz | 30% |
| Practice Track 14 chặng | 25% |
| Boss challenge | 15% |
| Final assessment | 10% |
| Smart Lab capstone | 20% |
| **Tổng** | **100%** |

Điều kiện nhận chứng nhận:

- hoàn thành 100% required lessons;
- điểm quiz trung bình từ 80%;
- cả 14 practice stage đều được review `passed` với điểm từ 80%;
- final assessment từ 80%;
- capstone từ 80% và đủ mandatory checks;
- weighted score cuối cùng từ 80%.

Chứng nhận được tạo dưới dạng PDF trong `var/certificates/`, có QR dẫn tới trang
xác minh cục bộ. Chứng nhận cũ vẫn được xác minh theo policy snapshot tương ứng.

## Project Showcase: OCR Bank Card Opening

Academy có trang giới thiệu đề tài mở thẻ ngân hàng với OCR:

```text
Khách hàng cung cấp ảnh thẻ thử nghiệm
→ Camunda tạo External Task
→ Python OCR Worker xử lý ở repository độc lập
→ trả process variables và confidence
→ Auto Continue / Manual Review / Request Reupload
```

![Workflow Camunda và OCR](app/web/static/images/ocr-bank-card-opening.webp)

Ranh giới hiện tại:

- Academy chỉ trình bày bài toán, workflow, kiến trúc, milestone, acceptance và
  test matrix.
- Không có OCR model, Python OCR Worker hoặc ảnh định danh trong runtime Academy.
- Không có upload CCCD, background worker hoặc network probe tới repository ngoài.
- Link repository/demo chỉ xuất hiện khi được cấu hình bằng URL HTTPS công khai.
- Source code và runtime OCR sẽ nằm trong repository dự án độc lập.

Trang showcase: `/projects/ocr-bank-card-opening`.

## Kiến trúc

Dự án là một modular monolith chạy bằng một Python process:

```mermaid
flowchart TD
    B["Trình duyệt"] --> W["Jinja2 HTML + Vanilla JavaScript + CSS"]
    W --> F["FastAPI"]
    F --> R["Web routes / JSON API"]
    R --> D["Domain services"]
    D --> S["SQLite"]
    D --> C["YAML / JSON / Markdown content"]
    D --> M["Simulation engine"]
    D --> P["PDF certificate generator"]
    D -. "tùy chọn" .-> E["Camunda 7 engine-rest"]
```

### Công nghệ

- Python 3.11 trở lên;
- FastAPI và Uvicorn;
- Jinja2 server-rendered templates;
- SQLAlchemy và SQLite;
- vanilla JavaScript và CSS thuần;
- PyYAML cho curriculum content;
- ReportLab và `qrcode` cho chứng nhận PDF;
- pytest, Ruff và MyPy cho chất lượng mã nguồn.

Không sử dụng Docker, Conda, Redis, PostgreSQL, Node.js, npm, React, Vue hoặc
JavaScript build pipeline.

## Cài đặt nhanh

### Yêu cầu

- Python 3.11+;
- Git;
- trình duyệt hiện đại.

Mọi Python package phải được cài trong `.venv` của dự án, không cài global.

### Windows PowerShell

```powershell
git clone https://github.com/tandung060604-prog/Camunda-Quest-Academy.git
cd Camunda-Quest-Academy
.\scripts\setup.ps1
.\.venv\Scripts\python.exe -m uvicorn app.main:app
```

### Linux hoặc macOS

```bash
git clone https://github.com/tandung060604-prog/Camunda-Quest-Academy.git
cd Camunda-Quest-Academy
chmod +x scripts/setup.sh
./scripts/setup.sh
.venv/bin/python -m uvicorn app.main:app
```

Setup script sẽ:

1. Tạo `.venv` trong repository.
2. Cài runtime và development dependencies vào `.venv`.
3. Sao chép `.env.example` thành `.env` nếu file chưa tồn tại.
4. Khởi tạo SQLite schema dưới `var/`.
5. Validate curriculum trước khi báo thành công.

Sau khi Uvicorn khởi động, mở:

- Trang chủ: <http://127.0.0.1:8000/>
- API health: <http://127.0.0.1:8000/api/health>
- Swagger UI: <http://127.0.0.1:8000/api/docs>
- BPMN Playground: <http://127.0.0.1:8000/playground>
- OCR Project Showcase: <http://127.0.0.1:8000/projects/ocr-bank-card-opening>

## Thiết lập lần đầu

### Tài khoản learner

Mở `/onboarding` và tạo username, password cùng learner profile. Session được
lưu bằng HTTP-only cookie có chữ ký; password chỉ được lưu dưới dạng salted
scrypt hash.

### Tài khoản administrator

Từ repository root:

```powershell
.\.venv\Scripts\python.exe -m app.scripts.create_admin `
  --username admin `
  --display-name "Camunda Quest Admin"
```

Nhập password trực tiếp tại prompt để tránh lộ trong command history. Chạy lại
lệnh với cùng username sẽ đổi password nhưng giữ nguyên learner progress.

Admin có thể mở:

- `/admin` để xem thống kê và leaderboard cục bộ;
- `/admin/practice-submissions` để review Practice Track.

## Cấu hình môi trường

File `.env` được tạo từ `.env.example` và không được commit.

| Biến | Ý nghĩa | Mặc định/khuyến nghị |
|---|---|---|
| `CAMUNDA_QUEST_DATABASE_PATH` | Đường dẫn SQLite | `var/app.db` |
| `CAMUNDA_QUEST_SIMULATION_MODE` | Bật Simulation Mode | `true` |
| `CAMUNDA_QUEST_CERTIFICATE_SECRET` | Secret ký certificate | Thay bằng secret dài, chỉ lưu local |
| `CAMUNDA_QUEST_AUTH_SECRET` | Secret ký session | Thay bằng chuỗi ngẫu nhiên dài |
| `CAMUNDA_QUEST_AUTH_SESSION_HOURS` | Thời hạn session | `24` |
| `CAMUNDA_QUEST_CAMUNDA_7_ENABLED` | Bật REST adapter | `false` |
| `CAMUNDA_QUEST_CAMUNDA_7_REST_URL` | Base URL của `engine-rest` | Để trống khi không dùng |
| `CAMUNDA_QUEST_CAMUNDA_7_AUTH_MODE` | `none` hoặc `basic` | `none` |
| `CAMUNDA_QUEST_CAMUNDA_7_TIMEOUT_SECONDS` | Timeout REST | `5` |

Sau khi đổi `.env`, hãy restart Uvicorn.

## Simulation Mode và Live Camunda 7

### Simulation Mode

- Hoạt động mặc định và đầy đủ cho toàn bộ khóa học.
- Không tuyên bố token mô phỏng là process instance thật.
- Không cần Java, Camunda Engine, Tasklist hoặc Cockpit.
- Không gọi network bên ngoài cho core journey.

### Live Camunda 7 REST adapter

Adapter chỉ dành cho một Camunda 7 Engine do bạn tự vận hành. Academy không tự
download hoặc khởi động engine.

Để bật adapter:

1. Cấu hình `CAMUNDA_QUEST_CAMUNDA_7_REST_URL` tới base URL `engine-rest`.
2. Chọn authentication mode phù hợp.
3. Đặt `CAMUNDA_QUEST_CAMUNDA_7_ENABLED=true`.
4. Restart app.
5. Kiểm tra `/api/camunda/health`.

Adapter có timeout giới hạn, từ chối redirect, không lưu credentials trong
database và trả lỗi kết nối thật thay vì fallback sang kết quả giả.

## Cấu trúc repository

```text
.
├── app/
│   ├── api/routes/           # JSON API
│   ├── core/                 # config, database, errors
│   ├── domains/              # business rules và persistence
│   ├── integrations/camunda/ # optional Camunda 7 REST adapter
│   ├── scripts/              # init, validation, smoke test, admin tools
│   └── web/                  # HTML routes, templates và static assets
├── camunda/                  # BPMN, DMN, form và tài liệu thực hành
├── content/
│   ├── modules/              # 12 module curriculum
│   ├── practice/             # 14 practice stages
│   ├── projects/             # content-only project showcase
│   ├── locales/              # Vietnamese presentation pack
│   └── glossary/
├── docs/                     # source-of-truth, ADR, plan, report
├── scripts/                  # setup scripts
├── tests/                    # unit, integration và page tests
├── var/                      # runtime data, không commit
├── requirements.txt
└── requirements-dev.txt
```

Các domain quan trọng trong `app/domains/`:

- `auth`: tài khoản, password và session;
- `curriculum`: load và validate content;
- `assessments`: quiz, lab và XP ledger;
- `practice`: submit, review và tiến độ 14 chặng;
- `gamification`: level, badge, quest, streak và module mastery;
- `capstone`: milestone, rubric và validation;
- `certificates`: eligibility, PDF và verification;
- `projects`: validated content-only showcase.

## Các lệnh thường dùng

Ví dụ dưới đây dùng Windows PowerShell. Trên Linux/macOS thay executable bằng
`.venv/bin/python`.

```powershell
# Chạy ứng dụng
.\.venv\Scripts\python.exe -m uvicorn app.main:app

# Khởi tạo database
.\.venv\Scripts\python.exe -m app.scripts.init_db

# Validate curriculum
.\.venv\Scripts\python.exe -m app.scripts.validate_content

# Chạy toàn bộ tests
.\.venv\Scripts\python.exe -m pytest

# Lint
.\.venv\Scripts\python.exe -m ruff check .

# Type check
.\.venv\Scripts\python.exe -m mypy app

# Smoke test hành trình hoàn chỉnh
.\.venv\Scripts\python.exe -m app.scripts.smoke_test
```

Full validation trước khi commit hoặc release:

```powershell
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m mypy app
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m app.scripts.validate_content
.\.venv\Scripts\python.exe -m app.scripts.smoke_test
```

## Dữ liệu và bảo mật

- SQLite, certificate, log và runtime artifacts nằm dưới `var/`.
- `.env`, `.venv/`, database, certificate PDF, cache và temporary uploads không
  được commit.
- Password được hash bằng scrypt với random salt.
- Session cookie được ký HMAC, giới hạn thời gian và đặt HTTP-only.
- Certificate verification dùng HMAC trên các trường ổn định và secret từ môi
  trường; plain secret không được lưu trong database.
- Quiz answer, explanation và lab validation rule không xuất hiện trong public API.
- Practice chỉ nhận summary và HTTPS references có giới hạn; learner không thể
  tự cấp score, trạng thái `passed` hoặc XP.
- Project Showcase không nhận hoặc lưu ảnh định danh.

Ứng dụng ưu tiên chạy trên máy cá nhân. Nếu triển khai ra ngoài trusted local
machine, phải sử dụng HTTPS, secret mạnh và đánh giá lại authentication,
authorization, backup cùng vận hành production.

## Kiểm thử

Test suite bao phủ:

- account, profile, session và admin authorization;
- curriculum validation, path containment và locale coverage;
- quiz scoring, staged feedback và idempotent XP;
- optional lab, hint và lịch sử attempt;
- practice prerequisite, proof bounds, review và completion bonus;
- assessment weighting, capstone và certificate migration;
- OCR showcase với link rỗng, HTTPS hợp lệ và link không an toàn;
- Simulation Mode và optional Camunda adapter;
- server-rendered pages, responsive layout, keyboard focus và reduced motion.

Báo cáo QA gần nhất:
[`docs/reports/PRACTICE_TRACK_CLOSEOUT_QA_2026-07-21.md`](docs/reports/PRACTICE_TRACK_CLOSEOUT_QA_2026-07-21.md).

## Tài liệu quan trọng

| Nội dung | Tài liệu |
|---|---|
| Bản đồ tài liệu | [`docs/CONTEXT_INDEX.md`](docs/CONTEXT_INDEX.md) |
| Phạm vi sản phẩm | [`docs/product/PRODUCT_SCOPE.md`](docs/product/PRODUCT_SCOPE.md) |
| Curriculum | [`docs/product/CURRICULUM_MAP.md`](docs/product/CURRICULUM_MAP.md) |
| Gamification | [`docs/product/GAMIFICATION_RULES.md`](docs/product/GAMIFICATION_RULES.md) |
| Assessment | [`docs/product/ASSESSMENT_RULES.md`](docs/product/ASSESSMENT_RULES.md) |
| Kiến trúc | [`docs/architecture/SYSTEM_OVERVIEW.md`](docs/architecture/SYSTEM_OVERVIEW.md) |
| API contract | [`docs/contracts/API_CONTRACT.md`](docs/contracts/API_CONTRACT.md) |
| Content schema | [`docs/contracts/CONTENT_SCHEMA.md`](docs/contracts/CONTENT_SCHEMA.md) |
| Cài đặt | [`docs/operations/LOCAL_SETUP.md`](docs/operations/LOCAL_SETUP.md) |
| Các lệnh | [`docs/operations/COMMANDS.md`](docs/operations/COMMANDS.md) |
| Trạng thái hiện tại | [`docs/status/CURRENT_STATE.md`](docs/status/CURRENT_STATE.md) |
| Practice/Quiz/Showcase plan | [`docs/plans/active/PRACTICE_TRACK_QUIZ_PROJECT_SHOWCASE_PLAN.md`](docs/plans/active/PRACTICE_TRACK_QUIZ_PROJECT_SHOWCASE_PLAN.md) |

Các file trong `docs/product/`, `docs/architecture/` và `docs/contracts/` là
source-of-truth. README chỉ là hướng dẫn tổng quan và không thay thế các contract
chi tiết đó.

## Nguyên tắc đóng góp

Khi thay đổi dự án:

1. Đọc `AGENTS.md` và `docs/CONTEXT_INDEX.md`.
2. Xác định đúng source-of-truth của domain bị ảnh hưởng.
3. Tìm implementation hiện có trước khi tạo file hoặc service mới.
4. Giữ business logic khỏi route handler và template.
5. Không thêm dependency nếu standard library hoặc dependency hiện có đã đủ.
6. Không làm Simulation Mode phụ thuộc vào Camunda Engine.
7. Thêm hoặc cập nhật test phù hợp.
8. Chạy full validation trước khi đánh dấu milestone hoàn thành.

## Giới hạn đã chủ động lựa chọn

- Không phải BPMN Modeler hoàn chỉnh.
- Không chạy arbitrary user code.
- JUEL và FEEL chỉ hỗ trợ subset an toàn phục vụ bài học.
- Không có cloud account, multiplayer hoặc realtime collaboration.
- Không có payment, loot box, paid boost hoặc phạt người học bỏ lỡ ngày.
- Certificate chỉ có hiệu lực trong local application instance và không phải
  chứng chỉ chính thức của Camunda.
- OCR Worker và AI model thuộc dự án ngoài, không nằm trong Academy runtime.

---

Repository: [tandung060604-prog/Camunda-Quest-Academy](https://github.com/tandung060604-prog/Camunda-Quest-Academy)
