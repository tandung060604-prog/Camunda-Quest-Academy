# Product Scope

## Target platform

- Curriculum terminology and optional REST integration target Camunda 7.24 LTS.
- The Python learning website does not bundle Java, a Camunda engine, or Camunda web applications.
- Simulation Mode remains the complete default learning path.

## In scope

- Local learner profile without mandatory authentication.
- Twelve learning regions.
- Lessons, quizzes, labs, boss challenges, and a capstone.
- XP, levels, badges, quests, streak, and skill tree.
- BPMN element trainer.
- Lightweight workflow simulator.
- Limited Unified EL/JUEL-style condition practice for BPMN.
- Limited FEEL practice for DMN decision tables.
- DMN decision-table simulator.
- Capstone milestone submission and rubric.
- Final assessment.
- PDF course-completion certificate.
- Local certificate verification.
- Optional Camunda 7 `engine-rest` health check and adapter.

## Out of scope for MVP

- Multiplayer.
- Public leaderboard.
- Cloud account.
- Payment.
- Social login.
- Real-time collaboration.
- Full BPMN Modeler replacement.
- Running arbitrary user code.
- Full Unified EL/JUEL or FEEL language implementation.
- Official Camunda certification.
- Automatic Camunda installation.
- Bundled Java runtime, process engine, or Java build toolchain.
- Production Kubernetes deployment.

## Primary users

- Students.
- Junior developers.
- Business analysts new to BPMN.
- AI and robotics learners exploring orchestration.

## Core acceptance journey

```text
Create profile
→ Complete orientation
→ Pass BPMN quiz
→ Complete BPMN lab
→ Earn badge
→ Progress through modules
→ Complete capstone
→ Pass final assessment
→ Receive certificate
→ Verify certificate
```
