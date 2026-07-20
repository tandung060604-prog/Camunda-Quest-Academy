# Day 1 Execution Plan — Khởi động Camunda 7 và chạy process đầu tiên

## Trạng thái

- Ngày lập kế hoạch: 2026-07-20.
- Trạng thái hiện tại: `TODO`.
- Thời lượng 30 phút.
- Thời gian nghỉ đề xuất: 3 lần, mỗi lầ thực hành dự kiến: 6 giờn 10 phút.
- Tổng thời gian từ lúc bắt đầu đến lúc kết thúc: khoảng 7 giờ.
- Người xác nhận hoàn thành: người học cung cấp bằng chứng, Codex đối chiếu và cập nhật.

## Goal

Khởi động Camunda Run 7.13 bằng JDK 11, làm quen với Cockpit, Tasklist và Admin,
sau đó tự tạo, deploy và chạy hoàn chỉnh một BPMN executable có luồng:

```text
Start Event → User Task → End Event
```

## User-visible outcome

Cuối Day 1, người học có thể tự giải thích và chứng minh được luồng làm việc:

```text
Camunda Modeler
→ BPMN XML
→ Deployment qua engine-rest
→ Process Definition
→ Process Instance
→ User Task được claim và complete
→ Process Instance kết thúc
```

## In scope

- Kiểm tra nhanh Java 11 và cổng 8080.
- Khởi động thủ công Camunda Run 7.13 bằng `start.bat`.
- Đăng nhập web applications bằng tài khoản local `demo`.
- Mở và phân biệt vai trò của Cockpit, Tasklist và Admin.
- Tạo một BPMN Camunda Platform 7 tối giản trong Camunda Modeler 5.49.
- Deploy BPMN tới `http://localhost:8080/engine-rest`.
- Start một process instance, claim và complete User Task.
- Xác minh process đã kết thúc.
- Thu thập ảnh và file bằng chứng để viết báo cáo Day 1.

## Out of scope

- Không bật Live Camunda 7 Mode của website Camunda Quest Academy.
- Không thay đổi `.env` hoặc cấu hình Simulation Mode của website.
- Không tự động tải, cài đặt hoặc khởi động Camunda từ mã nguồn Python.
- Không dùng Camunda 8, Zeebe, Connector hoặc thuộc tính riêng của Camunda 8.
- Không triển khai Variables, Forms, Gateway, Service Task, DMN hoặc worker trong Day 1.
- Không dùng BPMN phức tạp hơn `Start → User Task → End`.

## Relevant context

Chỉ sử dụng các tài liệu và khu vực sau:

- `CAMUNDA7_14_DAY_PROJECT_TRACKER.md` — mục tiêu, TODO và proof bắt buộc của Day 1.
- `camunda/AGENTS.md` — quy ước tài sản BPMN và ranh giới Live/Simulation.
- `docs/architecture/CAMUNDA_INTEGRATION.md` — ranh giới tích hợp Camunda 7.
- `docs/product/PRODUCT_SCOPE.md` — Simulation Mode vẫn là mặc định của website.
- `camunda/day-01/` — nơi lưu BPMN Day 1.
- `docs/reports/proofs/day-01/` — nơi lưu ảnh proof sau khi người học cung cấp.
- `docs/reports/day-01-report.md` — báo cáo cuối ngày sẽ được tạo sau khi proof đạt.

Không cần đọc hoặc sửa các domain Python khác để hoàn thành Day 1.

## Dependency impact

- Không thêm package Python.
- Không thêm Java, Node.js, Docker hoặc dịch vụ ngoài.
- Dùng JDK 11.0.31, Camunda Run 7.13 và Camunda Modeler 5.49 đã có sẵn.
- Camunda Run dùng cổng `8080`; website FastAPI dùng cổng `8000`, vì vậy hai hệ
  thống không cần dùng chung cổng.

## Quy tắc chọn thư mục làm việc

Dùng hai vị trí theo đúng mục đích, không chọn một trong hai cho mọi thao tác:

| Vị trí | Dùng để làm gì | Không lưu gì ở đây |
|---|---|---|
| `C:\Camunda\camunda-bpm-run-7.13.0` | Chạy `start.bat` và đọc log của engine | BPMN, report, proof hoặc mã nguồn của bài học |
| `C:\Camunda\camunda-modeler-5.49.0-win-x64` | Mở ứng dụng Camunda Modeler | File bài làm lâu dài |
| Repository `D:\AI Vin Thực Chiến\Side Project\camundai-instruction` | Lưu BPMN, tài liệu, proof và report để Git theo dõi | File cài đặt hoặc runtime database của Camunda |

Quy trình Day 1 phải là:

```text
Chạy engine từ C:\Camunda
→ mở Modeler từ C:\Camunda
→ lưu first-process.bpmn vào repository
→ deploy file trong repository tới engine-rest
→ lưu proof và report trong repository
```

Không chỉnh sửa các file bên trong bản phân phối Camunda Run nếu plan không yêu
cầu rõ. Điều này tránh mất bài khi giải nén/nâng cấp Camunda và giữ mọi sản phẩm
học tập trong Git.

## Decisions

### Phiên bản và nền tảng BPMN

- Day 1 dùng Camunda Run 7.13 vì đây là engine đã cài theo tracker.
- Trong Modeler phải chọn Camunda Platform 7, không chọn Camunda 8/Zeebe.
- Chỉ dùng phần tử BPMN cơ bản tương thích Camunda 7.13.
- Khi hướng dẫn hoặc giao diện Modeler có khác biệt phiên bản, kết quả BPMN XML
  và hành vi trên engine 7.13 là bằng chứng có thẩm quyền.

### Định danh BPMN

- Tên file: `first-process.bpmn`.
- Process ID: `day-01-first-process`.
- Process Name: `Day 1 - First Process`.
- User Task Name: `Review request`.
- Candidate User của User Task: `demo` để thao tác Claim có thể kiểm chứng.
- BPMN element IDs dùng snake_case nếu Modeler cho phép chỉnh:
  `start_event`, `review_user_task`, `end_event`.

### Vị trí đầu ra

```text
camunda/day-01/
└── first-process.bpmn

docs/reports/proofs/day-01/
├── 01-camunda-run-console.png
├── 02-camunda-home.png
├── 03-cockpit-engine.png
├── 04-tasklist-user-task.png
├── 05-admin-demo-user.png
├── 06-modeler-first-process.png
├── 07-deployment-success.png
├── 08-tasklist-claimed.png
├── 09-tasklist-completed.png
├── 10-cockpit-finished-instance.png
└── 11-rest-final-state.png
```

Không cần tạo thư mục proof trước. Khi người học gửi ảnh, Codex sẽ chuẩn hóa tên
và lưu đúng vị trí nếu report cần được commit vào repository.

## Chuẩn bị trước giờ học — 5 phút

- [ ] Đóng các ứng dụng không cần thiết.
- [ ] Chuẩn bị một cửa sổ PowerShell riêng để chạy Camunda Run và giữ nguyên nó.
- [ ] Chuẩn bị trình duyệt và Camunda Modeler.
- [ ] Không khởi động website FastAPI nếu không cần cho Day 1.
- [ ] Ghi lại giờ bắt đầu thực tế.

## Milestone 1 — Preflight và khởi động engine

### Thời lượng

60 phút.

### Mục tiêu

Xác minh đúng Java, cổng 8080 sẵn sàng và Camunda Run khởi động không có lỗi
nghiêm trọng.

### Các bước

1. Mở PowerShell và kiểm tra Java:

   ```powershell
   java -version
   javac -version
   $env:JAVA_HOME
   where.exe java
   ```

2. Đối chiếu kết quả:

   - `java` và `javac` phải là phiên bản 11.
   - `JAVA_HOME` phải trỏ tới JDK Temurin 11.
   - `where.exe java` phải ưu tiên đường dẫn JDK 11 trước Java 8.

3. Kiểm tra cổng 8080:

   ```powershell
   Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue
   ```

   Không có kết quả nghĩa là cổng đang trống. Nếu có kết quả, chưa khởi động
   Camunda mới cho tới khi xác định process đang chiếm cổng.

4. Chuyển tới Camunda Run và khởi động:

   ```powershell
   cd C:\Camunda\camunda-bpm-run-7.13.0
   .\start.bat
   ```

5. Giữ cửa sổ terminal mở. Chờ quá trình startup hoàn tất và không còn lỗi fatal
   lặp lại.

6. Chụp ảnh terminal có phần log cuối của quá trình startup. Không cần chụp toàn
   bộ màn hình nếu có thông tin riêng tư ngoài phạm vi.

### Acceptance criteria

- [ ] `java -version` và `javac -version` xác nhận Java 11.
- [ ] `start.bat` tiếp tục chạy, không tự thoát ngay.
- [ ] Camunda lắng nghe tại cổng 8080.
- [ ] Có ảnh log startup hoặc nội dung log đủ để xác minh.

### Proof tối thiểu

- `01-camunda-run-console.png`.
- Kết quả `java -version` nếu ảnh startup không thể hiện phiên bản Java.

## Milestone 2 — Kiểm tra Camunda web applications

### Thời lượng

60 phút.

### Mục tiêu

Đăng nhập và hiểu đúng vai trò của ba web applications trước khi deploy BPMN.

### Các bước

1. Mở:

   ```text
   http://localhost:8080
   ```

2. Đăng nhập bằng tài khoản local:

   ```text
   Username: demo
   Password: demo
   ```

3. Mở Cockpit và ghi lại bằng lời:

   - Cockpit dùng để quan sát deployment, process definition và process instance.
   - Day 1 chưa có definition mới nên màn hình ban đầu có thể trống.

4. Mở Tasklist và ghi lại bằng lời:

   - Tasklist là nơi người dùng xử lý User Task.
   - Task chưa xuất hiện trước khi process instance được start.

5. Mở Admin và ghi lại bằng lời:

   - Admin dùng để quản lý user, group và authorization.
   - Xác nhận tài khoản `demo` tồn tại; không thay đổi user hoặc quyền trong Day 1.

6. Chụp ảnh từng ứng dụng. Ảnh nên có tiêu đề trang hoặc URL để mentor nhận ra
   đúng ứng dụng.

### Acceptance criteria

- [ ] Truy cập được `localhost:8080`.
- [ ] Đăng nhập `demo/demo` thành công.
- [ ] Mở được Cockpit.
- [ ] Mở được Tasklist.
- [ ] Mở được Admin.
- [ ] Có thể giải thích một câu về chức năng của từng ứng dụng.

### Proof tối thiểu

- `02-camunda-home.png`.
- `03-cockpit-engine.png`.
- `05-admin-demo-user.png`.
- Tasklist có thể chụp ở Milestone 5 khi đã có task để proof mạnh hơn.

## Milestone 3 — Tạo BPMN executable đầu tiên

### Thời lượng

75 phút.

### Mục tiêu

Tạo được file BPMN Platform 7 hợp lệ, có wait state tại User Task và có thể
deploy lên Camunda Run 7.13.

### Các bước

1. Mở Camunda Modeler từ:

   ```text
   C:\Camunda\camunda-modeler-5.49.0-win-x64
   ```

2. Tạo BPMN Diagram mới và xác nhận execution platform là Camunda Platform 7.
   Nếu giao diện hiển thị Camunda 8 hoặc Zeebe, đổi platform trước khi tiếp tục.

3. Tạo ba phần tử và nối bằng hai Sequence Flow:

   ```text
   Start Event → User Task → End Event
   ```

4. Đặt tên User Task là `Review request`.

5. Chọn vùng trống hoặc Process trong Properties Panel và cấu hình:

   - Process ID: `day-01-first-process`.
   - Process Name: `Day 1 - First Process`.
   - Executable: bật.

6. Chọn User Task và đặt Candidate Users là `demo`. Mục đích là task xuất hiện
   cho user `demo` nhưng vẫn cần thao tác Claim.

7. Nếu chỉnh được element ID, dùng:

   - Start Event: `start_event`.
   - User Task: `review_user_task`.
   - End Event: `end_event`.

8. Lưu file tại:

   ```text
   D:\AI Vin Thực Chiến\Side Project\camundai-instruction\camunda\day-01\first-process.bpmn
   ```

9. Đóng rồi mở lại file hoặc dùng Modeler validation để chắc rằng file đã được
   lưu và không có lỗi mô hình.

10. Chụp ảnh toàn bộ sơ đồ và Properties Panel thể hiện Platform 7, Process ID
    hoặc Executable. Nếu một ảnh không thể hiện đủ, chụp hai ảnh.

### Acceptance criteria

- [ ] File có đúng tên `first-process.bpmn`.
- [ ] Sơ đồ có đúng một Start Event, một User Task và một End Event.
- [ ] Có Sequence Flow từ Start tới User Task và từ User Task tới End.
- [ ] Process ID là `day-01-first-process`.
- [ ] Process Name là `Day 1 - First Process`.
- [ ] Executable đã bật.
- [ ] Diagram dùng Camunda Platform 7, không có Zeebe extension.
- [ ] User Task có Candidate User `demo`.

### Proof tối thiểu

- `camunda/day-01/first-process.bpmn`.
- `06-modeler-first-process.png`.

## Milestone 4 — Deploy qua engine-rest

### Thời lượng

60 phút.

### Mục tiêu

Deploy đúng file BPMN tới Camunda Run và xác minh engine đã tạo process
definition.

### Các bước

1. Xác nhận terminal Camunda Run vẫn đang chạy và trang Cockpit vẫn truy cập
   được.

2. Trong Camunda Modeler, chọn Deploy Current Diagram.

3. Tạo hoặc chọn deployment target:

   ```text
   REST endpoint: http://localhost:8080/engine-rest
   Deployment name: day-01-first-process
   ```

4. Nếu Modeler yêu cầu xác thực, dùng tài khoản local `demo/demo`. Không lưu
   password vào BPMN, file cấu hình dự án, ảnh proof hoặc Git.

5. Deploy và chụp thông báo thành công.

6. Mở Cockpit, refresh và tìm process definition `Day 1 - First Process` hoặc
   key `day-01-first-process`.

7. Kiểm tra REST API từ PowerShell:

   ```powershell
   Invoke-RestMethod http://localhost:8080/engine-rest/engine
   Invoke-RestMethod http://localhost:8080/engine-rest/process-definition/key/day-01-first-process
   ```

   Nếu engine yêu cầu authentication cho REST, chỉ dùng credential ở phiên
   PowerShell hiện tại và không ghi credential vào repository.

### Acceptance criteria

- [ ] Modeler báo deploy thành công.
- [ ] Endpoint dùng đúng `/engine-rest`, không phải endpoint Camunda 8.
- [ ] Cockpit hiển thị process definition mới.
- [ ] REST query theo process key trả về definition đã deploy.
- [ ] Không có secret hoặc credential trong BPMN và Git.

### Proof tối thiểu

- `07-deployment-success.png`.
- `03-cockpit-engine.png` có process definition, hoặc thêm ảnh Cockpit sau deploy.
- API response là proof bổ sung, không thay thế file BPMN.

## Milestone 5 — Chạy process từ đầu đến cuối

### Thời lượng

75 phút.

### Mục tiêu

Chứng minh deployment không chỉ tồn tại mà còn tạo được instance, dừng đúng tại
User Task và kết thúc sau khi task được complete.

### Các bước

1. Mở Tasklist và chọn Start Process.

2. Chọn `Day 1 - First Process` rồi start một process instance. Process này chưa
   có start form hoặc variables nên không cần nhập dữ liệu.

3. Refresh danh sách task và tìm task `Review request`.

4. Chụp Tasklist khi task đang tồn tại. Đây là bằng chứng token đang chờ tại
   User Task.

5. Mở task và chọn Claim bằng user `demo`.

6. Chụp ảnh sau khi Claim; ảnh cần thể hiện task thuộc về `demo` nếu giao diện
   hiển thị thông tin assignee.

7. Chọn Complete.

8. Xác nhận task biến mất khỏi danh sách active hoặc giao diện báo hoàn thành.

9. Mở Cockpit:

   - Kiểm tra process definition không còn running instance tương ứng.
   - Mở History hoặc bộ lọc completed/finished nếu phiên bản 7.13 hỗ trợ trên UI.

10. Nếu Cockpit UI không hiển thị completed instance rõ ràng, dùng REST proof:

    ```powershell
    Invoke-RestMethod "http://localhost:8080/engine-rest/history/process-instance?processDefinitionKey=day-01-first-process&finished=true"
    ```

11. Chụp ảnh Cockpit History hoặc kết quả REST thể hiện instance đã kết thúc.

### Acceptance criteria

- [ ] Start process instance thành công.
- [ ] Task `Review request` xuất hiện trong Tasklist.
- [ ] User `demo` claim được task.
- [ ] Task được complete.
- [ ] Instance không còn ở trạng thái running.
- [ ] Cockpit History hoặc REST history xác nhận instance finished/completed.

### Proof tối thiểu

- `04-tasklist-user-task.png`.
- `08-tasklist-claimed.png`.
- `09-tasklist-completed.png` hoặc ảnh thông báo hoàn thành.
- `10-cockpit-finished-instance.png`.

## Milestone 6 — Củng cố kiến thức và đóng gói proof

### Thời lượng

50 phút.

### Mục tiêu

Biến thao tác thành kiến thức có thể giải thích lại và chuẩn bị đủ dữ liệu cho
báo cáo mentor.

### Các bước

1. Chạy lại một instance thứ hai mà không xem hướng dẫn. Đây là bài kiểm tra
   thực hành, không phải yêu cầu bắt buộc của tracker.

2. Tự trả lời ngắn sáu câu hỏi:

   - Modeler khác Process Engine như thế nào?
   - Deployment khác Process Instance như thế nào?
   - Vì sao User Task làm process dừng chờ?
   - Claim khác Complete như thế nào?
   - Cockpit, Tasklist và Admin phục vụ ba vai trò gì?
   - `engine-rest` được dùng ở bước nào?

3. Kiểm tra lại ảnh proof:

   - Ảnh đúng ngày và đúng ứng dụng.
   - Có tên process hoặc task khi cần.
   - Không lộ password, token, cookie hoặc thông tin ngoài phạm vi.
   - Ảnh đủ rõ để đọc nội dung chính.

4. Ghi lại thời gian học thực tế, lỗi đã gặp, cách xử lý và phần chưa hiểu.

5. Gửi cho Codex:

   - Ảnh proof.
   - File `first-process.bpmn` hoặc xác nhận đường dẫn trong repository.
   - Nội dung trả lời sáu câu hỏi.
   - Thời gian thực tế.
   - Blocker còn lại, nếu có.

### Acceptance criteria

- [ ] Có đủ bốn nhóm đầu ra bắt buộc: BPMN, Cockpit, Tasklist và log Camunda.
- [ ] Có thể giải thích lại luồng deployment và runtime bằng lời.
- [ ] Không tự đánh dấu `DONE` cho task chưa có proof.
- [ ] Proof đủ để Codex tạo báo cáo Day 1 ngắn gọn cho mentor.

## Checklist TODO Day 1 và bằng chứng tương ứng

| ID | TODO | Trạng thái ban đầu | Bằng chứng chấp nhận |
|---|---|---|---|
| D1-01 | Khởi động Camunda Run bằng `start.bat` | TODO | Ảnh terminal startup |
| D1-02 | Truy cập `http://localhost:8080` | TODO | Ảnh Camunda home |
| D1-03 | Đăng nhập bằng `demo/demo` | TODO | Ảnh sau login, không chụp password |
| D1-04 | Mở Cockpit | TODO | Ảnh Cockpit |
| D1-05 | Mở Tasklist | TODO | Ảnh Tasklist có User Task |
| D1-06 | Mở Admin | TODO | Ảnh Admin có user `demo` |
| D1-07 | Mở Camunda Modeler | TODO | Ảnh Modeler |
| D1-08 | Tạo `Start → User Task → End` | TODO | File BPMN và ảnh diagram |
| D1-09 | Đặt Process ID | TODO | BPMN XML hoặc Properties Panel |
| D1-10 | Đặt Process Name | TODO | BPMN XML hoặc Properties Panel |
| D1-11 | Bật Executable | TODO | BPMN XML hoặc Properties Panel |
| D1-12 | Deploy qua `engine-rest` | TODO | Deployment success và Cockpit |
| D1-13 | Start process instance | TODO | Tasklist/Cockpit active instance |
| D1-14 | Claim User Task | TODO | Tasklist thể hiện assignee `demo` |
| D1-15 | Complete User Task | TODO | Task biến mất hoặc thông báo complete |
| D1-16 | Xác nhận process kết thúc | TODO | Cockpit History hoặc REST history |

## Definition of Done cho Day 1

Day 1 chỉ được đổi sang `DONE` khi tất cả điều kiện sau đạt:

- [ ] D1-01 đến D1-16 đều có proof hợp lệ hoặc được giải thích rõ nếu `SKIPPED`.
- [ ] `camunda/day-01/first-process.bpmn` tồn tại và là BPMN Platform 7 executable.
- [ ] Engine 7.13 deploy file thành công.
- [ ] Ít nhất một instance đi từ Start tới End.
- [ ] User Task đã được claim và complete trong Tasklist.
- [ ] Có bằng chứng instance finished/completed.
- [ ] Người học trả lời được ít nhất 5/6 câu hỏi củng cố.
- [ ] Codex đã review proof và viết `docs/reports/day-01-report.md`.

## Troubleshooting order

Khi có lỗi, xử lý đúng thứ tự; không nhảy ngay sang sửa BPMN nếu engine chưa chạy:

```text
1. Environment
→ 2. Java/JAVA_HOME/PATH
→ 3. Port 8080
→ 4. Camunda startup log
→ 5. Web applications/login
→ 6. BPMN platform và executable
→ 7. Deployment endpoint
→ 8. Process runtime và Tasklist
→ 9. History/REST verification
```

### Java sai phiên bản

- Chạy lại `java -version`, `javac -version`, `$env:JAVA_HOME`, `where.exe java`.
- JDK 11 phải được ưu tiên trước đường dẫn Java 8 của Oracle.
- Nếu có `UnsupportedClassVersionError`, chụp nguyên lỗi trước khi đổi cấu hình.

### Cổng 8080 bị chiếm

```powershell
Get-NetTCPConnection -LocalPort 8080 -State Listen
Get-Process -Id <OwningProcess>
```

Không dừng process khi chưa xác định nó là gì. Gửi ảnh/kết quả cho Codex nếu
không chắc.

### `localhost:8080` không mở được

- Kiểm tra terminal Camunda còn chạy.
- Tìm exception cuối trong log.
- Kiểm tra cổng 8080.
- Chờ startup hoàn tất rồi refresh; không start nhiều Camunda Run cùng lúc.

### Deploy thất bại

- Xác nhận endpoint là `http://localhost:8080/engine-rest`.
- Xác nhận BPMN dùng Camunda Platform 7.
- Xác nhận Process ID là kebab-case và Executable đã bật.
- Chụp toàn bộ thông báo lỗi Modeler và phần log mới nhất của Camunda.

### Task không xuất hiện

- Xác nhận process instance đã start.
- Refresh Tasklist và kiểm tra filter phù hợp.
- Xác nhận Candidate User của User Task là `demo`.
- Kiểm tra Cockpit xem token có đang đứng tại User Task không.

### Process complete nhưng Cockpit không hiện

- Kiểm tra History/completed filter thay vì chỉ xem Running Instances.
- Dùng REST history query trong Milestone 5.
- Xác nhận history response đúng process key `day-01-first-process`.

## Risks

- Camunda Run 7.13 cũ hơn target Camunda 7.24 LTS của academy; Day 1 chỉ dùng
  phần tử BPMN cơ bản tương thích cả hai phiên bản.
- Modeler 5.49 hỗ trợ nhiều execution platform; chọn nhầm Camunda 8 có thể tạo
  extension không deploy được lên engine 7.13.
- Tasklist filter hoặc Candidate User sai có thể làm người học tưởng process
  không chạy dù token đang chờ.
- Completed instance có thể không nằm trong màn hình Running của Cockpit; cần
  dùng History hoặc REST history để tránh kết luận sai.
- Ảnh proof thiếu URL, tên process hoặc trạng thái task sẽ không đủ để mentor
  xác minh.

## Progress

| Milestone | Trạng thái | Proof đã nhận | Ghi chú |
|---|---|---|---|
| 1. Preflight và khởi động engine | IN PROGRESS | REST final-state gián tiếp xác nhận engine đã chạy | Chưa có startup log |
| 2. Web applications | IN PROGRESS | Báo cáo từ Downloads | Chưa có ảnh Cockpit, Tasklist và Admin |
| 3. Tạo BPMN | IN PROGRESS | Đã kiểm tra `camunda/day-01/first-process.bpmn` | BPMN đạt cấu trúc/metadata và ID đã chuẩn hóa; chưa có ảnh Modeler |
| 4. Deploy | IN PROGRESS | Finished instance gián tiếp xác nhận definition từng được deploy | Cần deploy lại file sau chuẩn hóa ID và chụp kết quả |
| 5. Chạy end-to-end | IN PROGRESS | `11-rest-final-state.png`: active 0, task 0, finished 2 | Chưa có ảnh Claim/Complete trong Tasklist |
| 6. Củng cố và đóng gói proof | IN PROGRESS | Đã nhập report và một ảnh REST | Evidence bundle chưa đủ để chốt `DONE` |

Codex chỉ cập nhật bảng này và tracker sau khi ảnh/file/log tương ứng đã được
gửi và kiểm tra.

## Final validation

Không cần chạy Ruff, MyPy hoặc pytest nếu Day 1 chỉ thêm BPMN và proof. Validation
phù hợp là:

1. Mở lại `first-process.bpmn` trong Modeler, không có modeling error.
2. Deploy file vào Camunda Run 7.13 thành công.
3. REST query trả về process definition đúng key.
4. Một instance tạo User Task trong Tasklist.
5. Claim và Complete thành công.
6. Cockpit History hoặc REST history xác nhận instance đã kết thúc.
7. Kiểm tra Git diff trước khi commit để không đưa log runtime, credential hoặc
   file tạm vào repository.

## Documentation updates sau khi hoàn thành

Sau khi nhận đủ proof, Codex sẽ:

1. Cập nhật trạng thái D1-01 đến D1-16 dựa trên bằng chứng.
2. Cập nhật bảng Progress trong plan này.
3. Tạo `docs/reports/day-01-report.md` với nội dung ngắn:
   - việc đã hoàn thành;
   - kiến thức đã nghiên cứu và hiểu được;
   - bằng chứng ảnh/file/API;
   - blocker hoặc giới hạn còn lại;
   - kế hoạch chuyển sang Day 2.
4. Nhúng ảnh proof bằng đường dẫn tương đối trong Markdown.
5. Chỉ commit/push report và proof khi người học yêu cầu.
