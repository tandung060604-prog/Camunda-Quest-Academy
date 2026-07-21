# Known Issues

### ISSUE-001 â€” Boss challenge component is not seeded

- Status: Resolved in Milestone 9 on 2026-07-18.
- Impact: The documented 20% boss-challenge component currently contributes 0 points, so the maximum weighted final score is 80 and issued certificates are classified as `Completed`.
- Reproduction: Complete every currently seeded lesson, quiz, lab, final-assessment question, and capstone milestone with a perfect score, then inspect `GET /api/learners/{learner_id}/assessment`.
- Workaround: Complete every available requirement perfectly to reach the 80% eligibility threshold; the application does not invent or auto-credit missing boss results.
- Related plan: Milestone 9 â€” content completeness.
- Resolution: Three private-answer boss challenges now persist immutable backend-scored attempts, award 300 XP once each, and contribute their authoritative best-score average. A perfect learner can reach 100 and `Outstanding`.

### ISSUE-002 — Full curriculum prose is not yet translated

- Status: Resolved in Milestone 12 on 2026-07-18.
- Impact: Previously, the shared interface was Vietnamese-capable while 45
  lesson bodies, the original 81 quiz questions and feedback paths, and 15 lab briefs
  remained English.
- Reproduction: Before Milestone 12, select `VI` and open source-authored lesson,
  quiz, or lab content.
- Workaround: No longer required.
- Related plan: Milestone 12 — fully bilingual curriculum.
- Resolution: A validated `vi` locale pack now covers 12/12 modules, 45/45
  lessons, 12/12 quizzes with 120/120 question feedback paths, 15/15 labs, and
  15/15 glossary terms. Complete-pack validation rejects omissions, unknown IDs,
  and altered option IDs while canonical scoring remains unchanged.

### ISSUE-003 — No self-service password recovery

- Status: Open after Milestone 18.
- Impact: A learner who forgets a local password cannot reset it from the login
  page because the academy has no email service or cloud identity provider.
- Reproduction: Open `/login` and inspect the available local account actions.
- Workaround: From the repository root, activate `.venv` and run
  `python -m app.scripts.reset_password --username <name>`. The command prompts
  without terminal echo, preserves the linked profile, progress, and role, and
  stores only a new scrypt hash.
- Related plan: Milestone 18 — local accounts and instructor insights.
- Resolution: Not planned for the local-only milestone.

### ISSUE-004 — Pre-Milestone-18 profiles are not automatically claimable

- Status: Open after Milestone 18.
- Impact: Profiles created before local accounts existed have no username and
  cannot be selected from the login page. Their data remains visible to the
  local administrator as a `legacy` row and is not deleted.
- Reproduction: Open `/admin` after upgrading an existing `var/app.db` that
  already contained learner profiles.
- Workaround: Create a new account through `/onboarding`. An explicit legacy
  profile claiming workflow is deferred to the learner export/import milestone.
- Related plan: Milestone 18 — local accounts and instructor insights.
- Resolution: Deferred; automatic matching by display name or optional email
  would be ambiguous and could attach the wrong progress history.

## Template

### ISSUE-XXX — Title

- Status:
- Impact:
- Reproduction:
- Workaround:
- Related plan:
- Resolution:
