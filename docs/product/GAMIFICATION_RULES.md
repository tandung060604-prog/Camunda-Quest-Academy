# Gamification Rules

## XP

- Complete required lesson: 20 XP
- Correct quiz answer: 10 XP
- First passing attempt for a quiz: bonus 40 XP
- Complete lab: 100 XP
- Complete lab without hints: bonus 30 XP
- Administrator verifies a practice stage: 100 XP
- Complete all fourteen verified practice stages: bonus 300 XP
- Complete boss challenge: 300 XP
- Complete capstone: 1000 XP

The backend calculates XP. The frontend never submits authoritative XP totals.

## Levels

1. Process Explorer
2. BPMN Apprentice
3. Workflow Builder
4. Automation Engineer
5. Process Orchestrator
6. Camunda Practitioner

Level thresholds must be stored in configuration and covered by tests.

Configured MVP thresholds:

| Level | Name | Minimum XP |
| --- | --- | ---: |
| 1 | Process Explorer | 0 |
| 2 | BPMN Apprentice | 120 |
| 3 | Workflow Builder | 300 |
| 4 | Automation Engineer | 600 |
| 5 | Process Orchestrator | 1000 |
| 6 | Camunda Practitioner | 1600 |

## Cultivation presentation

The interface presents six backend-authoritative academic levels as a parallel
cultivation journey: Khai Mạch, Luyện Khí, Trúc Cơ, Kim Đan, Nguyên Anh, and
Hóa Thần. Academic level remains XP-based. Cultivation realm is a separate
server-owned projection and advances only after an explicit breakthrough when
both the next XP threshold and these mastery gates are satisfied:

| Realm | XP threshold | Newly required module mastery |
| --- | ---: | --- |
| Khai Mạch | 0 | None |
| Luyện Khí | 120 | Module 0 |
| Trúc Cơ | 300 | Modules 1–2 |
| Kim Đan | 600 | Modules 3–4 |
| Nguyên Anh | 1000 | Modules 5–8 |
| Hóa Thần | 1600 | Modules 9–11 |

Module mastery means every required lesson is completed and every linked quiz
is passed. Practice-track completion is an independent certificate gate. A
breakthrough records only a realm event; it never awards XP and never alters
assessment history. Ascension has no payment, urgency, loss, random reward, or
client-submitted progress.

## Badges

- First Process
- BPMN Explorer
- Gateway Guardian
- Expression Navigator
- Human Task Hero
- External Task Specialist
- Event Handler
- Incident Resolver
- DMN Strategist
- Testing Champion
- Final Project Finisher
- Camunda Quest Graduate

Badge definitions are seeded with stable IDs. Earned badges use a unique
learner-and-badge key, so recalculating eligibility never creates duplicates.

## Scholarly artifacts

The sanctuary presents six collection items derived only from existing earned
badges: BPMN Brush, Gateway Compass, Variable Jade Slip, Timer Disc, Cockpit
Lantern, and Camunda Quest Seal. Artifacts have no separate inventory table,
random drop, trade, boost, or scoring effect. If the source badge is not earned,
the corresponding artifact remains visibly sealed.

## Daily quests

The local MVP derives five quests from authoritative activity, attempt, and XP
records for the current UTC+7 learning day:

- submit one quiz attempt;
- answer three quiz questions correctly;
- submit or advance one practice stage;
- earn 50 XP;
- complete two meaningful actions.

Quests do not use urgency, expiry punishment, paid boosts, or client-submitted
progress.

## Hint policy

- Attempt 1: explain the misconception.
- Attempt 2: provide a conceptual hint.
- Attempt 3: provide a similar example.
- Attempt 4: allow full solution and remove only the no-hint bonus.

Retries remain unlimited.

## Streak

A learning day counts when the learner completes at least one meaningful action:

- required lesson;
- quiz attempt;
- practice-stage submission or verified pass;
- capstone milestone.

Opening the website alone does not count.

The first meaningful day starts a streak at one. A following calendar day adds
one, another action on the same day changes nothing, and returning after a gap
starts a new streak at one without removing XP or badges.

## Ethical rules

- No loot boxes.
- No paid boosts.
- No punishment for missed days.
- No manipulative urgency.
- Sound is off by default.
- Reduced motion must be supported.
- Ambience and semantic-effect levels are device-local preferences and never
  affect learning state.
- Low-effects mode must stop decorative motion and timed trace playback without
  changing content, scoring, or keyboard access.
