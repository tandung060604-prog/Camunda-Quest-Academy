"use strict";

const COPY = {
  vi: {
    skip_content: "Bỏ qua điều hướng",
    academy_subtitle: "Đạo viện Điều phối Quy trình",
    nav_map: "Vân du Học đồ",
    nav_playground: "Diễn Pháp Đài · BPMN",
    nav_reference: "Tàng Kinh Các API",
    tour_start: "Dẫn lộ",
    dao_wisdom_label: "Đạo ngôn Học viện",
    dao_wisdom_next: "Đổi đạo ngôn",
    footer_disclaimer: "Khóa học local độc lập, không phải chứng chỉ chính thức của Camunda.",
    ascension_label: "Tấn thăng tu vi",
    home_eyebrow: "Camunda 7 · Học thuật · Thực chiến",
    home_title: "Tu luyện tư duy quy trình. Kiến tạo hệ thống vận hành.",
    home_intro: "Hành trình song ngữ từ BPMN nền tảng đến Camunda 7 production thinking, kết hợp bài giảng, mô phỏng và capstone có thể kiểm chứng.",
    fact_lessons: "Bài học",
    fact_questions: "Câu hỏi",
    fact_labs: "Phòng lab",
    home_start: "Khai mở đạo trình",
    home_lab: "Đến Diễn Pháp Đài",
    home_boundary: "Simulation Mode hoạt động hoàn toàn local và không giả lập kết quả deployment thật.",
    diagram_plate: "Học đồ BPMN động",
    diagram_review: "Thẩm định",
    diagram_persist: "Ghi nhận",
    diagram_caption: "Token di chuyển qua event, human work, gateway và external work. Chuyển động tự tắt khi hệ điều hành yêu cầu reduced motion.",
    dashboard_eyebrow: "Học cung cá nhân",
    dashboard_greeting: "Chào mừng trở lại,",
    cultivation_system: "Hệ tu vi Workflow",
    to_breakthrough: "nữa để tấn thăng cảnh giới",
    highest_realm: "Bạn đã đạt cảnh giới cao nhất.",
    stat_academic_rank: "Học vị",
    stat_xp: "Kinh nghiệm",
    stat_streak: "Liên tục",
    daily_practice: "Công khóa hằng ngày",
    scholarly_seals: "Học ấn thành tựu",
    ethical_effects: "Âm thanh tắt mặc định. Hiệu ứng chỉ mang tính trình bày và tôn trọng reduced motion.",
    sound_on: "Thiền âm: Khởi",
    sound_off: "Thiền âm: Tịch",
    sound_started: "Thiền âm sông, gió, sáo ngũ cung và chuông cổ đã khởi.",
    sound_stopped: "Thiền âm đã trở về tĩnh lặng.",
    sound_unavailable: "Trình duyệt này không hỗ trợ Web Audio.",
    experience_settings: "Điều tức trải nghiệm",
    ambience_level: "Âm nền thiên nhiên",
    effects_level: "Hiệu ứng hành động",
    low_effects: "Chế độ hiệu ứng thấp",
    low_effects_started: "Đã bật chế độ hiệu ứng thấp.",
    low_effects_stopped: "Đã khôi phục hiệu ứng đầy đủ.",
    audio_privacy: "Thiền âm nguyên bản được tổng hợp cục bộ; không tải hay sao chép nhạc bên ngoài.",
    language_changed: "Ngôn ngữ đã chuyển sang Tiếng Việt.",
    map_eyebrow: "12 học vực Camunda 7",
    map_title: "Học đồ Đạo giới",
    map_intro: "Mỗi học vực khai mở theo prerequisite và thành tựu đã được backend xác nhận.",
    map_open: "Tiến vào học vực",
    map_located: "Đã định vị học vực hiện tại trên Đạo giới.",
    lesson_objectives: "Mục tiêu học thuật",
    lesson_complete: "Xác nhận hoàn thành",
    lesson_quiz: "Làm quiz",
    lesson_lab: "Mở phòng lab",
    profile_eyebrow: "Khởi tạo học tịch local",
    profile_title: "Tạo hồ sơ học viên",
    profile_intro: "Hồ sơ và tiến độ được lưu cục bộ. Email là tùy chọn.",
    profile_name: "Danh xưng hiển thị",
    profile_email: "Email (tùy chọn)",
    profile_role: "Học phái khởi đầu",
    profile_submit: "Nhập sơn môn",
    dashboard_map: "Vân du học đồ",
    dashboard_capstone: "Mở capstone Smart Lab",
    dashboard_boss: "Thử thách cao cấp",
    dashboard_assessment: "Đánh giá cuối khóa",
    playground_eyebrow: "Công cụ nghiên cứu Camunda 7",
    playground_title: "Phòng thí nghiệm mô phỏng",
    playground_warning: "Simulation Mode — không phải Camunda Process Engine.",
    playground_boundary: "Không có kết nối, deployment hay process instance thật. Simulation vẫn dùng được hoàn toàn local.",
    bpmn_trainer: "Bộ luyện ký hiệu BPMN động",
    bpmn_trainer_scope: "Bộ luyện nhận diện ngữ nghĩa; đây không phải trình thiết kế BPMN hay bộ kiểm tra XML thực thi.",
    common_mistake: "Lỗi thường gặp:",
    live_disabled: "Live Camunda 7 đang tắt. Simulation vẫn khả dụng; hệ thống không kết nối và không thực hiện deployment nào.",
    cultivation_tools: "Đạo cụ học thuật",
    tool_scroll: "Bí quyển",
    tool_ink: "Bút & nghiên",
    tool_bell: "Chuông tỉnh thức",
    tool_sword: "Kiếm thực hành",
    workshop_eyebrow: "Milestone 11 · Thực hành có hướng dẫn",
    workshop_title: "BPMN Workshop: dựng blueprint quy trình",
    workshop_intro: "Thêm node, tạo Sequence Flow rồi gửi mô hình tới backend để kiểm tra cấu trúc và ngữ nghĩa.",
    workshop_boundary: "Phạm vi một process trong một pool. Workshop không thực thi BPMN XML và không deploy lên Camunda 7.",
    workshop_palette: "Bảng ký hiệu",
    workshop_example: "Nạp ví dụ duyệt mua hàng",
    workshop_clear: "Xóa bản nháp",
    workshop_validate: "Kiểm định blueprint",
    workshop_nodes: "Node trong process",
    workshop_flows: "Sequence Flow",
    workshop_from: "Từ node",
    workshop_to: "Đến node",
    workshop_condition: "Condition (nếu có)",
    workshop_default: "Default Flow",
    workshop_add_flow: "Thêm Sequence Flow",
    workflow_stage_eyebrow: "Milestone 14 · Diễn Pháp Đài",
    workflow_stage_title: "Sân khấu token Smart Lab",
    workflow_stage_intro: "Chạy một path cố định do backend tính toán, sau đó quan sát từng điểm chờ, quyết định, kết thúc hoặc incident.",
    workflow_stage_boundary: "Token chỉ trình bày trace của Simulation Mode; không có process instance hoặc deployment thật.",
    workflow_stage_run: "Khởi động luồng token",
    workflow_trace_label: "Trace đã được backend xác nhận",
    workflow_step: "Bước tiếp",
    workflow_play: "Tự chạy",
    workflow_pause: "Tạm dừng",
    workflow_replay: "Phát lại",
    workflow_raw_result: "Xem JSON trace",
  },
  en: {
    skip_content: "Skip navigation",
    academy_subtitle: "Academy of the Process Way",
    nav_map: "Wayfinder Map",
    nav_playground: "Practice Stage · BPMN",
    nav_reference: "Scripture Hall · API",
    tour_start: "Wayfinder",
    dao_wisdom_label: "Academy Wayfinding Words",
    dao_wisdom_next: "Another reflection",
    footer_disclaimer: "An independent local course, not an official Camunda certification.",
    ascension_label: "Cultivation breakthrough",
    home_eyebrow: "Camunda 7 · Academic · Practice-led",
    home_title: "Cultivate process thinking. Engineer operational systems.",
    home_intro: "A bilingual journey from BPMN foundations to Camunda 7 production thinking, combining scholarship, simulation, and a verifiable capstone.",
    fact_lessons: "Lessons",
    fact_questions: "Questions",
    fact_labs: "Labs",
    home_start: "Begin the curriculum",
    home_lab: "Enter the Practice Stage",
    home_boundary: "Simulation Mode runs entirely locally and never fabricates a successful live deployment.",
    diagram_plate: "Animated BPMN study plate",
    diagram_review: "Review",
    diagram_persist: "Persist",
    diagram_caption: "A token moves through an event, human work, gateway, and external work. Motion stops when the operating system requests reduced motion.",
    dashboard_eyebrow: "Personal academy hall",
    dashboard_greeting: "Welcome back,",
    cultivation_system: "Workflow cultivation system",
    to_breakthrough: "until the next cultivation breakthrough",
    highest_realm: "You have reached the highest realm.",
    stat_academic_rank: "Academic rank",
    stat_xp: "Experience",
    stat_streak: "Practice streak",
    daily_practice: "Daily practice",
    scholarly_seals: "Scholarly seals",
    ethical_effects: "Sound is off by default. Effects are presentational and respect reduced motion.",
    sound_on: "Ambience: On",
    sound_off: "Ambience: Off",
    sound_started: "River, wind, pentatonic flute, and temple-bell ambience is on.",
    sound_stopped: "The ambience has returned to stillness.",
    sound_unavailable: "This browser does not support Web Audio.",
    experience_settings: "Attune the experience",
    ambience_level: "Nature ambience",
    effects_level: "Action effects",
    low_effects: "Low-effects mode",
    low_effects_started: "Low-effects mode enabled.",
    low_effects_stopped: "Full effects restored.",
    audio_privacy: "Original ambience is synthesized locally; no external recording is loaded or copied.",
    language_changed: "Language changed to English.",
    map_eyebrow: "12 Camunda 7 learning regions",
    map_title: "Wayfinder learning atlas",
    map_intro: "Each region opens through prerequisites and backend-verified achievement.",
    map_open: "Enter this region",
    map_located: "Current learning region located on the atlas.",
    lesson_objectives: "Academic objectives",
    lesson_complete: "Confirm completion",
    lesson_quiz: "Take the quiz",
    lesson_lab: "Open the lab",
    profile_eyebrow: "Create a local academic record",
    profile_title: "Create learner profile",
    profile_intro: "Your profile and progress stay local. Email is optional.",
    profile_name: "Display name",
    profile_email: "Email (optional)",
    profile_role: "Starting discipline",
    profile_submit: "Enter the academy",
    dashboard_map: "Open curriculum map",
    dashboard_capstone: "Open Smart Lab capstone",
    dashboard_boss: "Boss challenges",
    dashboard_assessment: "Final assessment",
    playground_eyebrow: "Camunda 7 research tools",
    playground_title: "Simulation Playground",
    playground_warning: "Simulation Mode — not the Camunda Process Engine.",
    playground_boundary: "There is no real connection, deployment, or process instance. Simulation remains fully local.",
    bpmn_trainer: "Animated BPMN element trainer",
    bpmn_trainer_scope: "A semantic recognition trainer; it is not a BPMN modeler or executable XML validator.",
    common_mistake: "Common mistake:",
    live_disabled: "Live Camunda 7 is disabled. Simulation remains available; no connection was made and no deployment occurred.",
    cultivation_tools: "Scholar's cultivation tools",
    tool_scroll: "Process scroll",
    tool_ink: "Brush & inkstone",
    tool_bell: "Mindfulness bell",
    tool_sword: "Practice sword",
    workshop_eyebrow: "Milestone 11 · Guided practice",
    workshop_title: "BPMN Workshop: build a process blueprint",
    workshop_intro: "Add nodes, create Sequence Flows, and send the model to the backend for structural and semantic checks.",
    workshop_boundary: "Scope: one process in one pool. The workshop does not execute BPMN XML or deploy to Camunda 7.",
    workshop_palette: "Element palette",
    workshop_example: "Load purchase approval example",
    workshop_clear: "Clear draft",
    workshop_validate: "Validate blueprint",
    workshop_nodes: "Process nodes",
    workshop_flows: "Sequence Flows",
    workshop_from: "Source node",
    workshop_to: "Target node",
    workshop_condition: "Condition (optional)",
    workshop_default: "Default Flow",
    workshop_add_flow: "Add Sequence Flow",
    workflow_stage_eyebrow: "Milestone 14 · Practice Stage",
    workflow_stage_title: "Smart Lab token stage",
    workflow_stage_intro: "Run a fixed path calculated by the backend, then inspect each wait state, decision, ending, or incident.",
    workflow_stage_boundary: "The token presents a Simulation Mode trace only; no real process instance or deployment exists.",
    workflow_stage_run: "Start token flow",
    workflow_trace_label: "Backend-confirmed trace",
    workflow_step: "Next step",
    workflow_play: "Play trace",
    workflow_pause: "Pause",
    workflow_replay: "Replay",
    workflow_raw_result: "View trace JSON",
  },
};

const TOUR_COPY = {
  vi: {
    kicker: "Dẫn lộ nhập môn",
    close: "Khép dẫn lộ",
    skip: "Tự vân du",
    back: "Hồi bước",
    next: "Tiếp bước",
    finish: "Khai mở đạo trình",
    counter: (current, total) => `Bước ${current} / ${total}`,
    completed: "Đã hoàn thành dẫn lộ. Bạn có thể mở lại bằng nút Dẫn lộ.",
    dismissed: "Đã khép dẫn lộ. Nút Dẫn lộ luôn sẵn sàng trên thanh đầu trang.",
    steps: {
      brand: ["Sơn môn Camunda Quest", "Nhấn huy hiệu học viện để trở về trang chính từ bất kỳ học vực nào."],
      navigation: ["Ba lối học trọng yếu", "Vân du học đồ 12 vùng, vào Diễn Pháp Đài để mô phỏng, hoặc tra cứu Tàng Kinh Các API."],
      language: ["Song ngữ Việt – Anh", "Đổi ngôn ngữ trình bày tại đây. Tiến độ và kết quả học tập không bị thay đổi."],
      settings: ["Điều tức trải nghiệm", "Khởi thiền âm khi bạn muốn, điều hòa âm lượng hoặc dùng chế độ hiệu ứng thấp để giữ tâm trí an định."],
      home: ["Khởi hành theo lộ trình học thuật", "Bắt đầu từ nền tảng BPMN, tiến qua bài học, quiz, lab và capstone Camunda 7."],
      home_bpmn: ["Quan sát token BPMN", "Sơ đồ động giúp bạn nhìn thấy token đi qua event, task và gateway; đây vẫn là Simulation Mode local."],
      onboarding: ["Khởi tạo học tịch local", "Hồ sơ này lưu hành trình tu luyện trên máy của bạn. Email là tùy chọn."],
      onboarding_form: ["Chọn danh xưng và học phái", "Điền tên hiển thị, chọn vai trò khởi đầu rồi bước vào học viện. Bạn có thể đổi hồ sơ sau."],
      map_gate: ["Cổng tấn thăng", "Tu vi chỉ tăng khi bạn đủ XP và hoàn thành các năng lực bắt buộc đã được backend xác nhận."],
      map_path: ["Vân du mười hai học vực", "Mỗi vùng khai mở theo prerequisite. Hãy theo đạo lộ được đề xuất để không bỏ sót căn cơ."],
      dashboard: ["Động phủ học tập", "Nơi này tổng hợp tu vi, học vị, XP, chuỗi học và nhịp rèn luyện hằng ngày của bạn."],
      artifacts: ["Đạo cụ học thuật", "Các pháp khí là biểu tượng của năng lực đã đạt, không phải vật phẩm ngẫu nhiên hay cơ chế trả phí."],
      lesson: ["Bí quyển bài học", "Mỗi chương được trình bày thành các phiến kiến thức: khái niệm, ví dụ, kiểm tra và thử thách."],
      lesson_toc: ["Dẫn lộ chương mục", "Mục lục bám theo vị trí đọc và thanh tiến độ chỉ phản ánh việc đọc trên thiết bị này."],
      lesson_actions: ["Chứng nhận học tập", "Sau khi học xong, xác nhận hoàn thành rồi tiếp tục với quiz hoặc lab để chứng minh năng lực."],
      playground: ["Xưởng dựng BPMN", "Dùng điều khiển có nhãn để thêm node, nối Sequence Flow và gửi blueprint tới backend kiểm định."],
      workflow: ["Diễn Pháp Đài", "Chạy trace do backend tính toán để quan sát wait state, gateway, kết thúc và technical incident."],
      page: ["Nội dung học vực hiện tại", "Đây là khu vực làm việc chính. Hoàn thành hoạt động để tiến độ được backend ghi nhận."],
    },
  },
  en: {
    kicker: "Academy orientation",
    close: "Close guide",
    skip: "Skip",
    back: "Back",
    next: "Continue",
    finish: "Begin cultivation",
    counter: (current, total) => `Step ${current} / ${total}`,
    completed: "Wayfinding complete. You can reopen it from the Wayfinder button.",
    dismissed: "Wayfinding closed. The Wayfinder button remains available in the header.",
    steps: {
      brand: ["Camunda Quest Academy", "Select the academy seal to return home from any learning region."],
      navigation: ["Three essential paths", "Open the 12-region map, practise in the BPMN Lab, or inspect the local API reference."],
      language: ["Vietnamese and English", "Change presentation language here. Your learning progress and results remain unchanged."],
      settings: ["Shape your experience", "Opt in to ambience, set separate sound levels, or enable low-effects mode for comfortable study."],
      home: ["Follow the academic path", "Start with BPMN foundations, then progress through lessons, quizzes, labs, and the Camunda 7 capstone."],
      home_bpmn: ["Observe the BPMN token", "The animated plate shows a token crossing events, tasks, and gateways while remaining a local Simulation Mode."],
      onboarding: ["Create a local learner record", "This profile stores your cultivation journey on this device. Email is optional."],
      onboarding_form: ["Choose your name and discipline", "Enter a display name, select a starting role, and enter the academy. Profiles can be changed later."],
      map_gate: ["Breakthrough gate", "Your realm advances only when you have enough XP and backend-confirmed mastery of the required competencies."],
      map_path: ["Twelve learning regions", "Each region follows prerequisites. Use the recommended action to preserve the foundation sequence."],
      dashboard: ["Learning sanctuary", "This space gathers your realm, academic rank, XP, study streak, and daily practice rhythm."],
      artifacts: ["Scholarly artifacts", "Artifacts represent earned competencies; there are no random drops or paid mechanics."],
      lesson: ["Academic lesson scroll", "Each chapter becomes a study plate for concepts, examples, knowledge checks, and challenges."],
      lesson_toc: ["Chapter guide", "The table of contents follows your reading position; device-local reading progress does not award completion."],
      lesson_actions: ["Record achievement", "After studying, confirm completion and continue to a quiz or lab to demonstrate mastery."],
      playground: ["BPMN blueprint workshop", "Use labelled controls to add nodes, connect Sequence Flows, and submit the blueprint for backend validation."],
      workflow: ["Practice Stage", "Run a backend-calculated trace to inspect wait states, gateways, endings, and technical incidents."],
      page: ["Current learning activity", "This is the primary workspace. Complete its activity for backend-recorded progress."],
    },
  },
};

const DAO_QUOTES = {
  vi: [
    "Đạo không chỉ là con đường qua thế giới; đó còn là lối quay vào bên trong.",
    "Đạo của quy trình không nằm ở số lượng ký hiệu, mà ở chỗ mỗi người hiểu bước tiếp theo của mình.",
    "Nước chảy tìm nơi thấp; token đi an nhiên trên một luồng đã được định nghĩa sáng rõ.",
    "Gateway chỉ sáng khi quyết định sáng. Điều kiện mờ thì vạn nhánh đều hóa mê lộ.",
    "Incident không phải thất bại; đó là tiếng chuông chỉ nơi hệ thống cần được quán chiếu sâu hơn.",
    "Học một task để hiểu một vai trò. Nối một flow để hiểu một lời hứa.",
    "Chớ vội deploy điều chưa thể giải thích. Tĩnh trước mô hình, sáng trong vận hành.",
    "Tu vi không đến từ XP đơn độc; năng lực được chứng minh qua từng công khóa.",
    "Quy trình tốt như hơi thở: có khởi đầu, có nhịp chờ và có kết thúc rõ ràng.",
  ],
  en: [
    "The Way is not only a road through the world; it is also a path returning inward.",
    "The Way of process is not the number of symbols, but whether each person knows the next step.",
    "Water seeks the low ground; a token moves calmly through a clearly defined flow.",
    "A gateway is clear only when its decision is clear. Vague conditions turn every branch into a maze.",
    "An incident is not defeat; it is a bell revealing where the system deserves deeper attention.",
    "Study one task to understand a role. Connect one flow to understand a promise.",
    "Do not deploy what you cannot explain. Be still before the model and clear in operation.",
    "A realm is not reached by XP alone; capability is demonstrated through deliberate practice.",
    "A sound process resembles breath: a clear beginning, a rhythm of waiting, and a definite end.",
  ],
};

const QUEST_COPY = {
  vi: {
    "quiz-step": ["Bước quiz", "Nộp một lượt làm quiz."],
    "three-correct": ["Ba câu đúng", "Trả lời đúng ba câu hỏi quiz."],
    "lab-step": ["Bước lab", "Nộp một lượt thực hành lab."],
    "xp-sprint": ["Nước rút XP", "Nhận 50 XP từ các thành tựu học tập."],
    "two-actions": ["Hai hành động ý nghĩa", "Hoàn thành hai hành động học tập có ý nghĩa."],
  },
  en: {
    "quiz-step": ["Quiz Step", "Submit one quiz attempt."],
    "three-correct": ["Three Correct", "Answer three quiz questions correctly."],
    "lab-step": ["Lab Step", "Submit one lab attempt."],
    "xp-sprint": ["XP Sprint", "Earn 50 XP from learning achievements."],
    "two-actions": ["Two Meaningful Actions", "Complete two meaningful learning actions."],
  },
};

const BADGE_COPY = {
  vi: {
    "first-process": ["Quy trình đầu tiên", "Hoàn thành bài học bắt buộc đầu tiên."],
    "bpmn-explorer": ["Nhà thám hiểm BPMN", "Hoàn thành học vực Nền tảng BPMN."],
    "gateway-guardian": ["Hộ pháp Gateway", "Hoàn thành học vực Cổng rẽ nhánh."],
    "expression-navigator": ["Người dẫn đường biểu thức", "Hoàn thành học vực Biến và biểu thức."],
    "human-task-hero": ["Anh hùng tác vụ con người", "Hoàn thành học vực Human Task và biểu mẫu."],
    "external-task-specialist": ["Chuyên gia External Task", "Hoàn thành học vực Service Task và External Task."],
    "event-handler": ["Người điều phối sự kiện", "Hoàn thành học vực Sự kiện và thông điệp."],
    "incident-resolver": ["Người hóa giải incident", "Hoàn thành học vực Job, lỗi và incident."],
    "dmn-strategist": ["Chiến lược gia DMN", "Hoàn thành học vực DMN."],
    "testing-champion": ["Quán quân kiểm thử", "Vượt qua mọi quiz hiện có trong chương trình."],
    "final-project-finisher": ["Người hoàn thành đại dự án", "Hoàn thành capstone Smart Lab Purchase Approval."],
    "camunda-quest-graduate": ["Học giả Camunda Quest", "Đáp ứng toàn bộ điều kiện hoàn thành khóa học local."],
  },
  en: {
    "first-process": ["First Process", "Complete your first required lesson."],
    "bpmn-explorer": ["BPMN Explorer", "Complete the BPMN Foundation module."],
    "gateway-guardian": ["Gateway Guardian", "Complete the Gateways module."],
    "expression-navigator": ["Expression Navigator", "Complete Variables and Expressions."],
    "human-task-hero": ["Human Task Hero", "Complete Human Tasks and Forms."],
    "external-task-specialist": ["External Task Specialist", "Complete Service Tasks and External Tasks."],
    "event-handler": ["Event Handler", "Complete Events and Messages."],
    "incident-resolver": ["Incident Resolver", "Complete Jobs, Errors, and Incidents."],
    "dmn-strategist": ["DMN Strategist", "Complete the DMN module."],
    "testing-champion": ["Testing Champion", "Pass every available curriculum quiz."],
    "final-project-finisher": ["Final Project Finisher", "Complete the Smart Lab Purchase Approval capstone."],
    "camunda-quest-graduate": ["Camunda Quest Graduate", "Meet all local course-completion requirements."],
  },
};

const BPMN_COPY = {
  vi: {
    "start-event": ["Sự kiện bắt đầu", "Đánh dấu nơi một process instance bắt đầu.", "Dùng nhiều start event không phân loại mà không có trigger riêng."],
    "end-event": ["Sự kiện kết thúc", "Đánh dấu một nhánh đã hoàn tất và kết quả cuối của nó.", "Xem một task không có outgoing flow như một kết thúc tường minh."],
    "user-task": ["User Task · Tác vụ người dùng", "Chờ công việc do con người thực hiện, thường được hoàn tất qua Tasklist.", "Dùng User Task cho thao tác REST hoặc cơ sở dữ liệu tự động."],
    "exclusive-gateway": ["Exclusive Gateway · Cổng độc quyền", "Chọn một outgoing path có điều kiện đúng.", "Để điều kiện chồng lấn mà không có thứ tự hay default flow rõ ràng."],
    "parallel-gateway": ["Parallel Gateway · Cổng song song", "Tạo hoặc đồng bộ các token path chạy đồng thời.", "Đặt điều kiện trên các outgoing sequence flow song song."],
    "message-event": ["Sự kiện bắt thông điệp", "Chờ một message được correlate với tên message tường minh.", "Nhầm message với sequence flow nội bộ."],
    "pool-lane": ["Pool và Lane", "Tách participant và phân vùng trách nhiệm bên trong một participant.", "Mô hình hóa vendor bên ngoài như một lane nội bộ."],
    "message-flow": ["Message Flow · Luồng thông điệp", "Biểu diễn giao tiếp giữa các participant tách biệt.", "Vẽ message flow giữa các activity trong cùng một pool."],
  },
  en: {
    "start-event": ["Start Event", "Marks where a process instance begins.", "Using multiple unqualified starts without distinct triggers."],
    "end-event": ["End Event", "Marks a completed path and its end result.", "Treating a task with no outgoing flow as an explicit end."],
    "user-task": ["User Task", "Waits for human work, commonly completed through Tasklist.", "Using it for an automated REST or database operation."],
    "exclusive-gateway": ["Exclusive Gateway", "Selects one outgoing path whose condition is true.", "Overlapping conditions without a clear order or default flow."],
    "parallel-gateway": ["Parallel Gateway", "Creates or synchronizes concurrent token paths.", "Using conditions on parallel outgoing sequence flows."],
    "message-event": ["Message Catch Event", "Waits for a correlated message with an explicit message name.", "Confusing a message with an internal sequence flow."],
    "pool-lane": ["Pool and Lane", "Separates participants and partitions responsibility inside one participant.", "Modeling an external vendor as an internal lane."],
    "message-flow": ["Message Flow", "Represents communication between separate participants.", "Drawing it between activities inside the same pool."],
  },
};

const MODULE_TITLES = {
  vi: {
    "module-00": "Định hướng", "module-01": "Nền tảng quy trình", "module-02": "Nền tảng BPMN",
    "module-03": "Cổng rẽ nhánh", "module-04": "Biến và biểu thức", "module-05": "Tác vụ người dùng và biểu mẫu",
    "module-06": "Service Task và External Task", "module-07": "Sự kiện và thông điệp", "module-08": "Job, lỗi và incident",
    "module-09": "Quyết định DMN", "module-10": "Tích hợp engine-rest", "module-11": "Kiểm thử và tư duy production",
  },
  en: {
    "module-00": "Orientation", "module-01": "Process Foundation", "module-02": "BPMN Foundation",
    "module-03": "Gateways", "module-04": "Variables and Expressions", "module-05": "Human Tasks and Forms",
    "module-06": "Service Tasks and External Tasks", "module-07": "Events and Messages", "module-08": "Jobs, Errors, and Incidents",
    "module-09": "DMN", "module-10": "Integration", "module-11": "Testing and Production Thinking",
  },
};

const localeKey = "cqa-locale";
const soundKey = "cqa-sound-enabled";
const ambienceLevelKey = "cqa-ambience-level";
const effectsLevelKey = "cqa-effects-level";
const lowEffectsKey = "cqa-low-effects";
const daoQuoteKey = "cqa-dao-quote-index";
const liveStatus = document.querySelector("[data-live-status]");
let locale = localStorage.getItem(localeKey) === "en" ? "en" : "vi";
let soundEnabled = localStorage.getItem(soundKey) === "true";
let ambienceLevel = Math.max(0, Math.min(1, Number(localStorage.getItem(ambienceLevelKey) || 35) / 100));
let effectsLevel = Math.max(0, Math.min(1, Number(localStorage.getItem(effectsLevelKey) || 60) / 100));
let lowEffects = localStorage.getItem(lowEffectsKey) === "true";
let audioContext = null;
let ambience = null;
let ambienceBellTimer = null;
let ambienceFluteTimer = null;
let zenPhraseIndex = 0;
let daoQuoteIndex = Number.parseInt(localStorage.getItem(daoQuoteKey) || "0", 10) || 0;

function announce(message) {
  if (liveStatus) liveStatus.textContent = message;
}

function applyLocale(nextLocale, shouldAnnounce = false) {
  locale = nextLocale === "en" ? "en" : "vi";
  localStorage.setItem(localeKey, locale);
  document.documentElement.lang = locale;
  document.documentElement.dataset.locale = locale;
  document.querySelectorAll("[data-i18n]").forEach((element) => {
    const value = COPY[locale][element.dataset.i18n];
    if (value) element.textContent = value;
  });
  document.querySelectorAll("[data-locale-choice]").forEach((button) => {
    button.setAttribute("aria-pressed", String(button.dataset.localeChoice === locale));
  });
  const settingsSummary = document.querySelector("[data-experience-settings-summary]");
  if (settingsSummary) settingsSummary.setAttribute("aria-label", COPY[locale].experience_settings);
  document.querySelectorAll("[data-module-title]").forEach((element) => {
    const value = MODULE_TITLES[locale][element.dataset.moduleTitle];
    if (value) element.textContent = value;
  });
  document.querySelectorAll("[data-quest-copy]").forEach((element) => {
    const value = QUEST_COPY[locale][element.dataset.questCopy];
    if (!value) return;
    const title = element.querySelector("[data-quest-title]");
    const description = element.querySelector("[data-quest-description]");
    if (title) title.textContent = value[0];
    if (description) description.textContent = value[1];
  });
  document.querySelectorAll("[data-badge-copy]").forEach((element) => {
    const value = BADGE_COPY[locale][element.dataset.badgeCopy];
    if (!value) return;
    const title = element.querySelector("[data-badge-title]");
    const description = element.querySelector("[data-badge-description]");
    if (title) title.textContent = value[0];
    if (description) description.textContent = value[1];
  });
  document.querySelectorAll("[data-bpmn-copy]").forEach((element) => {
    const value = BPMN_COPY[locale][element.dataset.bpmnCopy];
    if (!value) return;
    const name = element.querySelector("[data-bpmn-name]");
    const use = element.querySelector("[data-bpmn-use]");
    const mistake = element.querySelector("[data-bpmn-mistake]");
    if (name) name.textContent = value[0];
    if (use) use.textContent = value[1];
    if (mistake) mistake.textContent = value[2];
  });
  renderDaoQuote();
  updateSoundLabel();
  document.dispatchEvent(new CustomEvent("cqa:locale-change", {detail: {locale}}));
  if (shouldAnnounce) announce(COPY[locale].language_changed);
}

function updateSoundLabel() {
  const label = document.querySelector("[data-sound-label]");
  const button = document.querySelector("[data-sound-toggle]");
  const value = COPY[locale][soundEnabled ? "sound_on" : "sound_off"];
  if (label) label.textContent = value;
  if (button) {
    button.setAttribute("aria-label", value);
    button.setAttribute("aria-pressed", String(soundEnabled));
  }
}

function applyExperienceSettings(shouldAnnounce = false) {
  document.body.dataset.lowEffects = String(lowEffects);
  const ambienceControl = document.querySelector("[data-ambience-level]");
  const effectsControl = document.querySelector("[data-effects-level]");
  const lowEffectsControl = document.querySelector("[data-low-effects-toggle]");
  const ambienceValue = document.querySelector("[data-ambience-value]");
  const effectsValue = document.querySelector("[data-effects-value]");
  if (ambienceControl) ambienceControl.value = String(Math.round(ambienceLevel * 100));
  if (effectsControl) effectsControl.value = String(Math.round(effectsLevel * 100));
  if (lowEffectsControl) lowEffectsControl.checked = lowEffects;
  if (ambienceValue) ambienceValue.textContent = `${Math.round(ambienceLevel * 100)}%`;
  if (effectsValue) effectsValue.textContent = `${Math.round(effectsLevel * 100)}%`;
  if (ambience?.master && audioContext) {
    const now = audioContext.currentTime;
    ambience.master.gain.cancelScheduledValues(now);
    ambience.master.gain.setTargetAtTime(Math.max(ambienceLevel * 0.4, 0.0001), now, 0.08);
  }
  document.dispatchEvent(new CustomEvent("cqa:effects-mode-change", {detail: {lowEffects}}));
  applyScholarCursorMode();
  if (shouldAnnounce) announce(COPY[locale][lowEffects ? "low_effects_started" : "low_effects_stopped"]);
}

function renderDaoQuote() {
  const quote = document.querySelector("[data-dao-quote]");
  const source = document.querySelector("[data-dao-source]");
  if (!quote || !source) return;
  const collection = DAO_QUOTES[locale];
  daoQuoteIndex = ((daoQuoteIndex % collection.length) + collection.length) % collection.length;
  quote.textContent = collection[daoQuoteIndex];
  source.textContent = locale === "vi"
    ? `Camunda Quest · Đạo ngôn ${String(daoQuoteIndex + 1).padStart(2, "0")}`
    : `Camunda Quest · Wayfinding word ${String(daoQuoteIndex + 1).padStart(2, "0")}`;
}

document.querySelector("[data-dao-next]")?.addEventListener("click", () => {
  const wisdom = document.querySelector("[data-dao-wisdom]");
  daoQuoteIndex = (daoQuoteIndex + 1) % DAO_QUOTES[locale].length;
  localStorage.setItem(daoQuoteKey, String(daoQuoteIndex));
  if (wisdom && !lowEffects) wisdom.classList.add("is-changing");
  window.setTimeout(() => {
    renderDaoQuote();
    wisdom?.classList.remove("is-changing");
  }, lowEffects ? 0 : 170);
});

const scholarCursor = document.querySelector("[data-scholar-cursor]");
const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)");

function applyScholarCursorMode() {
  const enabled = Boolean(scholarCursor && finePointer.matches && !lowEffects);
  document.body.dataset.customCursor = String(enabled);
  if (scholarCursor) scholarCursor.hidden = !enabled;
}

document.addEventListener("pointermove", (event) => {
  if (!scholarCursor || document.body.dataset.customCursor !== "true") return;
  scholarCursor.hidden = false;
  scholarCursor.style.transform = `translate3d(${event.clientX}px, ${event.clientY}px, 0)`;
  const target = event.target instanceof Element ? event.target : null;
  scholarCursor.classList.toggle("is-interactive", Boolean(target?.closest("a, button, summary, [role='button']")));
  scholarCursor.classList.toggle("is-writing", Boolean(target?.closest("input, textarea, select, [contenteditable='true']")));
}, {passive: true});

document.addEventListener("pointerdown", () => scholarCursor?.classList.add("is-pressed"));
document.addEventListener("pointerup", () => scholarCursor?.classList.remove("is-pressed"));
document.documentElement.addEventListener("pointerleave", () => {
  if (scholarCursor) scholarCursor.hidden = true;
});
finePointer.addEventListener("change", applyScholarCursorMode);

document.querySelector("[data-map-locate]")?.addEventListener("click", () => {
  const currentRegion = document.querySelector(".dao-region[aria-current='step']");
  if (!currentRegion) return;
  currentRegion.scrollIntoView({
    behavior: prefersCalmTour() ? "auto" : "smooth",
    block: "center",
    inline: "center",
  });
  const entry = currentRegion.querySelector("a, button");
  if (entry instanceof HTMLElement) {
    window.setTimeout(() => entry.focus({preventScroll: true}), prefersCalmTour() ? 0 : 360);
  }
  announce(COPY[locale].map_located);
});

const guidedTourKey = "cqa-guided-tour-completed-v1";
const guidedTour = document.querySelector("[data-guided-tour]");
const tourDialog = document.querySelector("[data-tour-dialog]");
const tourSpotlight = document.querySelector("[data-tour-spotlight]");
const tourPointer = document.querySelector("[data-tour-pointer]");
const tourInertRegions = [...document.querySelectorAll(".site-header, #main-content, footer")];
let tourSteps = [];
let tourStepIndex = 0;
let tourTarget = null;
let tourPriorFocus = null;
let tourPositionFrame = null;
let tourSettleTimer = null;

function pageTourSteps() {
  const path = window.location.pathname;
  if (path === "/") {
    return [
      {selector: ".hero-copy", copy: "home"},
      {selector: ".bpmn-manuscript", copy: "home_bpmn"},
    ];
  }
  if (path === "/onboarding") {
    return [
      {selector: ".form-panel", copy: "onboarding"},
      {selector: ".form-panel form", copy: "onboarding_form"},
    ];
  }
  if (path === "/map") {
    return [
      {selector: ".cultivation-gate", copy: "map_gate"},
      {selector: ".mountain-path", copy: "map_path"},
    ];
  }
  if (/^\/learners\/[^/]+\/dashboard$/.test(path)) {
    return [
      {selector: ".sanctuary-hero", copy: "dashboard"},
      {selector: ".artifact-sanctuary", copy: "artifacts"},
    ];
  }
  if (path.startsWith("/lessons/")) {
    return [
      {selector: ".scroll-cover", copy: "lesson"},
      {selector: ".lesson-toc-panel", copy: "lesson_toc"},
      {selector: ".lesson-resources", copy: "lesson_actions"},
    ];
  }
  if (path === "/playground") {
    return [
      {selector: "[data-bpmn-workshop]", copy: "playground"},
      {selector: "[data-workflow-lab]", copy: "workflow"},
    ];
  }
  return [{selector: "#main-content h1", copy: "page"}];
}

function buildGuidedTour() {
  const proposedSteps = [
    {selector: ".brand", copy: "brand"},
    ...pageTourSteps(),
    {selector: ".main-nav", copy: "navigation"},
    {selector: ".locale-switch", copy: "language"},
    {selector: ".experience-settings", copy: "settings"},
  ];
  return proposedSteps.flatMap((step) => {
    const target = document.querySelector(step.selector);
    if (!target || target.getClientRects().length === 0) return [];
    return [{...step, target}];
  });
}

function prefersCalmTour() {
  return lowEffects || window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

function setTourRegionsInert(value) {
  tourInertRegions.forEach((region) => {
    region.inert = value;
  });
}

function positionGuidedTour() {
  tourPositionFrame = null;
  if (!guidedTour || guidedTour.hidden || !tourTarget || !tourDialog || !tourSpotlight || !tourPointer) return;
  const viewportWidth = window.innerWidth;
  const viewportHeight = window.innerHeight;
  const targetRect = tourTarget.getBoundingClientRect();
  if (targetRect.bottom < 0 || targetRect.top > viewportHeight) {
    tourSpotlight.style.opacity = "0";
    tourPointer.style.opacity = "0";
    return;
  }

  const padding = 10;
  const spotTop = Math.max(8, targetRect.top - padding);
  const spotLeft = Math.max(8, targetRect.left - padding);
  const spotRight = Math.min(viewportWidth - 8, targetRect.right + padding);
  const spotBottom = Math.min(viewportHeight - 8, targetRect.bottom + padding);
  tourSpotlight.style.top = `${spotTop}px`;
  tourSpotlight.style.left = `${spotLeft}px`;
  tourSpotlight.style.width = `${Math.max(24, spotRight - spotLeft)}px`;
  tourSpotlight.style.height = `${Math.max(24, spotBottom - spotTop)}px`;
  tourSpotlight.style.opacity = "1";

  const dialogRect = tourDialog.getBoundingClientRect();
  const dialogWidth = dialogRect.width;
  const dialogHeight = dialogRect.height;
  const margin = 18;
  let dialogTop;
  if (spotBottom + margin + dialogHeight <= viewportHeight - 10) {
    dialogTop = spotBottom + margin;
  } else if (spotTop - margin - dialogHeight >= 10) {
    dialogTop = spotTop - margin - dialogHeight;
  } else {
    dialogTop = Math.max(10, viewportHeight - dialogHeight - 12);
  }
  const preferredLeft = spotLeft + (spotRight - spotLeft - dialogWidth) / 2;
  const dialogLeft = Math.max(10, Math.min(viewportWidth - dialogWidth - 10, preferredLeft));
  tourDialog.style.top = `${dialogTop}px`;
  tourDialog.style.left = `${dialogLeft}px`;

  const pointerLeft = Math.max(8, Math.min(viewportWidth - 34, spotLeft + Math.min(44, (spotRight - spotLeft) * 0.22)));
  const pointerTop = Math.max(6, Math.min(viewportHeight - 38, spotTop - 18));
  tourPointer.style.left = `${pointerLeft}px`;
  tourPointer.style.top = `${pointerTop}px`;
  tourPointer.style.opacity = "1";
}

function requestTourPosition() {
  if (tourPositionFrame || !guidedTour || guidedTour.hidden) return;
  tourPositionFrame = window.requestAnimationFrame(positionGuidedTour);
}

function renderGuidedTourStep() {
  if (!guidedTour || !tourDialog || !tourSteps.length) return;
  const step = tourSteps[tourStepIndex];
  const copy = TOUR_COPY[locale];
  const [title, description] = copy.steps[step.copy];
  tourTarget = step.target;
  guidedTour.querySelector("[data-tour-kicker]").textContent = copy.kicker;
  guidedTour.querySelector("[data-tour-title]").textContent = title;
  guidedTour.querySelector("[data-tour-description]").textContent = description;
  guidedTour.querySelector("[data-tour-step-count]").textContent = copy.counter(tourStepIndex + 1, tourSteps.length);
  guidedTour.querySelector("[data-tour-close]").setAttribute("aria-label", copy.close);
  guidedTour.querySelector("[data-tour-skip]").textContent = copy.skip;
  guidedTour.querySelector("[data-tour-back]").textContent = copy.back;
  guidedTour.querySelector("[data-tour-back]").disabled = tourStepIndex === 0;
  guidedTour.querySelector("[data-tour-next]").textContent = tourStepIndex === tourSteps.length - 1 ? copy.finish : copy.next;
  const progress = guidedTour.querySelector("[data-tour-progress]");
  progress.replaceChildren(...tourSteps.map((_item, index) => {
    const mark = document.createElement("i");
    if (index === tourStepIndex) mark.className = "is-current";
    if (index < tourStepIndex) mark.className = "is-complete";
    return mark;
  }));

  if (tourSettleTimer) window.clearTimeout(tourSettleTimer);
  tourTarget.scrollIntoView({
    behavior: prefersCalmTour() ? "auto" : "smooth",
    block: "center",
    inline: "nearest",
  });
  positionGuidedTour();
  tourSettleTimer = window.setTimeout(positionGuidedTour, prefersCalmTour() ? 0 : 360);
}

function closeGuidedTour(completed = false) {
  if (!guidedTour || guidedTour.hidden) return;
  guidedTour.hidden = true;
  document.body.dataset.tourActive = "false";
  setTourRegionsInert(false);
  localStorage.setItem(guidedTourKey, "true");
  if (tourSettleTimer) window.clearTimeout(tourSettleTimer);
  tourSettleTimer = null;
  tourTarget = null;
  const message = TOUR_COPY[locale][completed ? "completed" : "dismissed"];
  announce(message);
  if (tourPriorFocus instanceof HTMLElement) tourPriorFocus.focus();
}

function moveGuidedTour(direction) {
  if (!guidedTour || guidedTour.hidden) return;
  const nextIndex = tourStepIndex + direction;
  if (nextIndex >= tourSteps.length) {
    closeGuidedTour(true);
    return;
  }
  if (nextIndex < 0) return;
  tourStepIndex = nextIndex;
  renderGuidedTourStep();
}

function startGuidedTour() {
  if (!guidedTour || !tourDialog) return;
  tourSteps = buildGuidedTour();
  if (!tourSteps.length) return;
  tourPriorFocus = document.activeElement;
  tourStepIndex = 0;
  guidedTour.hidden = false;
  document.body.dataset.tourActive = "true";
  setTourRegionsInert(true);
  renderGuidedTourStep();
  tourDialog.focus({preventScroll: true});
}

document.querySelectorAll("[data-tour-start]").forEach((button) => {
  button.addEventListener("click", startGuidedTour);
});
guidedTour?.querySelector("[data-tour-close]")?.addEventListener("click", () => closeGuidedTour(false));
guidedTour?.querySelector("[data-tour-skip]")?.addEventListener("click", () => closeGuidedTour(false));
guidedTour?.querySelector("[data-tour-back]")?.addEventListener("click", () => moveGuidedTour(-1));
guidedTour?.querySelector("[data-tour-next]")?.addEventListener("click", () => moveGuidedTour(1));

document.addEventListener("keydown", (event) => {
  if (!guidedTour || guidedTour.hidden || !tourDialog) return;
  if (event.key === "Escape") {
    event.preventDefault();
    closeGuidedTour(false);
    return;
  }
  if (event.key === "ArrowRight") {
    event.preventDefault();
    moveGuidedTour(1);
    return;
  }
  if (event.key === "ArrowLeft") {
    event.preventDefault();
    moveGuidedTour(-1);
    return;
  }
  if (event.key !== "Tab") return;
  const controls = [...tourDialog.querySelectorAll("button:not([disabled])")];
  if (!controls.length) return;
  const first = controls[0];
  const last = controls[controls.length - 1];
  if (!controls.includes(document.activeElement)) {
    event.preventDefault();
    (event.shiftKey ? last : first).focus();
  } else if (event.shiftKey && document.activeElement === first) {
    event.preventDefault();
    last.focus();
  } else if (!event.shiftKey && document.activeElement === last) {
    event.preventDefault();
    first.focus();
  }
});

window.addEventListener("resize", requestTourPosition);
window.addEventListener("scroll", requestTourPosition, {passive: true});
document.addEventListener("cqa:locale-change", () => {
  if (guidedTour && !guidedTour.hidden) renderGuidedTourStep();
});

if (guidedTour && localStorage.getItem(guidedTourKey) !== "true") {
  window.setTimeout(startGuidedTour, prefersCalmTour() ? 250 : 850);
}

function getAudioContext() {
  const AudioEngine = window.AudioContext || window.webkitAudioContext;
  if (!AudioEngine) return null;
  audioContext ||= new AudioEngine();
  if (audioContext.state === "suspended") void audioContext.resume();
  return audioContext;
}

function createNoiseBuffer(context, seconds = 4) {
  const frameCount = context.sampleRate * seconds;
  const buffer = context.createBuffer(1, frameCount, context.sampleRate);
  const channel = buffer.getChannelData(0);
  let rollingSample = 0;
  for (let index = 0; index < frameCount; index += 1) {
    const whiteNoise = Math.random() * 2 - 1;
    rollingSample = rollingSample * 0.985 + whiteNoise * 0.015;
    channel[index] = Math.max(-1, Math.min(1, rollingSample * 5));
  }
  return buffer;
}

const ZEN_FLUTE_PHRASES = [
  [[293.66, 0, 1.7], [349.23, 1.8, 1.35], [440, 3.45, 2.1]],
  [[392, 0, 1.5], [349.23, 1.65, 1.25], [293.66, 3.2, 2.2]],
  [[293.66, 0, 1.4], [392, 1.7, 1.6], [523.25, 3.7, 1.9]],
  [[440, 0, 1.65], [392, 1.85, 1.4], [349.23, 3.55, 2.25]],
];

function ambientTone(
  frequency,
  duration,
  delay = 0,
  volume = 0.03,
  type = "sine",
) {
  if (!soundEnabled || !ambience || !audioContext) return;
  const oscillator = audioContext.createOscillator();
  const harmonic = audioContext.createOscillator();
  const harmonicGain = audioContext.createGain();
  const filter = audioContext.createBiquadFilter();
  const gain = audioContext.createGain();
  const start = audioContext.currentTime + delay;
  const end = start + duration;
  oscillator.type = type;
  oscillator.frequency.setValueAtTime(frequency, start);
  harmonic.type = "sine";
  harmonic.frequency.setValueAtTime(frequency * 2, start);
  harmonicGain.gain.setValueAtTime(0.12, start);
  filter.type = "lowpass";
  filter.frequency.setValueAtTime(type === "sine" ? 2100 : 1650, start);
  filter.Q.setValueAtTime(0.7, start);
  gain.gain.setValueAtTime(0.0001, start);
  gain.gain.exponentialRampToValueAtTime(volume, start + 0.18);
  gain.gain.setValueAtTime(volume * 0.72, Math.max(start + 0.2, end - 0.55));
  gain.gain.exponentialRampToValueAtTime(0.0001, end);
  oscillator.connect(filter);
  harmonic.connect(harmonicGain).connect(filter);
  filter.connect(gain).connect(ambience.master);
  oscillator.start(start);
  harmonic.start(start);
  oscillator.stop(end + 0.03);
  harmonic.stop(end + 0.03);
  window.setTimeout(() => {
    oscillator.disconnect();
    harmonic.disconnect();
    harmonicGain.disconnect();
    filter.disconnect();
    gain.disconnect();
  }, (delay + duration + 0.2) * 1000);
}

function playOriginalZenPhrase() {
  if (!soundEnabled || document.visibilityState !== "visible") return;
  const phrase = ZEN_FLUTE_PHRASES[zenPhraseIndex % ZEN_FLUTE_PHRASES.length];
  zenPhraseIndex += 1;
  phrase.forEach(([frequency, delay, duration]) => {
    ambientTone(frequency, duration, delay, 0.038, "triangle");
  });
}

function startAmbience() {
  if (!soundEnabled || ambience) return Boolean(ambience);
  const context = getAudioContext();
  if (!context) return false;

  const master = context.createGain();
  const noiseBuffer = createNoiseBuffer(context);
  const windSource = context.createBufferSource();
  const windFilter = context.createBiquadFilter();
  const windGain = context.createGain();
  const windLfo = context.createOscillator();
  const windLfoGain = context.createGain();
  const riverSource = context.createBufferSource();
  const riverFilter = context.createBiquadFilter();
  const riverGain = context.createGain();
  const sources = [windSource, windLfo, riverSource];
  const nodes = [master, windSource, windFilter, windGain, windLfo, windLfoGain, riverSource, riverFilter, riverGain];
  const now = context.currentTime;

  master.gain.setValueAtTime(0.0001, now);
  master.gain.exponentialRampToValueAtTime(Math.max(ambienceLevel * 0.4, 0.0001), now + 1.4);
  master.connect(context.destination);

  windSource.buffer = noiseBuffer;
  windSource.loop = true;
  windFilter.type = "lowpass";
  windFilter.frequency.setValueAtTime(620, now);
  windFilter.Q.setValueAtTime(0.45, now);
  windGain.gain.setValueAtTime(0.075, now);
  windLfo.type = "sine";
  windLfo.frequency.setValueAtTime(0.07, now);
  windLfoGain.gain.setValueAtTime(0.022, now);
  windSource.connect(windFilter).connect(windGain).connect(master);
  windLfo.connect(windLfoGain).connect(windGain.gain);

  riverSource.buffer = noiseBuffer;
  riverSource.loop = true;
  riverFilter.type = "bandpass";
  riverFilter.frequency.setValueAtTime(1800, now);
  riverFilter.Q.setValueAtTime(0.7, now);
  riverGain.gain.setValueAtTime(0.028, now);
  riverSource.connect(riverFilter).connect(riverGain).connect(master);

  [82.41, 123.47].forEach((frequency, index) => {
    const drone = context.createOscillator();
    const droneGain = context.createGain();
    drone.type = index === 0 ? "sine" : "triangle";
    drone.frequency.setValueAtTime(frequency, now);
    droneGain.gain.setValueAtTime(index === 0 ? 0.012 : 0.006, now);
    drone.connect(droneGain).connect(master);
    sources.push(drone);
    nodes.push(drone, droneGain);
  });

  sources.forEach((source) => source.start(now));
  ambience = { master, nodes, sources };
  window.setTimeout(playOriginalZenPhrase, 2800);
  ambienceFluteTimer = window.setInterval(playOriginalZenPhrase, 19500);
  ambienceBellTimer = window.setInterval(() => {
    if (!soundEnabled || document.visibilityState !== "visible") return;
    ambientTone(293.66, 2.5, 0, 0.026, "sine");
    ambientTone(440, 3.2, 0.12, 0.014, "sine");
  }, 26000);
  return true;
}

function stopAmbience() {
  if (ambienceBellTimer) window.clearInterval(ambienceBellTimer);
  if (ambienceFluteTimer) window.clearInterval(ambienceFluteTimer);
  ambienceBellTimer = null;
  ambienceFluteTimer = null;
  if (!ambience || !audioContext) return;
  const current = ambience;
  ambience = null;
  const now = audioContext.currentTime;
  current.master.gain.cancelScheduledValues(now);
  current.master.gain.setValueAtTime(Math.max(current.master.gain.value, 0.0001), now);
  current.master.gain.exponentialRampToValueAtTime(0.0001, now + 0.4);
  window.setTimeout(() => {
    current.sources.forEach((source) => {
      try { source.stop(); } catch (_error) { /* Already stopped. */ }
    });
    current.nodes.forEach((node) => node.disconnect());
  }, 450);
}

function tone(frequency = 440, duration = 0.1, delay = 0, volume = 0.09, type = "sine") {
  if (!soundEnabled || effectsLevel <= 0) return;
  const context = getAudioContext();
  if (!context) return;
  const oscillator = context.createOscillator();
  const gain = context.createGain();
  const start = context.currentTime + delay;
  oscillator.type = type;
  oscillator.frequency.setValueAtTime(frequency, start);
  gain.gain.setValueAtTime(0.0001, start);
  gain.gain.exponentialRampToValueAtTime(Math.max(volume * effectsLevel, 0.0001), start + 0.015);
  gain.gain.exponentialRampToValueAtTime(0.0001, start + duration);
  oscillator.connect(gain).connect(context.destination);
  oscillator.start(start);
  oscillator.stop(start + duration + 0.02);
}

function playAscension() {
  tone(392, 0.18, 0);
  tone(523.25, 0.22, 0.12);
  tone(659.25, 0.28, 0.25);
}

function checkAscension() {
  const level = Number(document.body.dataset.cultivationLevel || 0);
  const learnerId = document.body.dataset.learnerId;
  if (!level || !learnerId) return;
  const key = `cqa-cultivation-level-${learnerId}`;
  const previous = Number(localStorage.getItem(key) || level);
  localStorage.setItem(key, String(level));
  if (level <= previous) return;
  const realm = document.body.dataset.cultivationRealm || `Level ${level}`;
  announce(`${COPY[locale].ascension_label}: ${realm}`);
  const overlay = document.querySelector("[data-ascension-overlay]");
  const realmNode = document.querySelector("[data-ascension-realm]");
  if (realmNode) realmNode.textContent = realm;
  const suppressMotion = lowEffects || window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (overlay && !suppressMotion) {
    overlay.hidden = false;
    window.setTimeout(() => { overlay.hidden = true; }, 2600);
  }
  playAscension();
}

function syncLocalizedContent(nextLocale, replace = false) {
  const contentLocale = document.body.dataset.contentLocale;
  if (!contentLocale || contentLocale === nextLocale) return;
  const url = new URL(window.location.href);
  url.searchParams.set("locale", nextLocale);
  if (replace) window.location.replace(url);
  else window.location.assign(url);
}

document.querySelectorAll("[data-locale-choice]").forEach((button) => {
  button.addEventListener("click", () => {
    const nextLocale = button.dataset.localeChoice === "en" ? "en" : "vi";
    applyLocale(nextLocale, true);
    syncLocalizedContent(nextLocale);
  });
});

document.querySelector("[data-sound-toggle]")?.addEventListener("click", () => {
  soundEnabled = !soundEnabled;
  localStorage.setItem(soundKey, String(soundEnabled));
  updateSoundLabel();
  if (soundEnabled) {
    if (!startAmbience()) {
      soundEnabled = false;
      localStorage.setItem(soundKey, "false");
      updateSoundLabel();
      announce(COPY[locale].sound_unavailable);
      return;
    }
    tone(523.25, 0.12);
    window.setTimeout(() => tone(659.25, 0.16), 90);
    announce(COPY[locale].sound_started);
  } else {
    stopAmbience();
    announce(COPY[locale].sound_stopped);
  }
});

document.querySelector("[data-ambience-level]")?.addEventListener("input", (event) => {
  ambienceLevel = Number(event.currentTarget.value) / 100;
  localStorage.setItem(ambienceLevelKey, String(Math.round(ambienceLevel * 100)));
  applyExperienceSettings();
});

document.querySelector("[data-effects-level]")?.addEventListener("input", (event) => {
  effectsLevel = Number(event.currentTarget.value) / 100;
  localStorage.setItem(effectsLevelKey, String(Math.round(effectsLevel * 100)));
  applyExperienceSettings();
});

document.querySelector("[data-low-effects-toggle]")?.addEventListener("change", (event) => {
  lowEffects = event.currentTarget.checked;
  localStorage.setItem(lowEffectsKey, String(lowEffects));
  applyExperienceSettings(true);
});

document.addEventListener("cqa:simulation-step", (event) => {
  if (!soundEnabled) return;
  const state = event.detail?.state;
  if (state === "incident") {
    tone(110, 0.28, 0, 0.07, "sawtooth");
    tone(82.41, 0.36, 0.09, 0.05, "square");
  } else if (state === "waiting") {
    tone(293.66, 0.22, 0, 0.035, "sine");
  } else if (state === "ended") {
    tone(392, 0.15, 0, 0.05, "sine");
    tone(587.33, 0.22, 0.11, 0.045, "sine");
  } else {
    tone(440, 0.07, 0, 0.025, "triangle");
  }
});

document.addEventListener("click", (event) => {
  const interactive = event.target.closest("a, button");
  if (interactive && !interactive.matches("[data-sound-toggle]") && soundEnabled) {
    tone(interactive.dataset.sound === "advance" ? 587.33 : 440, 0.08);
  }
});

function restorePersistedAmbience(event) {
  if (!soundEnabled) return;
  const target = event.target instanceof Element ? event.target : null;
  if (target?.closest("[data-sound-toggle]")) return;
  startAmbience();
}

if (soundEnabled) {
  document.addEventListener("pointerdown", restorePersistedAmbience, { once: true });
  document.addEventListener("keydown", restorePersistedAmbience, { once: true });
}

document.addEventListener("visibilitychange", () => {
  if (!audioContext) return;
  if (document.visibilityState === "hidden") {
    void audioContext.suspend();
  } else if (soundEnabled) {
    void audioContext.resume();
  }
});

const SANCTUARY_HOVER_TONES = {
  hero: 261.63,
  cultivation: 329.63,
  stat: 392,
  section: 349.23,
  artifact: 523.25,
  practice: 440,
  quest: 466.16,
  seal: 587.33,
  routes: 659.25,
};

function setupSanctuaryExperience() {
  const dashboard = document.querySelector(".sanctuary-dashboard");
  if (!dashboard) return;
  const revealNodes = [...dashboard.querySelectorAll("[data-sanctuary-reveal]")];
  const inkBlocks = [...dashboard.querySelectorAll("[data-ink-interactive]")];
  let lastHoverToneAt = 0;

  const revealEverything = () => {
    dashboard.classList.remove("has-reveal-motion");
    revealNodes.forEach((node) => node.classList.add("is-revealed"));
  };

  revealNodes.forEach((node, index) => {
    node.style.setProperty("--reveal-order", String(index % 4));
  });
  if (prefersCalmTour() || !("IntersectionObserver" in window)) {
    revealEverything();
  } else {
    dashboard.classList.add("has-reveal-motion");
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-revealed");
        observer.unobserve(entry.target);
      });
    }, {rootMargin: "0px 0px -8% 0px", threshold: 0.12});
    revealNodes.forEach((node) => revealObserver.observe(node));
  }

  const playHoverTone = (block) => {
    if (!soundEnabled || effectsLevel <= 0) return;
    const now = performance.now();
    if (now - lastHoverToneAt < 260) return;
    lastHoverToneAt = now;
    const frequency = SANCTUARY_HOVER_TONES[block.dataset.hoverSound] || 392;
    tone(frequency, 0.14, 0, 0.025, "sine");
    tone(frequency * 1.5, 0.2, 0.055, 0.009, "triangle");
  };

  inkBlocks.forEach((block) => {
    const wash = document.createElement("span");
    wash.className = "ink-wash-layer";
    wash.setAttribute("aria-hidden", "true");
    block.prepend(wash);
    const activate = () => {
      if (lowEffects) return;
      block.classList.add("is-ink-active");
      playHoverTone(block);
    };
    const deactivate = (event) => {
      if (event.type === "focusout" && block.contains(event.relatedTarget)) return;
      block.classList.remove("is-ink-active");
    };
    block.addEventListener("pointerenter", activate);
    block.addEventListener("pointerleave", deactivate);
    block.addEventListener("focusin", activate);
    block.addEventListener("focusout", deactivate);
    block.addEventListener("pointermove", (event) => {
      if (lowEffects || !finePointer.matches) return;
      const bounds = block.getBoundingClientRect();
      block.style.setProperty("--ink-x", `${Math.round((event.clientX - bounds.left) * 100 / bounds.width)}%`);
      block.style.setProperty("--ink-y", `${Math.round((event.clientY - bounds.top) * 100 / bounds.height)}%`);
    }, {passive: true});
  });

  document.addEventListener("cqa:effects-mode-change", (event) => {
    if (!event.detail?.lowEffects) return;
    revealEverything();
    inkBlocks.forEach((block) => block.classList.remove("is-ink-active"));
  });
}

const STUDY_SECTION_KINDS = new Map([
  ["story", "story"],
  ["câu chuyện", "story"],
  ["objectives", "objectives"],
  ["mục tiêu", "objectives"],
  ["concept", "concept"],
  ["khái niệm", "concept"],
  ["everyday example", "example"],
  ["ví dụ đời thường", "example"],
  ["camunda example", "camunda"],
  ["ví dụ camunda", "camunda"],
  ["knowledge check", "knowledge-check"],
  ["kiểm tra kiến thức", "knowledge-check"],
  ["challenge", "challenge"],
  ["thử thách", "challenge"],
  ["summary", "summary"],
  ["tóm tắt", "summary"],
]);

const STUDY_SECTION_SEALS = {
  story: "文",
  objectives: "學",
  concept: "理",
  example: "例",
  camunda: "道",
  "knowledge-check": "驗",
  challenge: "試",
  summary: "印",
  section: "章",
};

function setActiveLessonSection(toc, sectionId) {
  toc.querySelectorAll("a").forEach((link) => {
    if (link.getAttribute("href") === `#${sectionId}`) {
      link.setAttribute("aria-current", "location");
    } else {
      link.removeAttribute("aria-current");
    }
  });
}

function setupLessonReader() {
  const lesson = document.querySelector("[data-lesson-scroll]");
  const content = lesson?.querySelector("[data-lesson-content]");
  const toc = lesson?.querySelector("[data-lesson-toc]");
  if (!lesson || !content || !toc) return;

  const children = [...content.children];
  const sections = [];
  let activeSection = null;
  let sectionIndex = 0;
  children.forEach((child) => {
    if (child.tagName === "H2") {
      sectionIndex += 1;
      const kind = STUDY_SECTION_KINDS.get(child.textContent.trim().toLowerCase()) || "section";
      const section = document.createElement("section");
      section.className = `study-plate study-${kind}`;
      section.id = `study-section-${sectionIndex}`;
      section.dataset.studyKind = kind;
      content.insertBefore(section, child);
      child.id = `study-heading-${sectionIndex}`;
      section.setAttribute("aria-labelledby", child.id);
      const seal = document.createElement("span");
      seal.className = "study-plate-seal";
      seal.setAttribute("aria-hidden", "true");
      seal.textContent = STUDY_SECTION_SEALS[kind];
      section.append(seal, child);
      sections.push({section, heading: child});
      activeSection = section;
    } else if (activeSection) {
      activeSection.append(child);
    }
  });

  sections.forEach(({section, heading}, index) => {
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.href = `#${section.id}`;
    link.textContent = `${String(index + 1).padStart(2, "0")} · ${heading.textContent}`;
    item.append(link);
    toc.append(item);
  });
  if (sections.length) setActiveLessonSection(toc, sections[0].section.id);

  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries) => {
      const visible = entries
        .filter((entry) => entry.isIntersecting)
        .sort((left, right) => right.intersectionRatio - left.intersectionRatio)[0];
      if (visible) setActiveLessonSection(toc, visible.target.id);
    }, {rootMargin: "-18% 0px -62% 0px", threshold: [0, 0.15, 0.45]});
    sections.forEach(({section}) => observer.observe(section));
  }

  const progressBar = lesson.querySelector("[data-reading-progress]");
  const progressCopy = lesson.querySelector("[data-reading-percent]");
  let progressFrame = null;
  const updateReadingProgress = () => {
    progressFrame = null;
    const start = window.scrollY + lesson.getBoundingClientRect().top;
    const available = Math.max(lesson.offsetHeight - window.innerHeight, 1);
    const percent = Math.max(0, Math.min(100, Math.round((window.scrollY - start) * 100 / available)));
    if (progressBar) progressBar.style.width = `${percent}%`;
    if (progressCopy) progressCopy.textContent = `${percent}%`;
  };
  const requestProgressUpdate = () => {
    if (progressFrame) return;
    progressFrame = window.requestAnimationFrame(updateReadingProgress);
  };
  window.addEventListener("scroll", requestProgressUpdate, {passive: true});
  window.addEventListener("resize", requestProgressUpdate);
  updateReadingProgress();
}

applyExperienceSettings();
setupSanctuaryExperience();
setupLessonReader();
applyLocale(locale);
syncLocalizedContent(locale, true);
checkAscension();
