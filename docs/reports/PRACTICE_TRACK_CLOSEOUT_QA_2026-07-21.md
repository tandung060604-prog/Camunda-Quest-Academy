# Practice Track Closeout QA — 2026-07-21

## Result

PASS. The reopened acceptance gaps in the Practice Track, quiz expansion, lab
transition, and project-showcase plan are closed.

## Automated evidence

- Ruff: passed.
- MyPy: passed for 122 source files.
- Pytest: 78 passed; 18 HTTPX cookie-deprecation warnings remain non-blocking.
- Content validation: 120 quiz questions, 14 practice stages, and 10 OCR test
  cases passed.
- Smoke test: the complete local course, reviewed practice, assessment v2,
  certificate, and content-only showcase journey passed.
- Regression coverage now includes practice path containment, configured HTTPS
  showcase links, quiz category mix, and preservation of learner, quiz, lab,
  XP, and certificate history during additive migration.

## Browser evidence

| Check | Evidence | Result |
|---|---|---|
| Desktop | 1425×900 content viewport; three 283px cards; no horizontal overflow or console errors | PASS |
| Narrow viewport | 375×844 content viewport; 343px header, 311px shell/card; no horizontal overflow | PASS |
| Submission form | Day detail uses one-column layout; 265px form; one-column evidence fieldsets | PASS |
| Locale | VI → EN reload preserves `?locale=en`; overview, status, navigation, submission, and admin controls render in English | PASS |
| Keyboard | Skip link receives a solid visible focus outline; submission textarea retains native visible keyboard focus | PASS |
| Reduced motion | Nine loaded `prefers-reduced-motion` rules; Practice cards and progress transitions are explicitly disabled | PASS |

The narrow-viewport run initially exposed a header min-content overflow. The
mobile header now wraps its controls, the stylesheet uses a cache-busting
version, and the repeated browser measurement reports no overflow.
