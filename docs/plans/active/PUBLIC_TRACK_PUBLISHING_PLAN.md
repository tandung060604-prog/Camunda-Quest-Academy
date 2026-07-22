# Public Track Publishing Plan

**Status:** `READY_TO_PUBLISH` — built and verified locally on 2026-07-21.

## Objective

Publish a public-safe, static introduction to the Camunda 7 practice track
without exposing the Academy's local runtime, learner data, private review
details, or all internal documentation.

## Scope

- Static landing page under `public-track/`.
- GitHub Pages workflow that uploads only `public-track/`.
- Publication guide for a four-part article series.
- Public positioning: 14 ordered practice stages, typically 2–3 hours per
  stage; a stage is not a calendar deadline.

## Non-goals

- Do not publish the FastAPI application or its SQLite data.
- Do not deploy automatically during local development.
- Do not imply Camunda affiliation or certification.
- Do not copy real credentials, local paths, personal information, or raw proof
  screenshots into the landing page.

## Completion checklist

- [x] Landing page works without JavaScript or a build toolchain.
- [x] Page links only to public GitHub source artifacts.
- [x] Workflow artifact path is limited to `public-track/`.
- [x] Publishing guide includes privacy and canonical-source rules.
- [x] GitHub Pages setup instructions are documented.
