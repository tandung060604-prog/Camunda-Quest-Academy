"""Stable badge definitions and idempotent seed routine."""

import json
from dataclasses import dataclass
from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domains.profiles.models import Badge


@dataclass(frozen=True, slots=True)
class BadgeDefinition:
    slug: str
    title: str
    description: str
    icon: str
    rule_type: str
    rule_value: str


BADGES = (
    BadgeDefinition(
        "first-process",
        "First Process",
        "Complete your first required lesson.",
        "first-process",
        "lessons_completed",
        "1",
    ),
    BadgeDefinition(
        "bpmn-explorer",
        "BPMN Explorer",
        "Complete the BPMN Foundation module.",
        "bpmn-explorer",
        "module_completed",
        "module-02",
    ),
    BadgeDefinition(
        "gateway-guardian",
        "Gateway Guardian",
        "Complete the Gateways module.",
        "gateway-guardian",
        "module_completed",
        "module-03",
    ),
    BadgeDefinition(
        "expression-navigator",
        "Expression Navigator",
        "Complete Variables and Expressions.",
        "expression-navigator",
        "module_completed",
        "module-04",
    ),
    BadgeDefinition(
        "human-task-hero",
        "Human Task Hero",
        "Complete Human Tasks and Forms.",
        "human-task-hero",
        "module_completed",
        "module-05",
    ),
    BadgeDefinition(
        "external-task-specialist",
        "External Task Specialist",
        "Complete Service Tasks and External Tasks.",
        "external-task-specialist",
        "module_completed",
        "module-06",
    ),
    BadgeDefinition(
        "event-handler",
        "Event Handler",
        "Complete Events and Messages.",
        "event-handler",
        "module_completed",
        "module-07",
    ),
    BadgeDefinition(
        "incident-resolver",
        "Incident Resolver",
        "Complete Jobs, Errors, and Incidents.",
        "incident-resolver",
        "module_completed",
        "module-08",
    ),
    BadgeDefinition(
        "dmn-strategist",
        "DMN Strategist",
        "Complete the DMN module.",
        "dmn-strategist",
        "module_completed",
        "module-09",
    ),
    BadgeDefinition(
        "testing-champion",
        "Testing Champion",
        "Pass every available curriculum quiz.",
        "testing-champion",
        "all_quizzes_passed",
        "all",
    ),
    BadgeDefinition(
        "final-project-finisher",
        "Final Project Finisher",
        "Complete the Smart Lab Purchase Approval capstone.",
        "final-project-finisher",
        "capstone_completed",
        "true",
    ),
    BadgeDefinition(
        "camunda-quest-graduate",
        "Camunda Quest Graduate",
        "Meet all local course-completion requirements.",
        "camunda-quest-graduate",
        "certificate_issued",
        "true",
    ),
)


def seed_badges(session: Session) -> None:
    """Insert missing stable badge definitions without changing earned badges."""
    existing = set(session.scalars(select(Badge.slug)))
    for definition in BADGES:
        if definition.slug in existing:
            continue
        session.add(
            Badge(
                id=str(uuid5(NAMESPACE_URL, f"camunda-quest:{definition.slug}")),
                slug=definition.slug,
                title=definition.title,
                description=definition.description,
                icon=definition.icon,
                unlock_rule=json.dumps(
                    {"type": definition.rule_type, "value": definition.rule_value},
                    sort_keys=True,
                ),
            )
        )
    session.commit()
