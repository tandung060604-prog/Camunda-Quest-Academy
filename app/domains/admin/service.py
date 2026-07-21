"""Administrator-only learner statistics and deterministic ranking."""

from sqlalchemy.orm import Session

from app.domains.admin.repository import AdminRepository
from app.domains.admin.schemas import (
    AdminDashboardRead,
    AdminSummaryRead,
    LeaderboardEntryRead,
    RecentActivityRead,
)
from app.domains.curriculum.service import CurriculumService
from app.domains.gamification.config import level_for_xp
from app.domains.gamification.service import GamificationService


class AdminService:
    def __init__(self, session: Session, curriculum: CurriculumService) -> None:
        self.repository = AdminRepository(session)
        self.gamification = GamificationService(session, curriculum)
        self.curriculum = curriculum

    def dashboard(self) -> AdminDashboardRead:
        rows: list[LeaderboardEntryRead] = []
        for profile in self.repository.profiles():
            account = self.repository.account(profile.id)
            stats = self.repository.stats(profile.id)
            total_xp = stats.total_xp if stats else 0
            level = level_for_xp(total_xp)
            completed_lessons = self.repository.completed_lessons(profile.id)
            quiz_attempts, quizzes_passed = self.repository.quiz_counts(profile.id)
            lab_attempts, labs_passed = self.repository.lab_counts(profile.id)
            mastered_regions = sum(
                self.gamification.module_completed(profile.id, module_id)
                for module_id in self.curriculum.catalog.modules
            )
            rows.append(
                LeaderboardEntryRead(
                    rank=0,
                    learner_id=profile.id,
                    username=account.username if account else None,
                    display_name=profile.display_name,
                    role=account.role if account else "legacy",
                    total_xp=total_xp,
                    level_number=level.number,
                    level_name=level.name,
                    completed_lessons=completed_lessons,
                    mastered_regions=mastered_regions,
                    quiz_attempts=quiz_attempts,
                    quizzes_passed=quizzes_passed,
                    lab_attempts=lab_attempts,
                    labs_passed=labs_passed,
                    last_activity_at=self.repository.last_activity_at(profile.id),
                )
            )
        rows.sort(
            key=lambda item: (
                -item.total_xp,
                -item.mastered_regions,
                item.display_name.casefold(),
                item.learner_id,
            )
        )
        leaderboard = [item.model_copy(update={"rank": rank}) for rank, item in enumerate(rows, 1)]
        total_quiz_attempts = sum(item.quiz_attempts for item in leaderboard)
        total_quizzes_passed = sum(item.quizzes_passed for item in leaderboard)
        total_lab_attempts = sum(item.lab_attempts for item in leaderboard)
        total_labs_passed = sum(item.labs_passed for item in leaderboard)
        total_xp = sum(item.total_xp for item in leaderboard)
        total_accounts, admin_accounts = self.repository.account_counts()
        (
            practice_submitted,
            practice_changes_requested,
            practice_passed,
            practice_average_score,
        ) = self.repository.practice_summary()
        summary = AdminSummaryRead(
            total_profiles=len(leaderboard),
            total_accounts=total_accounts,
            admin_accounts=admin_accounts,
            total_xp=total_xp,
            average_xp=round(total_xp / len(leaderboard)) if leaderboard else 0,
            completed_lessons=sum(item.completed_lessons for item in leaderboard),
            mastered_regions=sum(item.mastered_regions for item in leaderboard),
            quiz_attempts=total_quiz_attempts,
            quiz_pass_rate=(
                round(total_quizzes_passed * 100 / total_quiz_attempts)
                if total_quiz_attempts
                else 0
            ),
            lab_attempts=total_lab_attempts,
            lab_pass_rate=(
                round(total_labs_passed * 100 / total_lab_attempts)
                if total_lab_attempts
                else 0
            ),
            practice_submitted=practice_submitted,
            practice_changes_requested=practice_changes_requested,
            practice_passed=practice_passed,
            practice_average_score=practice_average_score,
            certificates_issued=self.repository.certificate_count(),
        )
        recent_activity = []
        for event in self.repository.recent_events():
            recent_profile = self.repository.profile(event.learner_id)
            if recent_profile is None:
                continue
            account = self.repository.account(event.learner_id)
            recent_activity.append(
                RecentActivityRead(
                    learner_id=event.learner_id,
                    display_name=recent_profile.display_name,
                    username=account.username if account else None,
                    event_type=event.event_type,
                    created_at=event.created_at,
                )
            )
        return AdminDashboardRead(
            summary=summary,
            leaderboard=leaderboard,
            recent_activity=recent_activity,
        )
