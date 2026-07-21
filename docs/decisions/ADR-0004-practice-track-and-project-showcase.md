# ADR-0004: Practice track replaces required labs and OCR remains external

- Status: Accepted
- Date: 2026-07-20

## Context

The academy already has a complete lesson, quiz, lab, capstone, assessment, and
certificate journey. The learner is also completing a separate evidence-based
Camunda 7 practice program over fourteen ordered stages. Keeping fifteen labs
as a second mandatory practical gate duplicates effort, while embedding the
proposed OCR bank-card-opening project would add workers, document storage, AI
dependencies, and privacy risks to an otherwise lightweight academy.

The change crosses curriculum, scoring, XP, progression, persistence,
administration, and certificate eligibility, so it requires one explicit
policy rather than isolated UI changes.

## Decision

- Add a validated fourteen-stage Camunda 7 practice track. A stage is an
  ordered learning unit, not a calendar deadline.
- Learners submit bounded evidence summaries and references. Only a local
  administrator can review, score, and pass a stage.
- Replace required labs in module mastery and certificate eligibility only
  after the practice submission/review journey is working and tested.
- Preserve lab content, APIs, attempt history, hints, and earned XP as optional
  legacy practice. Do not hard-delete lab tables in this migration.
- Expand the canonical quiz bank from 81 to 120 questions: ten questions for
  each of modules 0–11, with complete Vietnamese feedback coverage.
- Use assessment weights: quizzes 30%, practice 25%, boss challenges 15%, final
  assessment 10%, and Smart Lab capstone 20%.
- Award 40 XP once for the first passing attempt of each quiz, 100 XP once for
  each passed practice stage, and 300 XP once for the complete practice track.
- Keep existing XP level thresholds for this release. Recalibration requires a
  separate migration decision.
- Keep Smart Lab Purchase Approval as the internal, deterministically scored
  certificate capstone.
- Present OCR-assisted bank card opening only as a validated local project
  showcase containing workflow, scope, architecture boundary, test matrix,
  acceptance criteria, and optional external links.
- Do not run OCR, poll workers, accept identity-document uploads, probe external
  links, or make the showcase an XP/certificate dependency.

## Alternatives considered

### Delete labs immediately

Rejected because module unlocks, assessment, admin statistics, XP history, API
contracts, and existing learner records depend on lab data.

### Keep both labs and the fourteen-stage track mandatory

Rejected because it duplicates practical assessment and makes the course
longer without adding proportional evidence of mastery.

### Embed the OCR project inside the academy

Rejected because it would enlarge the runtime, introduce sensitive document
handling, and blur the boundary between the learning product and an external
portfolio project.

### Let learners mark practice stages complete

Rejected because browser-owned completion would undermine evidence-based
progress, XP, and certificate integrity.

## Consequences

Positive:

- practical learning is demonstrated through real external work;
- the academy stays Python-only, local-first, and lightweight;
- quiz coverage and feedback depth increase;
- existing lab and certificate history remain readable;
- the OCR idea is visible without becoming an application dependency.

Tradeoffs:

- passing the practice track requires an administrator review action;
- assessment policy and smoke-test fixtures require migration;
- lab routes remain supported even though labs are no longer mandatory;
- project repository/demo links are unavailable until configured explicitly.
