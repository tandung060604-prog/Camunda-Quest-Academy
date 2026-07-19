# ADR-0003: Bilingual academic cultivation experience

- Status: Accepted
- Date: 2026-07-18

## Context

The academy needs a Vietnamese version, an English option, a more academic
visual identity, animated BPMN studies, optional sound, and an XP progression
metaphor inspired by cultivation fiction. These features cross the shared web
shell, gamification projection, accessibility behavior, and learner-facing
content, while the application must remain Python-only and local-first.

## Decision

- Render Vietnamese-first server HTML and use a small vanilla JavaScript layer
  to switch annotated presentation copy between Vietnamese and English.
- Persist locale and sound preferences only in browser local storage.
- Keep all scores, XP awards, unlock rules, and learning records authoritative
  on the backend and independent of locale.
- Project six cultivation realms from the existing XP thresholds; do not add a
  separate currency, random outcome, paid acceleration, punishment, or loss.
- Use inline SVG and CSS for BPMN motion and decorative effects.
- Keep the generated ink-wash landscape as a compressed project-local static
  asset; use HTML/SVG/CSS for bagua, mist, crane, and river motion so the scene
  remains responsive and reduced-motion aware.
- Synthesize short interface tones plus a restrained river, wind, drone, and
  meditation-bell ambience with Web Audio only after explicit opt-in.
- Vendor the Vietnamese-native Playwrite VN variable font under SIL OFL 1.1 for
  calligraphic display text, while retaining readable local serif fallbacks.
- Honor `prefers-reduced-motion` and expose live-region feedback for an actual
  backend-confirmed level increase.

## Alternatives considered

### Store translated learning state in SQLite

Rejected because locale is a presentation preference and must not duplicate or
mutate scores, progress, submissions, or technical identifiers.

### Add a frontend framework or audio library

Rejected because the interactions are bounded, existing vanilla JavaScript is
sufficient, and a build pipeline would violate the local runtime constraints.

### Make cultivation a separate game economy

Rejected because it would create a second progression authority and could
encourage manipulative reward mechanics unrelated to learning achievement.

## Consequences

Positive:

- Vietnamese learners receive a local-first interface while English remains
  available instantly;
- BPMN motion and cultivation feedback reinforce progress without controlling
  it;
- no dependency or runtime is added;
- no audio CDN, media file, or font CDN is required at runtime;
- accessibility settings and sound consent remain explicit.

Tradeoffs:

- presentation dictionaries require manual updates when new shared UI appears;
- canonical Camunda 7 terms remain bilingual in places where translation alone
  could obscure the platform vocabulary;
- browser-local preferences do not roam between browsers or machines.
