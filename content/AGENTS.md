# Course Content Agent Instructions

Applies to `content/`.

## Content goals

Each lesson must produce observable learning progress. Avoid long theory-only pages.

A standard lesson should contain:

1. Story context
2. Learning objectives
3. Core explanation
4. Everyday analogy
5. Camunda example
6. Interactive check
7. Practical challenge
8. Feedback
9. Summary
10. XP reward

## File boundaries

- One module per directory.
- One lesson per Markdown file.
- Quiz data must not expose correct answers through public lesson endpoints.
- Lab fixtures and evaluator rules must remain server-side.
- Do not duplicate glossary definitions across lessons.

## Required metadata

Every lesson needs:

- id
- slug
- title
- order
- estimated_minutes
- objectives
- prerequisites
- xp_reward
- required

Every quiz needs:

- id
- lesson_id
- passing_score
- questions
- answer explanations

Every lab needs:

- id
- lesson_id
- instructions
- starter_state
- validation_rules
- hints
- xp_reward

## Camunda accuracy

Use Camunda 7.24 LTS terminology. Clearly distinguish:

- Simulation Mode
- Live Camunda 7 Mode
- BPMN model
- executable process
- Process Engine and Job Executor
- Java Delegate and delegate expression
- external task, topic, lock, and worker
- user task
- Tasklist and Cockpit
- Unified EL/JUEL for BPMN and FEEL for DMN
- technical error
- business error
- incident

Do not claim simulated execution is a real Camunda engine.
