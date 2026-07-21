# Product Scope

## Target platform

- Curriculum terminology and optional REST integration target Camunda 7.24 LTS.
- The Python learning website does not bundle Java, a Camunda engine, or Camunda web applications.
- Simulation Mode remains the complete default learning path.

## In scope

- Local learner profile with local username/password login and signed sessions.
- Twelve learning regions.
- Lessons, expanded quizzes, optional labs, boss challenges, a fourteen-stage
  evidence-based practice track, and a capstone.
- XP, levels, badges, quests, streak, and skill tree.
- BPMN element trainer.
- Lightweight workflow simulator.
- Limited Unified EL/JUEL-style condition practice for BPMN.
- Limited FEEL practice for DMN decision tables.
- DMN decision-table simulator.
- Capstone milestone submission and rubric.
- Local administrator review of bounded practice evidence references.
- A content-only external project showcase with workflow, acceptance criteria,
  and optional repository/demo links.
- Final assessment.
- PDF course-completion certificate.
- Local certificate verification.
- Protected local administrator dashboard, private XP leaderboard, and learner
  activity statistics.
- Optional Camunda 7 `engine-rest` health check and adapter.

## Out of scope for MVP

- Multiplayer.
- Public leaderboard; rankings remain visible only to a local administrator.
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
- Running OCR workers, AI models, or external project code inside the academy.
- Uploading or storing identity documents for the OCR project showcase.

## Primary users

- Students.
- Junior developers.
- Business analysts new to BPMN.
- AI and robotics learners exploring orchestration.

## Core acceptance journey

```text
Create account and profile
→ Log in
→ Complete orientation
→ Pass BPMN quiz
→ Complete lesson and quiz regions
→ Submit and pass fourteen reviewed practice stages
→ Earn badge
→ Progress through modules
→ Complete capstone
→ Pass final assessment
→ Receive certificate
→ Verify certificate
```
