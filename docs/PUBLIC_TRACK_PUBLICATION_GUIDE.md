# Public Track Publication Guide

## Positioning

Use this description consistently:

> **Camunda 7 Practice Track** is a Vietnamese-first, evidence-based learning
> path with 14 ordered practice stages. A stage normally takes 2–3 focused
> hours; “Day” is a learning unit, not a calendar deadline.

Do not call it an official Camunda course, official certification, or an
affiliate program.

## Source of truth

The GitHub repository is canonical. The landing page and blog posts should link
back to the relevant BPMN, test case, report, or plan rather than duplicating
technical details that will drift over time.

Public landing source: `public-track/`.

## Recommended publication sequence

Publish four articles instead of fourteen long daily posts:

| Article | Scope | Core proof to link |
|---|---|---|
| 1. Camunda from zero | Day 1–3 | First BPMN, variables, gateway report |
| 2. Events and REST | Day 4–6 | Timer, message/signal, REST evidence |
| 3. Workflow automation | Day 7–11 | External Task, worker, retry/incident, DMN |
| 4. OCR capstone blueprint | Day 12–14 | Scope, architecture, test matrix, demo |

Each article should contain:

1. The practical question for the stage group.
2. One compact BPMN flow diagram or screenshot that is safe to publish.
3. One difficult bug or misconception and the verified fix.
4. A short “what I can do now” conclusion.
5. Links to the canonical repository artifacts.

Use the same article series title on Hashnode or DEV Community. If the same
post appears on multiple platforms, set the canonical URL to the original post
or clearly point readers to the GitHub repository as the canonical source.

## Privacy and evidence review

Before a link or image becomes public, remove or obscure:

- passwords, tokens, cookies, authorization headers, and `.env` values;
- personal Windows paths or usernames when they add no learning value;
- real identity documents, PII, private business data, and raw OCR inputs;
- unreviewed mentor comments or learner progress records.

Prefer stable identifiers such as BPMN element IDs, process keys, business keys
created for tests, and redacted REST responses.

## GitHub Pages release checklist

1. Review `public-track/` with the privacy checklist above.
2. Enable **Settings → Pages → Source → GitHub Actions** in the repository.
3. Push the prepared workflow and public-track files to `main`.
4. Open the generated Pages URL and check all GitHub links.
5. Add the Pages URL to the repository README and the first article.

The workflow publishes only `public-track/`, not the complete `docs/` tree.
