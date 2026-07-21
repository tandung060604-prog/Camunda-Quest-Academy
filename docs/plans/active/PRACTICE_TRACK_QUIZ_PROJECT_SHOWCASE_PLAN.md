# Post-MVP Plan — 14-Day Practice, Quiz Expansion, Lab Transition và Project Showcase

## Trạng thái

`COMPLETE` — implemented, closeout-audited, and fully validated on 2026-07-21.

### Closeout audit

- [x] Practice learner pages preserve `vi|en` locale and expose bilingual UI copy.
- [x] Quiz content records and validates the 3 foundation / 5 scenario / 2 debugging mix.
- [x] Tests cover practice path containment and a configured HTTPS showcase link.
- [x] Migration test preserves learner, quiz, lab, XP, and certificate history.
- [x] Desktop, narrow-viewport, keyboard, and reduced-motion browser QA is recorded.

## Mục tiêu

Cải tiến Camunda Quest Academy theo bốn hướng nhưng vẫn giữ ứng dụng gọn:

1. Đưa lộ trình thực hành Camunda 7 trong 14 ngày vào app như một track tiến độ
   có bằng chứng và mentor/admin review.
2. Tăng chiều sâu của quiz từ 81 lên 120 câu hỏi, đồng thời tăng XP cho hoạt
   động học có kết quả thực tế.
3. Thay vai trò đánh giá bắt buộc của lab bằng 14-day practice; giữ dữ liệu lab
   cũ và chuyển lab sang khu luyện tập tùy chọn thay vì xóa ngay.
4. Giới thiệu dự án “OCR-assisted Bank Card Opening” trong app dưới dạng hồ sơ
   dự án và workflow. Không nhúng OCR engine, Python Worker, dữ liệu định danh
   hoặc runtime của dự án vào Academy.

## Quyết định phạm vi

### 1. OCR chỉ là project showcase

Academy chỉ trình bày:

- bài toán và giá trị nghiệp vụ;
- workflow BPMN khái quát;
- ranh giới giữa Camunda 7 và Python OCR Worker;
- phạm vi và phần không làm;
- milestone và tiêu chí nghiệm thu;
- test matrix dự kiến;
- trạng thái dự án;
- link repository và demo bên ngoài khi các link đó được cấu hình.

Academy không:

- chạy OCR;
- poll External Task thay cho dự án ngoài;
- nhận hoặc lưu ảnh CCCD;
- đóng gói Tesseract, PaddleOCR, OpenCV, YOLO hoặc model AI;
- probe repository/demo ngoài để tạo trạng thái giả;
- tính XP, điểm chứng chỉ hoặc capstone từ project showcase;
- thay thế capstone Smart Lab Purchase Approval hiện tại.

### 2. Không xóa lab trong lần phát hành đầu

Lab hiện có liên quan trực tiếp tới module mastery, XP, daily quest, assessment,
certificate, API, admin statistics và dữ liệu lịch sử. Xóa ngay sẽ làm hỏng
progress của learner và vô hiệu hóa certificate journey đã kiểm thử.

Chiến lược an toàn:

```text
14-day practice hoạt động đầy đủ
→ chuyển lab sang optional
→ bỏ lab khỏi module/certificate gate mới
→ giữ lab_attempts và API cũ để đọc lịch sử
→ chỉ cân nhắc hard-delete trong một major migration riêng
```

### 3. “Day” là đơn vị bài học, không phải deadline

Track có 14 chặng theo thứ tự nhưng không ép hoàn thành trong 14 ngày lịch. Bỏ
lỡ một ngày không mất XP, streak hoặc progress. Điều này giữ nguyên quy tắc
không tạo urgency/punishment của Academy.

## Trải nghiệm người dùng mục tiêu

```text
Dashboard
├── Học thuật: Lesson → Quiz → Module mastery
├── Thực chiến: 14-Day Camunda Practice
│   ├── Day 1 ... Day 14
│   ├── Evidence summary
│   ├── Mentor/admin review
│   └── XP khi Day được xác minh
├── Capstone nội bộ: Smart Lab Purchase Approval
└── Dự án mở rộng: OCR Bank Card Opening
    ├── Giới thiệu
    ├── Workflow
    ├── Kiến trúc khái quát
    ├── Tiêu chí nghiệm thu
    └── External repository/demo link khi sẵn sàng
```

## Chính sách assessment đề xuất

### Trọng số mới

| Thành phần | Hiện tại | Đề xuất |
|---|---:|---:|
| Quizzes | 20% | 30% |
| Labs | 30% | 0% — optional practice |
| 14-day practice | 0% | 25% |
| Boss challenges | 20% | 15% |
| Final assessment | 10% | 10% |
| Smart Lab capstone | 20% | 20% |
| **Tổng** | **100%** | **100%** |

### Điều kiện hoàn thành mới

- Hoàn thành 100% required lessons.
- Quiz average tối thiểu 80%.
- Cả 14 practice day đều được mentor/admin xác minh `passed`.
- Final assessment tối thiểu 80%.
- Smart Lab capstone tối thiểu 80% và đủ mandatory checks.
- Final weighted score tối thiểu 80%.
- Lab không còn là certificate blocker.

Practice component là trung bình score của 14 day. Một day chỉ `passed` khi đạt
ít nhất 80 điểm và mọi evidence requirement bắt buộc đã được reviewer xác nhận.
Browser không được tự gửi `passed`, score hoặc XP.

## Chính sách XP đề xuất

### XP mới

| Hoạt động | XP |
|---|---:|
| Correct quiz answer | Giữ 10 XP, award một lần |
| First quiz pass | Thêm 40 XP mỗi quiz |
| Practice day được xác minh | 100 XP mỗi day |
| Hoàn thành đủ 14 day | Thêm 300 XP |
| Optional legacy lab | Giữ award hiện tại để không phá lịch sử |

Kết quả:

- 14 day tạo tối đa 1.700 XP.
- 120 câu quiz tạo tối đa 1.200 XP từ câu đúng.
- 12 first-pass bonus tạo tối đa 480 XP.
- Mọi award vẫn dùng unique XP ledger và phải idempotent.

Không thay level threshold trong lần phát hành này. Trước khi thay threshold,
cần chạy XP-budget simulation trên learner mới và learner đã có lịch sử để
tránh hạ cấp hoặc thay đổi thành tích đã kiếm được.

## Mở rộng quiz

### Mục tiêu nội dung

- Tăng từ 81 lên 120 canonical questions.
- Mỗi module 0–11 có đúng 10 câu trong quiz chính.
- Mỗi quiz attempt hiển thị đủ 10 câu, passing score vẫn là 80%.
- Bổ sung 39 câu còn thiếu dựa trên audit tự động theo module.

### Cấu trúc câu hỏi mỗi module

| Loại | Số lượng | Mục đích |
|---|---:|---|
| Foundation | 3 | Kiểm tra thuật ngữ và mô hình tinh thần |
| Scenario/application | 5 | Chọn BPMN, variable, API hoặc error behavior đúng |
| Debugging/failure | 2 | Phân tích lỗi, incident, retry hoặc anti-pattern |

### Yêu cầu chất lượng

- Không tăng số lượng bằng câu hỏi lặp lại hoặc chỉ đổi từ ngữ.
- Stable question/option IDs.
- Correct answer và explanation không xuất hiện trong public response.
- Đủ misconception, conceptual hint, similar example và full explanation.
- Vietnamese locale phải bao phủ toàn bộ 120 câu và mọi feedback path.
- Content validation phải fail khi một module không đủ 10 câu hoặc locale thiếu.

## Thiết kế 14-day practice

### Content source

Tạo content pack riêng, không nhét tracker Markdown trực tiếp vào template:

```text
content/practice/
├── track.yaml
└── days/
    ├── day-01.md
    ├── day-02.md
    └── ... day-14.md
```

Mỗi day cần có:

- stable `id`, `order`, `title`;
- objectives;
- prerequisite day;
- estimated minutes;
- checklist;
- required evidence types;
- expected artifacts;
- review rubric;
- XP reward;
- optional module mappings;
- Vietnamese presentation content.

`CAMUNDA7_14_DAY_PROJECT_TRACKER.md` là tài liệu nguồn để biên tập content pack,
không phải file runtime mà route đọc trực tiếp.

Days 12–14 sẽ được biên tập lại thành cầu nối tới dự án OCR bên ngoài:

- Day 12: thiết kế workflow, scope, architecture boundary và acceptance;
- Day 13: triển khai trong repository độc lập;
- Day 14: test, nghiệm thu, report và demo bên ngoài.

Academy chỉ theo dõi trạng thái và evidence references của ba day này. Source
code, worker, model, ảnh đầu vào và runtime của OCR vẫn nằm ngoài Academy.

### Progress model

Thêm bảng `practice_day_progress`:

- `id`: integer primary key;
- `learner_id`: foreign key;
- `track_id`: stable content ID;
- `day_id`: stable day ID;
- `status`: `submitted`, `changes_requested`, hoặc `passed`;
- `score`: 0–100, reviewer-owned;
- `submission_payload`: bounded JSON text chứa summary và evidence references;
- `review_feedback`: bounded text;
- `reviewed_by`: nullable admin account ID;
- `submitted_at`, `reviewed_at`, `passed_at`, `updated_at`;
- unique `(learner_id, track_id, day_id)`.

Phase đầu không upload binary proof vào app. Learner chỉ gửi summary và tối đa
10 reference tới Git commit, GitHub file hoặc proof đã lưu bên ngoài. Điều này
giữ database và repository gọn, đồng thời tránh đưa giấy tờ thật vào Academy.

### Review authority

- Learner chỉ có thể submit/resubmit.
- Backend kiểm tra schema, độ dài và day prerequisite.
- Local admin/mentor review và quyết định score/status.
- `passed` tạo XP award một lần và activity event.
- Resubmit sau `changes_requested` không tạo XP trùng.
- Reviewer không được nhập total XP; service tự tạo award.

### Route đề xuất

HTML:

- `GET /learners/{learner_id}/practice/14-day`
- `GET /learners/{learner_id}/practice/14-day/{day_id}`
- `POST /learners/{learner_id}/practice/14-day/{day_id}/submit`
- `GET /admin/practice-submissions`
- `POST /admin/practice-submissions/{submission_id}/review`

JSON API:

- `GET /api/practice-tracks/camunda-7-14-day`
- `GET /api/learners/{learner_id}/practice-tracks/camunda-7-14-day`
- `POST /api/learners/{learner_id}/practice-tracks/camunda-7-14-day/days/{day_id}/submit`
- `POST /api/admin/practice-submissions/{submission_id}/review`

### Dashboard và map

- Dashboard thêm một card “Thực chiến 14 ngày” với `passed/14`, current day và
  next action do backend trả về.
- Module map không dùng lab làm mastery gate sau migration.
- Module mastery mới gồm required lesson + linked quiz.
- Practice track là certificate gate độc lập, không khóa việc đọc module.
- Daily quest `submit one lab attempt` được thay bằng `submit or advance one
  practice day`.
- Practice submission/review là meaningful activity cho streak.
- Admin dashboard hiển thị submitted, changes requested, passed và average day
  score; lab metrics cũ được ghi rõ là legacy/optional.

## Chuyển lab sang optional

### Migration không phá dữ liệu

1. Giữ nguyên `lab_attempts`, `lab_hint_usage` và XP awards đã tồn tại.
2. Đổi canonical lab metadata từ `required: true` sang `required: false` sau khi
   14-day practice đã pass smoke test.
3. Loại lab khỏi module completion và certificate eligibility policy mới.
4. Gỡ lab khỏi primary next-action; đặt trong khu “Optional Practice”.
5. Giữ GET/attempt/hint endpoints để learner mở lịch sử và luyện thêm.
6. Không thu hồi XP, badge hoặc certificate đã cấp.
7. Không xóa bảng hoặc content lab trong cùng migration.

### Điều kiện được phép bỏ required lab gate

- 14 day content đã validate đủ.
- Submit/review/pass hoạt động và idempotent.
- Practice score được đưa vào assessment chính xác.
- Dashboard/map/admin đã có đường đi thay thế lab.
- Certificate smoke test mới pass.
- Existing learner, lab history và certificate verification không bị hỏng.

## Thiết kế OCR project showcase

### Route và content

- Public route: `GET /projects/ocr-bank-card-opening`.
- Dashboard có card “Dự án mở rộng” dẫn tới route này.
- Nội dung lấy từ validated local file:

  ```text
  content/projects/ocr-bank-card-opening.yaml
  ```

Schema tối thiểu:

- `id`, `title`, `status`, `summary`;
- `problem`, `business_value`;
- `workflow_steps`;
- `architecture_boundary`;
- `scope`, `out_of_scope`;
- `milestones`;
- `acceptance_criteria`;
- `test_matrix`;
- `deliverables`;
- optional `repository_url`, `demo_url`.

### Page sections

1. Tổng quan dự án.
2. Infographic workflow hiện có.
3. Luồng Camunda → External Task → OCR → process variables.
4. Ba outcome: Auto Continue, Manual Review, Request Reupload.
5. Phạm vi MVP và phần không làm.
6. Tiêu chí nghiệm thu.
7. Bộ test ảnh sạch/xoay/tối/blur/che dữ liệu.
8. Trạng thái và bước tiếp theo.
9. Link ra external repository/demo nếu URL khác rỗng.

### Ranh giới kỹ thuật

- Không có project table hoặc learner progress mới cho showcase.
- Không có OCR dependency hoặc background worker trong Academy.
- Không có upload form hoặc lưu ảnh định danh.
- Không có network call để kiểm tra link.
- Nếu URL chưa cấu hình, hiển thị “Chưa công bố”, không render nút giả.
- External link dùng `rel="noopener noreferrer"`.
- Infographic được tối ưu thành local WebP/PNG dưới static assets.
- Simulation Mode và certificate journey hoạt động độc lập với showcase.

## Thứ tự triển khai

### Phase 0 — Freeze policy và ADR

Files:

- `docs/decisions/ADR-0004-practice-track-and-project-showcase.md`;
- `docs/product/PRODUCT_SCOPE.md`;
- `docs/product/CURRICULUM_MAP.md`;
- `docs/product/ASSESSMENT_RULES.md`;
- `docs/product/GAMIFICATION_RULES.md`.

Acceptance:

- Chốt assessment weights, XP và migration behavior trước khi sửa code.
- Smart Lab vẫn là certificate capstone.
- OCR được ghi rõ là external project showcase.
- Chuyển nội dung mini-project Days 12–14 trong tracker từ AI/RAG sang OCR mà
  không đưa implementation của OCR vào Academy.

### Phase 1 — Quiz expansion

- Audit số câu theo module.
- Viết thêm 39 canonical questions và feedback.
- Bổ sung đầy đủ Vietnamese locale.
- Thêm validation đúng 10 câu/module và 120 câu toàn khóa.
- Thêm first-pass quiz bonus idempotent.

Acceptance:

- 120/120 câu canonical hợp lệ.
- Vietnamese coverage 120/120.
- Public API không leak answer.
- Existing quiz attempt history vẫn đọc được.

### Phase 2 — Practice content và persistence

- Thêm practice content loader/schema.
- Thêm migration và domain `practice`.
- Thêm service/repository/API cho submit và admin review.
- Thêm idempotent practice XP awards.

Acceptance:

- Learner không thể tự pass hoặc tự cấp XP.
- Day prerequisite được enforce.
- Resubmit/review không tạo award trùng.
- Không nhận binary upload hoặc filesystem path tùy ý.

### Phase 3 — Practice UI và admin review

- Thêm trang overview/day detail.
- Thêm dashboard progress card và next action.
- Thêm admin review queue.
- Cập nhật quests, streak và statistics.

Acceptance:

- Server-rendered UI dùng được khi JavaScript tắt.
- Keyboard, narrow viewport, reduced motion và bilingual copy hoạt động.
- Mọi progress/score/status đến từ backend.

### Phase 4 — Assessment v2 và lab transition

- Thêm practice component 25%.
- Tăng quiz weight lên 30%, giảm boss xuống 15%.
- Bỏ required lab gate khỏi module và certificate policy mới.
- Giữ optional lab routes/history.
- Snapshot assessment policy version trên certificate mới nếu cần migration.

Acceptance:

- Tổng weights đúng 100.
- Existing certificates vẫn verify.
- Existing learner/lab attempts không mất dữ liệu hoặc XP.
- Learner mới hoàn thành đúng journey không cần required labs.

### Phase 5 — OCR project showcase

- Thêm validated project content.
- Thêm route/template và local infographic asset.
- Thêm dashboard card.
- Render external link chỉ khi URL được cấu hình.

Acceptance:

- Page vẫn đầy đủ khi repository/demo chưa tồn tại.
- Không có OCR code, dependency, upload, DB table hoặc network call.
- Không claim project đang chạy nếu chỉ có thiết kế.
- App size chỉ tăng bởi content, template và một asset tối ưu.

### Phase 6 — Full validation và release

- Migrate một database có learner/quiz/lab/certificate history.
- Chạy learner mới qua lesson, quiz, practice, boss, final và Smart Lab.
- Xác minh admin review, XP, assessment và certificate.
- Kiểm tra project showcase khi link rỗng và khi có HTTPS link.

## Tests bắt buộc

### Targeted

- Practice content schema/path containment.
- Day prerequisite và submission bounds.
- Admin authorization cho review.
- Idempotent day XP và completion bonus.
- 120-question count, stable IDs và locale coverage.
- First-pass quiz bonus không lặp.
- Assessment weight/practice score.
- Legacy lab history và optional routes.
- Existing certificate verification.
- Project showcase không network và không render fake link.

### Repository validation

```powershell
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m mypy app
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m app.scripts.validate_content
.\.venv\Scripts\python.exe -m app.scripts.smoke_test
```

## Rủi ro và biện pháp

| Rủi ro | Biện pháp |
|---|---|
| Xóa lab làm hỏng module unlock | Chỉ chuyển optional sau khi practice gate hoạt động |
| Mất lịch sử lab/XP | Giữ bảng, endpoint và award cũ |
| Quiz tăng nhưng chất lượng giảm | Enforce 3/5/2 question-category mix và review 39 câu mới |
| Learner tự khai DONE | Chỉ admin review có quyền pass |
| XP bị award lặp | Dùng unique ledger keys theo day/track |
| Certificate cũ bị vô hiệu | Certificate snapshot bất biến, test migration DB cũ |
| App phình vì OCR | Showcase content-only, không dependency/runtime/upload |
| Link ngoài chưa có | Nullable URL, hiển thị “Chưa công bố” |
| “14 ngày” tạo áp lực | Day là ordered unit, không phải calendar deadline |

## Definition of Done

- [x] 120 quiz questions và Vietnamese feedback coverage pass validation.
- [x] 14-day content có đủ 14 day, stable IDs và prerequisites.
- [x] Learner submit, admin review và practice XP hoạt động idempotent.
- [x] Dashboard, map, quests, streak và admin statistics dùng practice state.
- [x] Required lab gate được bỏ mà không xóa history hoặc XP.
- [x] Assessment v2 đúng 100% và certificate journey pass.
- [x] Smart Lab vẫn là capstone nội bộ được chấm.
- [x] OCR chỉ xuất hiện như project showcase và external link boundary.
- [x] Simulation Mode vẫn là default; Live Camunda vẫn optional.
- [x] Full Ruff, MyPy, pytest, content validation và smoke test pass.

## Tiến độ triển khai

- [x] Phase 0: ADR và source-of-truth đã chốt ngày 2026-07-20.
- [x] Phase 1: Quiz expansion.
- [x] Phase 2: Practice content và persistence.
- [x] Phase 3: Practice UI và admin review.
- [x] Phase 4: Assessment v2 và lab transition.
- [x] Phase 5: OCR project showcase.
- [x] Phase 6: Full validation và release.
