"""Deterministically expand the reviewed Vietnamese curriculum locale pack."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

from app.core.config import PROJECT_ROOT
from app.scripts.seed_full_curriculum import MODULES

LOCALE_PATH = PROJECT_ROOT / "content" / "locales" / "vi.json"


@dataclass(frozen=True, slots=True)
class LessonVi:
    title: str
    concept: str
    example: str
    challenge: str


@dataclass(frozen=True, slots=True)
class QuestionVi:
    prompt: str
    correct: str
    wrong_a: str
    wrong_b: str
    explanation: str


@dataclass(frozen=True, slots=True)
class LabVi:
    title: str
    goal: str


@dataclass(frozen=True, slots=True)
class ModuleVi:
    order: int
    title: str
    description: str
    lessons: tuple[LessonVi, ...]
    questions: tuple[QuestionVi, ...]
    labs: tuple[LabVi, ...]


VI_MODULES = (
    ModuleVi(
        3,
        "Gateway",
        "Điều khiển phân nhánh và đồng bộ bằng ngữ nghĩa BPMN gateway rõ ràng.",
        (
            LessonVi(
                "Quyết định bằng Exclusive Gateway",
                "Exclusive Gateway chọn đúng một Sequence Flow đi ra dựa trên điều kiện dữ liệu; Default Flow xử lý input không khớp điều kiện nào.",
                "Đưa yêu cầu mua hàng tới bước manager approval hoặc từ chối trực tiếp bằng điều kiện có thứ tự và một Default Flow.",
                "Định nghĩa các điều kiện amount và risk loại trừ lẫn nhau, sau đó xác định Default Flow.",
            ),
            LessonVi(
                "Đồng bộ bằng Parallel Gateway",
                "Parallel Gateway khi split kích hoạt mọi nhánh đi ra; gateway join tương ứng chờ token từ mọi nhánh incoming đã active.",
                "Chạy finance review và compliance screening đồng thời rồi đồng bộ trước khi liên hệ vendor.",
                "Vẽ split và join, sau đó giải thích mỗi incoming token biểu diễn điều gì.",
            ),
            LessonVi(
                "Kích hoạt bằng Inclusive Gateway",
                "Inclusive Gateway khi split kích hoạt mọi condition đúng; gateway join chỉ đồng bộ các nhánh đã được kích hoạt cho process instance đó.",
                "Chỉ chạy kiểm tra finance, legal và security khi threshold độc lập tương ứng được thỏa mãn.",
                "Liệt kê ba condition có thể cùng đúng và chỉ ra các nhánh được join cho hai request mẫu.",
            ),
            LessonVi(
                "Cuộc đua Event-Based Gateway",
                "Event-Based Gateway chờ một trong nhiều event; event xảy ra đầu tiên thắng và các subscription còn lại bị hủy.",
                "Chờ vendor response message hoặc SLA timer mà không kiểm tra process data.",
                "Mô hình hóa cuộc đua vendor response với timeout và đặt tên cho cả hai Catch Event.",
            ),
            LessonVi(
                "Gateway deadlock và cách join an toàn",
                "Split bằng một loại gateway rồi join bằng giả định không tương thích có thể làm token chờ vô hạn.",
                "XOR split theo sau bởi Parallel Gateway join gây deadlock vì chỉ một incoming branch có thể nhận token.",
                "Review một cặp gateway hỗn hợp và thay unsafe join bằng ngữ nghĩa khớp cách kích hoạt.",
            ),
        ),
        (
            QuestionVi(
                "Exclusive Gateway chọn bao nhiêu đường đi ra trong một lần đánh giá?",
                "Đúng một đường",
                "Mọi đường",
                "Ít nhất hai đường",
                "Quyết định exclusive dựa trên dữ liệu chọn một đường khớp và dùng Default Flow khi cần.",
            ),
            QuestionVi(
                "Parallel Gateway split đánh giá gì trước khi kích hoạt các nhánh?",
                "Không đánh giá condition; nó kích hoạt mọi nhánh",
                "Chỉ condition đúng đầu tiên",
                "Message name",
                "Parallel Gateway kích hoạt mọi Sequence Flow đi ra mà không đánh giá condition.",
            ),
            QuestionVi(
                "Gateway nào có thể kích hoạt nhiều nhánh dựa trên condition?",
                "Inclusive Gateway",
                "Exclusive Gateway",
                "Event-Based Gateway",
                "Các condition của Inclusive Gateway độc lập nên nhiều đường có thể active.",
            ),
            QuestionVi(
                "Điều gì chọn đường đi sau Event-Based Gateway?",
                "Event được cấu hình xảy ra đầu tiên",
                "Một JUEL condition về amount",
                "User có priority cao nhất",
                "Event-based routing được quyết định bởi message, timer hoặc supported event nào xảy ra trước.",
            ),
            QuestionVi(
                "Vì sao XOR split theo sau AND join có thể deadlock?",
                "Join chờ các nhánh mà split chưa từng kích hoạt",
                "Join không có outgoing flow",
                "XOR luôn tạo hai token",
                "Parallel join chờ mọi incoming token nhưng Exclusive split chỉ tạo một token.",
            ),
            QuestionVi(
                "Quyết định exclusive không khớp condition nào nên đi đâu?",
                "Một Default Flow được mô hình hóa",
                "Một đường ngẫu nhiên ngầm định",
                "Một Message Flow",
                "Default Flow làm dữ liệu không khớp trở nên rõ ràng và ngăn execution error.",
            ),
            QuestionVi(
                "Inclusive Gateway join chờ điều gì?",
                "Chỉ các nhánh được kích hoạt upstream cho instance đó",
                "Mọi nhánh trên sơ đồ dù active hay không",
                "Job Executor",
                "Inclusive join đồng bộ các nhánh vẫn có thể đưa active token tới nó.",
            ),
            QuestionVi(
                "Connector nào đi ra từ gateway bên trong một process?",
                "Sequence Flow",
                "Message Flow",
                "Chỉ Data Association",
                "Gateway điều khiển Sequence Flow trong một process participant.",
            ),
        ),
        (
            LabVi(
                "Thiết kế Gateway Routing",
                "Xác định routing exclusive, inclusive và default cho purchase approval.",
            ),
            LabVi(
                "Chẩn đoán Gateway Deadlock",
                "Tìm cặp split/join không an toàn và nêu correction có thể kiểm chứng.",
            ),
        ),
    ),
    ModuleVi(
        4,
        "Variable và Expression",
        "Quản lý process data có type, scope, mapping và expression trong phạm vi an toàn.",
        (
            LessonVi(
                "Process Variable có type",
                "Camunda 7 REST variable mang value và có thể có type rõ ràng; tên cùng type là một phần của process contract.",
                "Start `purchase-approval` với `amount` là Integer, `requester` là String và `urgent` là Boolean.",
                "Tạo typed variable contract và từ chối number bị mã hóa mơ hồ dưới dạng string.",
            ),
            LessonVi(
                "Process Scope và Local Scope",
                "Process Variable hiển thị rộng trong instance; Local Variable thuộc execution hoặc task scope cụ thể và có thể che giá trị rộng hơn.",
                "Giữ `requestId` ở process scope và `retryNote` của worker ở local scope khi complete một External Task.",
                "Chọn scope cho sáu field và giải thích một rủi ro shadowing.",
            ),
            LessonVi(
                "Input và Output Mapping",
                "Mapping tạo activity input rõ ràng và kiểm soát result nào quay về parent scope, nhờ đó giảm coupling ngoài ý muốn.",
                "Map `amount` và `currency` vào scoring activity rồi chỉ map `riskClass` trở ra.",
                "Xác định input/output boundary tối thiểu cho vendor scoring.",
            ),
            LessonVi(
                "Điều kiện Unified EL/JUEL",
                "BPMN condition trong Camunda 7 thường dùng expression kiểu Unified EL/JUEL; null, coercion và missing variable phải được xử lý có chủ đích.",
                "Dùng `${amount > 1000 && approved == true}` trên Sequence Flow đi ra từ Exclusive Gateway.",
                "Viết hai condition loại trừ lẫn nhau và nêu hành vi khi value là null.",
            ),
            LessonVi(
                "Ranh giới JUEL và FEEL",
                "BPMN engine expression và delegate expression theo quy ước Unified EL/JUEL, còn DMN input và unary test dùng ngữ nghĩa FEEL.",
                "Giữ `${...}` trên BPMN Sequence Flow và dùng `[1000..5000]` hoặc `> 1000` trong DMN table.",
                "Phân loại sáu expression là JUEL, FEEL hoặc ngoài phạm vi simulator.",
            ),
        ),
        (
            QuestionVi(
                "Biểu diễn REST nào an toàn nhất cho amount được dùng như số?",
                "Numeric value với type Integer, Long hoặc Double",
                "Serialized Java object",
                "Một câu không có type",
                "Numeric value có type rõ ràng tránh mơ hồ do string coercion.",
            ),
            QuestionVi(
                "Process Variable thường hiển thị ở đâu?",
                "Qua các execution trong process instance theo scope rule",
                "Chỉ trong Cockpit",
                "Chỉ trong một HTML form",
                "Process Variable là instance data; Local Variable có execution scope hẹp hơn.",
            ),
            QuestionVi(
                "Vì sao dùng Input/Output Mapping?",
                "Để làm data boundary của activity rõ ràng",
                "Để tạo thêm một Process Engine",
                "Để thay thế Sequence Flow",
                "Mapping giảm coupling bằng cách chọn input và output của activity.",
            ),
            QuestionVi(
                "Syntax nào thường thuộc condition của Camunda 7 BPMN gateway?",
                "Expression kiểu Unified EL/JUEL `${...}`",
                "JavaScript npm callback",
                "SQL trigger",
                "BPMN condition expression của Camunda 7 thường theo quy ước Unified EL/JUEL.",
            ),
            QuestionVi(
                "Ngôn ngữ nào là native cho DMN unary test?",
                "FEEL",
                "Chỉ Unified EL",
                "CSS",
                "DMN dùng FEEL cho input expression và unary test.",
            ),
            QuestionVi(
                "Missing Variable trong condition tạo rủi ro gì?",
                "Hành vi null hoặc evaluation có thể route sai hay thất bại",
                "Luôn tự động trở thành 0",
                "Khởi tạo process mới",
                "Missing và null data phải được mô hình hóa và kiểm thử rõ ràng.",
            ),
            QuestionVi(
                "Local Variable có thể làm gì với wider variable cùng tên?",
                "Che nó trong local scope",
                "Xóa Process Definition",
                "Đổi User Task thành Service Task",
                "Local scope có thể resolve value cùng tên trước process-scope value.",
            ),
            QuestionVi(
                "Mapping nào giảm accidental data exposure?",
                "Chỉ map field activity cần và output thực sự bắt buộc",
                "Copy mọi variable theo cả hai chiều",
                "Serialize toàn bộ engine context",
                "Contract hẹp dễ kiểm thử và an toàn hơn khi thay đổi.",
            ),
        ),
        (
            LabVi(
                "Thiết kế Variable Scope",
                "Phân loại Process/Local Variable và định nghĩa mapping hẹp.",
            ),
            LabVi(
                "Phân tách JUEL khỏi FEEL",
                "Gán expression cho BPMN JUEL hoặc DMN FEEL và định nghĩa null handling.",
            ),
        ),
    ),
    ModuleVi(
        5,
        "Human Task và Form",
        "Thiết kế công việc Tasklist, assignment, form data, validation và escalation.",
        (
            LessonVi(
                "Vòng đời User Task",
                "User Task tạo human work được lưu trong runtime cho tới khi user có quyền complete, thường qua Tasklist.",
                "Manager Approval xuất hiện trong Tasklist và token chờ tới khi task được complete.",
                "Xác định state created, claimed, completed và cancelled cho manager approval.",
            ),
            LessonVi(
                "Assignee và Candidate",
                "Assignee sở hữu task; Candidate User hoặc Group có thể tìm và claim task, trong khi authorization và business routing vẫn phải rõ ràng.",
                "Đặt `finance-approvers` là Candidate Group và assign task cho user đã claim.",
                "Chọn assignment rule mà không hard-code tên một nhân viên.",
            ),
            LessonVi(
                "Claim, Delegate và Resolve",
                "Claim gán candidate work chưa có owner; delegation chuyển việc để nhờ hỗ trợ; resolve trả delegated task về owner trước khi complete.",
                "Manager delegate request phức tạp cho procurement, sau review procurement resolve lại cho manager.",
                "Mô tả khi nào claim, delegate, resolve và complete là hợp lệ.",
            ),
            LessonVi(
                "Các lựa chọn Form trong Camunda 7",
                "Camunda 7 User Task có thể tham chiếu generated form, embedded form hoặc Camunda Form tùy deployment và web-app strategy.",
                "Dùng embedded hoặc deployed form tải request variable và submit approval payload rõ ràng.",
                "Chọn form approach và liệt kê tradeoff về deployment cùng maintenance.",
            ),
            LessonVi(
                "Validation và Escalation",
                "Client validation cải thiện usability, nhưng authoritative validation và escalation policy phải do server hoặc process kiểm soát.",
                "Bắt buộc rejection reason khi complete và kích hoạt SLA escalation timer nếu review còn mở.",
                "Định nghĩa ba validation rule và một escalation path không mang tính trừng phạt.",
            ),
        ),
        (
            QuestionVi(
                "Camunda 7 User Task biểu diễn điều gì?",
                "Human work chờ được complete",
                "Chỉ một Java callback tự động",
                "Message Flow giữa các pool",
                "User Task tạo runtime task và dừng token để chờ human action.",
            ),
            QuestionVi(
                "Candidate Group có vai trò gì?",
                "Member có thể tìm và claim task đủ điều kiện",
                "Deployment BPMN XML",
                "Chạy Job Executor",
                "Candidate Group xác định owner tiềm năng trước khi claim.",
            ),
            QuestionVi(
                "Claim một task làm gì?",
                "Đặt user làm assignee khi được phép",
                "Complete task ngay lập tức",
                "Tạo Process Definition mới",
                "Claim chuyển candidate work sang ownership rõ ràng.",
            ),
            QuestionVi(
                "Điều gì xảy ra khi delegated work được resolve?",
                "Task quay về owner để complete",
                "Process Instance bị xóa",
                "Delegate trở thành process administrator",
                "Resolve kết thúc delegation mà không complete task nền.",
            ),
            QuestionVi(
                "Authoritative form validation nên nằm ở đâu?",
                "Tại trusted API hoặc process boundary",
                "Chỉ trong browser JavaScript",
                "Chỉ trong CSS",
                "Browser validation có thể bị bỏ qua nên trusted validation phải enforce rule.",
            ),
            QuestionVi(
                "Khi nào thường bắt buộc rejection reason?",
                "Khi outcome reject được chọn",
                "Mỗi lần xem trang",
                "Chỉ sau khi xóa process",
                "Conditional validation phải gắn data requirement với outcome được chọn.",
            ),
            QuestionVi(
                "Điều gì có thể mô hình hóa task SLA timeout?",
                "Boundary Timer hoặc escalation path liên quan",
                "Chỉ nhãn Sequence Flow",
                "Candidate Group",
                "Timer được mô hình hóa làm overdue behavior rõ ràng và kiểm thử được.",
            ),
            QuestionVi(
                "Vì sao tránh hard-code một người làm assignee?",
                "Role thay đổi và assignment nên theo rule dễ bảo trì",
                "Tasklist không hiển thị được tên",
                "BPMN cấm assignee",
                "Group hoặc expression thường thích nghi tốt hơn với thay đổi tổ chức.",
            ),
        ),
        (
            LabVi(
                "Lập kế hoạch Task Assignment",
                "Xác định candidate, claim, delegation và authorization behavior.",
            ),
            LabVi(
                "Đặc tả Form Validation",
                "Tạo authoritative form rule và SLA escalation path.",
            ),
        ),
    ),
    ModuleVi(
        6,
        "Service Task và External Task",
        "Phân tách embedded Java execution khỏi ranh giới external worker đáng tin cậy.",
        (
            LessonVi(
                "Khái niệm Java Delegate",
                "Java Delegate chạy trong application transaction của Camunda 7 engine và thường được tham chiếu bằng class hoặc Delegate Expression.",
                "Delegate Expression gọi managed bean để enrich request nội bộ ngay trong engine runtime.",
                "Quyết định một tightly coupled internal operation có phù hợp đặt trong delegate hay không.",
            ),
            LessonVi(
                "External Task Topic",
                "External Service Task tạo work item dưới stable topic để independent worker fetch qua REST.",
                "Publish topic `persist-request` để Python learning worker có thể fetch mà không nhúng Python vào Java engine.",
                "Đặt topic theo business capability và tài liệu hóa variable contract.",
            ),
            LessonVi(
                "Fetch, Lock và Complete",
                "Worker fetch và lock task bằng worker ID cùng lock duration, thực hiện công việc idempotent rồi complete bằng chính worker ID đó.",
                "`academy_worker` lock `persist-request` trong mười giây và complete kèm `persistenceId`.",
                "Viết đầy đủ lifecycle, gồm cả điều xảy ra khi lock hết hạn.",
            ),
            LessonVi(
                "BPMN Error so với Failure",
                "BPMN Error là business outcome đã mô hình hóa và được Error Event bắt; failure báo technical problem, retry và retry timeout.",
                "Báo `supplier-rejected` bằng BPMN Error nhưng báo `database-unavailable` bằng failure có retry.",
                "Phân loại sáu outcome và giải thích modeled handling so với technical handling.",
            ),
            LessonVi(
                "Worker Idempotency và Lock",
                "At-least-once delivery và lock expiry yêu cầu worker dùng business idempotency key cùng lock duration thực tế.",
                "Chỉ persist request `REQ-001` một lần dù retry fetch lại cùng External Task sau timeout.",
                "Thiết kế idempotency key, safe retry và lock-extension rule.",
            ),
        ),
        (
            QuestionVi(
                "Java Delegate thực thi ở đâu?",
                "Bên trong application context của Camunda engine",
                "Trong JavaScript của Tasklist browser",
                "Trong academy simulator này",
                "Java Delegate là Java code chạy phía engine.",
            ),
            QuestionVi(
                "Điều gì nhận diện External Task work cho worker?",
                "Stable topic name",
                "Màu của lane",
                "Certificate code",
                "Worker subscribe theo External Task topic.",
            ),
            QuestionVi(
                "Vì sao complete phải dùng cùng worker ID?",
                "Lock thuộc về worker đó",
                "Process key thay đổi",
                "Cockpit yêu cầu display name",
                "Camunda kiểm tra worker đang sở hữu task lock.",
            ),
            QuestionVi(
                "Khi nào worker nên report BPMN Error?",
                "Với modeled business error có catcher tương ứng",
                "Với mọi network timeout",
                "Sau mọi lần complete thành công",
                "BPMN Error là một phần của modeled business control flow.",
            ),
            QuestionVi(
                "External Task failure truyền đạt điều gì?",
                "Technical problem cùng retry behavior",
                "Business rejection thành công",
                "Một deployment mới",
                "Failure giữ technical retry và incident semantic tách khỏi business error.",
            ),
            QuestionVi(
                "Vì sao idempotency là cần thiết?",
                "Task có thể được giao lại sau retry hoặc lock expiry",
                "Worker không bao giờ thấy một task hai lần",
                "Nó thay đổi FEEL syntax",
                "External work phải chịu được kịch bản at-least-once execution.",
            ),
            QuestionVi(
                "Lock duration nên phản ánh điều gì?",
                "Expected processing time cùng recovery margin",
                "Tổng XP của học viên",
                "Chiều rộng sơ đồ BPMN",
                "Lock quá ngắn có thể hết hạn giữa valid work; lock quá dài làm recovery chậm.",
            ),
            QuestionVi(
                "Điều gì xảy ra khi retry giảm về 0 sau failure?",
                "Incident có thể được tạo để operator xử lý",
                "Task âm thầm thành công",
                "Process Definition tự undeploy",
                "Technical retry cạn sẽ công khai incident.",
            ),
        ),
        (
            LabVi(
                "Thiết kế External Worker",
                "Đặc tả topic, lock, completion, BPMN Error, failure, retry và idempotency.",
            ),
        ),
    ),
    ModuleVi(
        7,
        "Event và Message",
        "Mô hình hóa thời gian, giao tiếp, correlation, boundary và timeout outcome.",
        (
            LessonVi(
                "Timer Event",
                "Timer Event biểu diễn date, duration hoặc cycle và có thể start, wait hay interrupt tùy vị trí cùng type.",
                "Boundary Timer `PT48H` route manager approval quá hạn tới escalation.",
                "Chọn date, duration hoặc cycle semantic cho ba SLA requirement.",
            ),
            LessonVi(
                "Message Event",
                "Message Event biểu diễn communication có tên và tạo hoặc dùng subscription tại Start, Intermediate Catch, Boundary hay Throw position.",
                "Message `vendor-response` tới Intermediate Catch Event sau khi request được gửi.",
                "Đặt tên message một lần và map sender, receiver cùng subscription timing.",
            ),
            LessonVi(
                "Message Correlation",
                "Correlation dùng message name cùng business key, process instance ID hoặc typed correlation variable để chọn đúng subscription.",
                "Correlate `vendor-response` bằng business key `REQ-001` và `vendorId` là `V-42`.",
                "Thiết kế correlation key ổn định qua các lần retry.",
            ),
            LessonVi(
                "Ngữ nghĩa Boundary Event",
                "Interrupting Boundary Event hủy activity được gắn; Non-Interrupting Event tạo đường đi khác trong khi activity tiếp tục.",
                "Interrupting timeout kết thúc manager review; non-interrupting reminder để review tiếp tục active.",
                "So sánh outcome của interrupting escalation và non-interrupting reminder.",
            ),
            LessonVi(
                "Timeout Path rõ ràng",
                "Timeout là modeled business outcome khi business dự kiến nó, không tự động là technical incident.",
                "Vendor im lặng dẫn tới `timed_out` và ghi reason thay vì giả vờ persistence thất bại.",
                "Tách timeout, business rejection và technical connection failure trong test table.",
            ),
        ),
        (
            QuestionVi(
                "Timer form nào biểu diễn khoảng chờ tương đối?",
                "Duration",
                "Message name",
                "Candidate Group",
                "Duration như `PT48H` đo thời gian tương đối.",
            ),
            QuestionVi(
                "Điều gì phải khớp với Catching Message Event?",
                "Message name",
                "Lane name",
                "Quiz ID",
                "Message subscription được nhận diện bằng modeled message name.",
            ),
            QuestionVi(
                "Điều gì thu hẹp correlation về một business instance?",
                "Business key hoặc correlation data rõ ràng",
                "Process label ngẫu nhiên",
                "Chỉ deployment filename",
                "Stable correlation data chọn đúng waiting instance.",
            ),
            QuestionVi(
                "Interrupting Boundary Event làm gì?",
                "Hủy activity được gắn khi event trigger",
                "Luôn để activity tiếp tục chạy",
                "Deployment process khác",
                "Interrupting boundary semantic dừng attached scope.",
            ),
            QuestionVi(
                "Non-interrupting reminder làm gì?",
                "Bắt đầu đường khác trong khi activity tiếp tục",
                "Complete activity",
                "Xóa timer",
                "Non-interrupting Boundary Event giữ attached activity.",
            ),
            QuestionVi(
                "Khi nào timeout là business outcome?",
                "Khi process mô hình hóa rõ expected silence hoặc SLA expiry",
                "Chỉ khi Java crash",
                "Không bao giờ",
                "Expected timeout thuộc BPMN control flow thay vì technical incident handling.",
            ),
            QuestionVi(
                "Khi nào Message Catch subscription tồn tại?",
                "Khi execution tới modeled waiting point",
                "Tồn tại mãi trước deployment",
                "Chỉ sau khi mở Cockpit",
                "Correlation chỉ thành công khi appropriate subscription tồn tại.",
            ),
            QuestionVi(
                "Correlation nào không an toàn?",
                "Dùng key không unique có thể khớp nhiều subscription",
                "Dùng stable business key",
                "Dùng typed variable",
                "Ambiguous correlation có thể fail hoặc nhắm vào execution ngoài ý muốn.",
            ),
        ),
        (
            LabVi(
                "Mô hình hóa Correlation và Timeout",
                "Xác định message name, correlation, timer, boundary behavior và timeout outcome.",
            ),
        ),
    ),
    ModuleVi(
        8,
        "Job, Error và Incident",
        "Vận hành asynchronous work với business error, technical failure, retry và incident semantic rõ ràng.",
        (
            LessonVi(
                "Business Error và Technical Error",
                "Business Error là domain outcome được dự kiến; Technical Error nghĩa là execution không thực hiện được intended work.",
                "Credit bị từ chối là business; database không khả dụng là technical.",
                "Phân loại outcome theo việc business có hiểu và mô hình hóa chúng hay không.",
            ),
            LessonVi(
                "BPMN Error Event",
                "BPMN Error propagate tới Boundary Error Event hoặc Event Subprocess catcher khớp và thay đổi modeled control flow.",
                "Throw `approval-policy-violation` và catch tại subprocess boundary.",
                "Xác định error code, throw location, catcher và fallback outcome.",
            ),
            LessonVi(
                "Async Continuation và Job Executor",
                "Async-before hoặc async-after tạo transaction boundary cùng job được Job Executor chạy ngoài initiating call.",
                "Đặt async-before trên persistence để commit User Task completion trước technical integration work.",
                "Chọn transaction boundary và giải thích retry visibility.",
            ),
            LessonVi(
                "Retry cho Job và External Task",
                "Engine Job và External Task có execution ownership khác nhau nhưng đều cần bounded retry policy và observable failure detail.",
                "Dùng operational delay tăng dần cho vendor outage tạm thời và dừng sau documented limit.",
                "Thiết kế retry riêng cho transient và permanent failure.",
            ),
            LessonVi(
                "Xử lý Incident trong Cockpit",
                "Incident công khai failed execution cần operator điều tra; resolution sửa nguyên nhân, điều chỉnh state khi được phép và retry có chủ đích.",
                "Kiểm tra error detail, phục hồi database access, đặt retry rồi xác nhận token tiến lên trong Cockpit.",
                "Viết runbook có evidence, action, authorization và verification.",
            ),
        ),
        (
            QuestionVi(
                "Trường hợp nào là Business Error?",
                "Một policy rejection đã được mô hình hóa",
                "Database connection bị từ chối",
                "Worker process crash",
                "Policy rejection là expected domain outcome.",
            ),
            QuestionVi(
                "Điều gì bắt BPMN Error?",
                "Error Boundary Event hoặc Event Subprocess khớp",
                "CSS selector",
                "Message Flow tự động",
                "BPMN Error propagation đi theo modeled error catcher.",
            ),
            QuestionVi(
                "Async-before tạo điều gì?",
                "Transaction boundary và Engine Job",
                "Candidate User",
                "DMN Hit Policy",
                "Job Executor thực thi asynchronous continuation sau đó.",
            ),
            QuestionVi(
                "Ai thực thi Camunda Engine Job?",
                "Job Executor",
                "Tasklist user",
                "External Task worker",
                "Engine Job và External Task có executor khác nhau.",
            ),
            QuestionVi(
                "Retry policy nên phân biệt điều gì?",
                "Transient failure với permanent failure",
                "Dark theme với light theme",
                "Pool color với lane color",
                "Permanent failure không nên loop như transient outage.",
            ),
            QuestionVi(
                "Khi nào incident có thể xuất hiện?",
                "Khi technical execution cạn retry hoặc không thể tiếp tục",
                "Sau mọi business approval",
                "Khi quiz answer sai",
                "Incident báo hiệu execution state kỹ thuật cần operator chú ý.",
            ),
            QuestionVi(
                "Bước đầu tiên khi xử lý incident trong Cockpit là gì?",
                "Kiểm tra evidence và xác định nguyên nhân",
                "Xóa instance ngay",
                "Award XP",
                "Operator cần error detail và context trước khi thay đổi state.",
            ),
            QuestionVi(
                "Điều gì chứng minh incident đã recovery?",
                "Nguyên nhân được sửa và execution tiến lên như dự kiến",
                "Error message bị ẩn",
                "Model label thay đổi",
                "Resolution gồm verification, không chỉ đổi retry count.",
            ),
        ),
        (
            LabVi(
                "Xây dựng Incident Runbook",
                "Phân loại failure, đặt retry, xác định Cockpit recovery và kiểm chứng resolution.",
            ),
        ),
    ),
    ModuleVi(
        9,
        "DMN",
        "Xây dựng decision dựa trên FEEL với input, rule, Hit Policy và BPMN integration rõ ràng.",
        (
            LessonVi(
                "DMN Input, Output và Rule",
                "Decision Table map named input expression qua ordered rule tới output clause rõ ràng.",
                "Đánh giá `amount` và `risk` để tạo `decision` cùng `reviewerGroup`.",
                "Xác định typed input và output trước khi thêm rule.",
            ),
            LessonVi(
                "DMN Hit Policy",
                "FIRST trả rule khớp đầu tiên, UNIQUE yêu cầu tối đa một rule khớp, còn COLLECT trả mọi result khớp với aggregation tùy chọn.",
                "Dùng UNIQUE cho approval band không overlap và COLLECT cho các control cùng áp dụng.",
                "Chọn Hit Policy và chứng minh rule set đáp ứng policy đó.",
            ),
            LessonVi(
                "FEEL Unary Test",
                "DMN input entry dùng FEEL unary test như comparison, interval, list và wildcard tùy engine support.",
                "Dùng `<= 1000`, `[1000..5000]` và `-` cho các amount band.",
                "Viết test không overlap cùng boundary case.",
            ),
            LessonVi(
                "Tích hợp Business Rule Task",
                "BPMN Business Rule Task gọi deployed decision bằng stable key và map decision result về Process Variable.",
                "Gọi `purchase-approval-decision` và map `decision` tới gateway tiếp theo.",
                "Đặc tả decision key, input mapping, result mapping và hành vi khi không có result.",
            ),
        ),
        (
            QuestionVi(
                "DMN Input Expression cung cấp điều gì?",
                "Value được Rule Input Entry kiểm tra",
                "Một BPMN lane",
                "Một Java class loader",
                "Mỗi Input Clause đánh giá một value để rule matching.",
            ),
            QuestionVi(
                "UNIQUE yêu cầu điều gì?",
                "Tối đa một rule khớp",
                "Mọi rule phải khớp",
                "Rule không có output",
                "Nhiều UNIQUE match cho thấy table mơ hồ.",
            ),
            QuestionVi(
                "Điều gì làm FIRST deterministic?",
                "Rule order cùng match đầu tiên",
                "Random selection",
                "Candidate Group",
                "FIRST trả rule khớp sớm nhất.",
            ),
            QuestionVi(
                "COLLECT trả về điều gì?",
                "Mọi output của rule khớp",
                "Chỉ rule đầu tiên",
                "Không bao giờ có result",
                "COLLECT dành cho nhiều result cùng áp dụng.",
            ),
            QuestionVi(
                "Đâu là FEEL interval unary test?",
                "[1000..5000]",
                "${amount > 1000}",
                "SELECT * FROM amount",
                "Bracket notation biểu diễn inclusive FEEL interval.",
            ),
            QuestionVi(
                "Wildcard dash trong DMN Input Entry có nghĩa gì?",
                "Mọi input value đều khớp",
                "Decision bị xóa",
                "Chỉ null khớp",
                "Dấu gạch ngang không đặt restriction cho Input Clause đó.",
            ),
            QuestionVi(
                "BPMN gọi deployed decision bằng cách nào?",
                "Business Rule Task và decision key mapping",
                "Message Flow tới Tasklist",
                "CSS",
                "Business Rule Task tích hợp Process Flow với DMN Decision.",
            ),
            QuestionVi(
                "Cần kiểm thử gì tại interval boundary?",
                "Value ngay dưới, đúng tại và ngay trên mỗi boundary",
                "Chỉ một value ở giữa",
                "Chỉ text label",
                "Boundary test phát hiện gap và overlap.",
            ),
        ),
        (
            LabVi(
                "Xây dựng Approval Decision",
                "Xác định input, FEEL test, Hit Policy, output và Business Rule Task mapping.",
            ),
        ),
    ),
    ModuleVi(
        10,
        "Integration",
        "Dùng Camunda 7 engine-rest an toàn cho deployment, process start, correlation và external work.",
        (
            LessonVi(
                "Camunda 7 engine-rest",
                "REST base URL công khai engine resource; academy adapter chỉ append fixed path, áp timeout và mặc định luôn disabled.",
                "Probe `GET /engine` rồi report đúng state connected, disabled hoặc error.",
                "Tài liệu hóa base URL không nhúng credential hoặc resource path.",
            ),
            LessonVi(
                "Deployment và Process Start",
                "Deployment gửi BPMN dạng multipart data; start theo definition key dùng typed variable và business key tùy chọn.",
                "Deployment `purchase-approval.bpmn` rồi POST `process-definition/key/purchase-approval/start`.",
                "Map deployment response ID và evidence của started instance.",
            ),
            LessonVi(
                "Message và External Task REST",
                "Message correlation, fetch-and-lock, complete, BPMN Error và failure dùng resource cùng contract Camunda 7 REST riêng biệt.",
                "Correlate `vendor-response` và xử lý `persist-request` bằng `academy_worker`.",
                "Tạo request table có endpoint, required identifier và success status.",
            ),
            LessonVi(
                "Authentication, Timeout và Secret",
                "Basic credential chỉ thuộc protected environment configuration và outbound header; timeout cùng sanitized error ngăn hang và leak.",
                "Cấu hình `.env` cục bộ, từ chối redirect và không hiển thị password hay upstream error body.",
                "Threat-model rủi ro credential logging, redirect, timeout và fake success.",
            ),
        ),
        (
            QuestionVi(
                "Configuration nên chứa URL nào?",
                "Base URL của engine-rest",
                "Arbitrary callback URL do user cung cấp",
                "Deployment filename",
                "Adapter append fixed REST resource path vào base đã cấu hình.",
            ),
            QuestionVi(
                "GET /engine kiểm chứng điều gì?",
                "Process Engine name khả dụng và REST reachability",
                "Một process đã deployment",
                "Certificate là chính thức",
                "Engine-list health chứng minh REST response thật, không chứng minh deployment success.",
            ),
            QuestionVi(
                "Deployment được gửi tới Camunda 7 REST như thế nào?",
                "Multipart form data có resource",
                "Một CSS file",
                "Chỉ một SQLite row",
                "Resource `deployment/create` nhận multipart deployment data.",
            ),
            QuestionVi(
                "Start process bằng stable key như thế nào?",
                "POST process-definition/key/{key}/start",
                "GET /tasklist/start",
                "POST /certificate",
                "Camunda cung cấp REST resource start-by-definition-key.",
            ),
            QuestionVi(
                "Điều gì nhận diện ownership của fetch-and-lock?",
                "Worker ID",
                "Learner avatar",
                "Chỉ message name",
                "Cùng worker ID sở hữu và complete task lock.",
            ),
            QuestionVi(
                "Basic password nên xuất hiện ở đâu?",
                "Chỉ trong protected configuration và outbound Authorization header",
                "Trong URL",
                "Trong template",
                "Secret không được persist, log hoặc render.",
            ),
            QuestionVi(
                "Vì sao từ chối redirect?",
                "Để giữ credential và operation tại endpoint đã cấu hình",
                "Để cải thiện quiz scoring",
                "Để đổi BPMN semantic",
                "Đi theo redirect có thể gửi authorization hoặc mutation sang nơi khác.",
            ),
            QuestionVi(
                "Connection error phải report điều gì?",
                "Failure thật mà không tạo simulated success",
                "Fake deployment ID",
                "Password đã cấu hình",
                "Live failure phải tách biệt trong khi Simulation vẫn khả dụng.",
            ),
        ),
        (
            LabVi(
                "Map một REST Integration an toàn",
                "Map fixed resource, typed variable, auth, timeout, redirect và error behavior.",
            ),
        ),
    ),
    ModuleVi(
        11,
        "Testing và tư duy Production",
        "Kiểm chứng path, observability, versioning và operational change an toàn.",
        (
            LessonVi(
                "Process Test Matrix",
                "Test matrix hữu ích bao phủ happy, rejection, timeout, business-error và technical-failure path bằng input cùng observable assertion.",
                "Assert end state, variable, waiting task, incident và side effect cho purchase approval.",
                "Xây matrix có ít nhất năm path cùng authoritative evidence.",
            ),
            LessonVi(
                "History và Cockpit Observability",
                "Runtime state, history level, Cockpit view, log và business identifier cung cấp các evidence cùng retention tradeoff khác nhau.",
                "Tìm `REQ-001` bằng business key, kiểm tra activity path rồi correlate với worker log.",
                "Xác định operator có thể quan sát gì mà không lộ secret.",
            ),
            LessonVi(
                "Process Definition Versioning",
                "Mỗi deployment có thể tạo definition version mới; new instance thường dùng version mới nhất còn running instance giữ definition gốc nếu không migration.",
                "Deployment version 2 cho request mới trong khi instance version 1 hoàn tất an toàn.",
                "Lập kế hoạch compatibility cho variable, message, job và External Task topic.",
            ),
            LessonVi(
                "Migration và Production Readiness",
                "Migration map active activity instance giữa definition tương thích và cần backup, validation, authorization, rollback thinking cùng operational rehearsal.",
                "Chỉ map `task_manager_review` từ v1 tới activity v2 tương thích sau khi test migration plan.",
                "Tạo go/no-go checklist bao phủ recovery, security, load và support ownership.",
            ),
        ),
        (
            QuestionVi(
                "Path nào thuộc process test matrix tối thiểu?",
                "Happy, rejection, timeout và technical failure",
                "Chỉ happy path",
                "Chỉ page rendering",
                "Bao phủ branch và failure chứng minh modeled outcome cùng recovery.",
            ),
            QuestionVi(
                "Đâu là observable process assertion?",
                "Expected end state, variable, task, incident hoặc side effect",
                "Màu sơ đồ",
                "Ý kiến developer",
                "Test cần evidence từ engine state hoặc controlled integration.",
            ),
            QuestionVi(
                "Vì sao dùng business key trong vận hành?",
                "Nó nối business request với process evidence",
                "Nó thay Process Definition key",
                "Nó lưu password",
                "Stable business identifier hỗ trợ support và correlation.",
            ),
            QuestionVi(
                "Mặc định running instance ra sao sau deployment mới?",
                "Giữ nguyên definition version ban đầu",
                "Tất cả tự động migration",
                "Bị xóa",
                "Version deployment và running-instance migration là hai quyết định riêng.",
            ),
            QuestionVi(
                "Instance nào thường start trên version mới nhất?",
                "New instance start bằng definition key không chỉ định version",
                "Mọi historic instance",
                "Chỉ failed job",
                "Start-by-key resolve Process Definition mới nhất đủ điều kiện.",
            ),
            QuestionVi(
                "Migration phải map điều gì?",
                "Active activity instance tới target activity tương thích",
                "Quiz option tới CSS",
                "Password tới URL",
                "Migration instruction liên kết current execution state với target definition.",
            ),
            QuestionVi(
                "Production readiness gồm điều gì?",
                "Recovery, security, capacity, observability và ownership",
                "Chỉ màu BPMN",
                "Chỉ một local simulation thành công",
                "Production operation bao phủ technical và organizational control.",
            ),
            QuestionVi(
                "Đâu là safe rollout principle?",
                "Test, observe, giới hạn impact và giữ recovery path",
                "Đổi mọi instance cùng lúc mà không backup",
                "Ẩn failure",
                "Controlled rollout giúp evidence và rollback khả thi.",
            ),
        ),
        (
            LabVi(
                "Tạo Production Test Plan",
                "Bao phủ path, evidence, versioning, migration, observability và recovery.",
            ),
        ),
    ),
)


def _lesson_markdown(module_title: str, lesson: LessonVi) -> str:
    topic = lesson.title.lower()
    return f"""## Câu chuyện

Nhóm Smart Lab phải đưa ra quyết định thiết kế về {topic} trước khi workflow có thể được review và vận hành an toàn.

## Mục tiêu

- Giải thích execution meaning thay vì chỉ dựa vào hình thức sơ đồ.
- Tạo một quyết định thiết kế có thể kiểm thử cho purchase-approval process.

## Khái niệm

{lesson.concept}

## Ví dụ đời thường

Hãy xem process như một chuyến giao hàng có tracking: mỗi handoff cần owner, rule và bằng chứng cho thấy expected state đã đạt được.

## Ví dụ Camunda

{lesson.example}

## Kiểm tra kiến thức

Nêu điều engine hoặc worker phải quan sát, rồi xác định một lựa chọn trông tương tự nhưng có ngữ nghĩa khác.

## Thử thách

{lesson.challenge}

## Tóm tắt

{lesson.title} đáng tin cậy khi meaning, data contract, failure behavior và verification evidence đều rõ ràng trong học vực {module_title}.
"""


def _lab_markdown(module_title: str, goal: str) -> str:
    return f"""## Bối cảnh

Smart Lab Purchase Approval cần một artifact có thể review cho học vực {module_title} trước khi implementation tiếp tục.

## Mục tiêu

{goal}

## Trạng thái ban đầu

Process key là `smart-lab-purchase-approval`; requester, manager, finance, vendor integration, timeout và persistence behavior đã được xác định.

## Các bước

1. Nêu ít nhất bốn khái niệm Camunda 7 liên quan.
2. Giải thích cách áp dụng chúng vào Smart Lab scenario.
3. Xác định một semantic hoặc operational risk.
4. Cung cấp ít nhất hai verification check có thể quan sát.

## Định dạng nộp bài

Nộp JSON với `concepts` là list string, `application` và `risk` là explanatory string, còn `verification` là list string.

## Gợi ý

- Dùng execution semantic thay vì chỉ nhìn hình thức sơ đồ.
- Tách riêng evidence của Simulation Mode và Live Camunda 7.
- Verification phải nêu observable state, không nêu cảm nhận cá nhân.

## Tiêu chí hoàn thành

Concept bao quát lab domain, application và risk đủ cụ thể, đồng thời có ít nhất hai check để học viên khác tái lập.
"""


def _quiz_translation(module: ModuleVi) -> dict[str, object]:
    questions: dict[str, object] = {}
    for index, seed in enumerate(module.questions, start=1):
        values = [seed.wrong_a, seed.correct, seed.wrong_b]
        rotation = (module.order + index) % 3
        values = values[rotation:] + values[:rotation]
        questions[f"question-{module.order:02d}-01-{index:02d}"] = {
            "prompt": seed.prompt,
            "options": dict(zip("abc", values, strict=True)),
            "explanation": seed.explanation,
            "feedback": {
                "misconception": "Lựa chọn đó thuộc một ranh giới ngữ nghĩa Camunda 7 khác.",
                "conceptual_hint": seed.explanation,
                "similar_example": (
                    f"Áp dụng cùng sự phân biệt này cho {module.title} "
                    "trong Smart Lab Purchase Approval."
                ),
            },
        }
    return {"title": f"Kiểm tra {module.title}", "questions": questions}


def _load_pack(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Vietnamese locale pack must be a JSON object")
    return payload


def main() -> int:
    pack = _load_pack(LOCALE_PATH)
    modules = cast(dict[str, Any], pack["modules"])
    lessons = cast(dict[str, Any], pack["lessons"])
    quizzes = cast(dict[str, Any], pack["quizzes"])
    labs = cast(dict[str, Any], pack["labs"])
    if not all(isinstance(item, dict) for item in (modules, lessons, quizzes, labs)):
        raise ValueError("Vietnamese locale pack sections must be JSON objects")
    canonical_by_order = {module.order: module for module in MODULES}
    for module in VI_MODULES:
        canonical = canonical_by_order[module.order]
        if len(module.lessons) != len(canonical.lessons):
            raise ValueError(
                f"Lesson translation count mismatch for module {module.order}"
            )
        if len(module.questions) != len(canonical.questions):
            raise ValueError(
                f"Question translation count mismatch for module {module.order}"
            )
        if len(module.labs) != len(canonical.labs):
            raise ValueError(
                f"Lab translation count mismatch for module {module.order}"
            )
        module_id = f"module-{module.order:02d}"
        modules[module_id] = {
            "title": module.title,
            "description": module.description,
        }
        for index, lesson_translation in enumerate(module.lessons, start=1):
            lessons[f"lesson-{module.order:02d}-{index:02d}"] = {
                "title": lesson_translation.title,
                "objectives": [
                    f"Giải thích {lesson_translation.title.lower()} bằng thuật ngữ Camunda 7 chính xác.",
                    "Áp dụng khái niệm vào Smart Lab Purchase Approval.",
                ],
                "markdown": _lesson_markdown(module.title, lesson_translation),
            }
        quizzes[f"quiz-{module.order:02d}-01"] = _quiz_translation(module)
        for index, lab_translation in enumerate(module.labs, start=1):
            labs[f"lab-{module.order:02d}-{index:02d}"] = {
                "title": lab_translation.title,
                "markdown": _lab_markdown(module.title, lab_translation.goal),
            }
    LOCALE_PATH.write_text(
        json.dumps(pack, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        "Seeded reviewed Vietnamese translations for modules "
        + ", ".join(str(module.order) for module in VI_MODULES)
        + "."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
