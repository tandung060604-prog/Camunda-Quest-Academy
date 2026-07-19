"""Code-owned ethical gamification configuration."""

from dataclasses import dataclass
from datetime import timedelta, timezone

LEARNING_TIMEZONE = timezone(timedelta(hours=7), "Asia/Ho_Chi_Minh")


@dataclass(frozen=True, slots=True)
class LevelDefinition:
    number: int
    name: str
    minimum_xp: int
    realm_vi: str
    realm_en: str
    cultivation_title_vi: str


@dataclass(frozen=True, slots=True)
class CultivationGateDefinition:
    realm_number: int
    required_module_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ArtifactDefinition:
    slug: str
    source_badge_slug: str
    name_vi: str
    name_en: str
    description_vi: str
    description_en: str
    symbol: str


LEVELS = (
    LevelDefinition(
        1, "Process Explorer", 0, "Khai Mạch", "Meridian Awakening", "Sơ nhập Quy trình"
    ),
    LevelDefinition(
        2, "BPMN Apprentice", 120, "Luyện Khí", "Qi Refining", "Học đồ BPMN"
    ),
    LevelDefinition(
        3,
        "Workflow Builder",
        300,
        "Trúc Cơ",
        "Foundation Establishment",
        "Kiến tạo Workflow",
    ),
    LevelDefinition(
        4, "Automation Engineer", 600, "Kim Đan", "Golden Core", "Kỹ sư Tự động hóa"
    ),
    LevelDefinition(
        5,
        "Process Orchestrator",
        1000,
        "Nguyên Anh",
        "Nascent Soul",
        "Điều phối Quy trình",
    ),
    LevelDefinition(
        6,
        "Camunda Practitioner",
        1600,
        "Hóa Thần",
        "Spirit Transformation",
        "Hành giả Camunda 7",
    ),
)


CULTIVATION_GATES = (
    CultivationGateDefinition(1, ()),
    CultivationGateDefinition(2, ("module-00",)),
    CultivationGateDefinition(3, ("module-01", "module-02")),
    CultivationGateDefinition(4, ("module-03", "module-04")),
    CultivationGateDefinition(
        5,
        ("module-05", "module-06", "module-07", "module-08"),
    ),
    CultivationGateDefinition(6, ("module-09", "module-10", "module-11")),
)


ARTIFACTS = (
    ArtifactDefinition(
        "bpmn-brush",
        "bpmn-explorer",
        "Bút BPMN",
        "BPMN Brush",
        "Ghi nhận năng lực lựa chọn ký hiệu BPMN theo đúng ngữ nghĩa.",
        "Recognizes mastery of semantically correct BPMN element selection.",
        "筆",
    ),
    ArtifactDefinition(
        "gateway-compass",
        "gateway-guardian",
        "La bàn Gateway",
        "Gateway Compass",
        "Ghi nhận năng lực phân nhánh và đồng bộ token an toàn.",
        "Recognizes safe token branching and synchronization.",
        "盤",
    ),
    ArtifactDefinition(
        "variable-jade",
        "expression-navigator",
        "Ngọc giản Variable",
        "Variable Jade Slip",
        "Ghi nhận năng lực quản lý variable, scope, mapping và expression.",
        "Recognizes mastery of variables, scope, mappings, and expressions.",
        "玉",
    ),
    ArtifactDefinition(
        "timer-compass",
        "event-handler",
        "Pháp bàn Timer",
        "Timer Disc",
        "Ghi nhận năng lực mô hình hóa timer, message và correlation.",
        "Recognizes mastery of timers, messages, and correlation.",
        "時",
    ),
    ArtifactDefinition(
        "cockpit-lantern",
        "incident-resolver",
        "Đèn Cockpit",
        "Cockpit Lantern",
        "Ghi nhận năng lực phân tích retry, lỗi kỹ thuật và incident.",
        "Recognizes mastery of retries, technical failures, and incidents.",
        "燈",
    ),
    ArtifactDefinition(
        "quest-seal",
        "final-project-finisher",
        "Ấn Camunda Quest",
        "Camunda Quest Seal",
        "Ghi nhận capstone Smart Lab Purchase Approval đã hoàn thành.",
        "Recognizes completion of the Smart Lab Purchase Approval capstone.",
        "印",
    ),
)


def level_for_xp(total_xp: int) -> LevelDefinition:
    """Return the highest configured level reached by total XP."""
    return max(
        (level for level in LEVELS if total_xp >= level.minimum_xp),
        key=lambda level: level.number,
    )
