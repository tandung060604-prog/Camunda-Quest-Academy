# Data Model

## Tables

### learner_profiles

- `id`: UUID string primary key
- `display_name`: required, trimmed, 1–80 characters
- `email`: nullable normalized string, maximum 254 characters
- `avatar`: required supported local avatar slug
- `created_at`: UTC timestamp
- `updated_at`: UTC timestamp

### auth_accounts

- `id`: UUID string primary key
- `learner_id`: unique foreign key to `learner_profiles`, cascade delete
- `username`: required normalized lowercase string, unique, 3–40 characters
- `password_hash`: salted standard-library scrypt encoding; never plaintext
- `role`: `learner` or `admin`
- `created_at`: UTC timestamp
- `updated_at`: UTC timestamp
- `last_login_at`: nullable UTC timestamp

An account is linked one-to-one with its learner profile. Historical profiles
created before local login may remain temporarily unbound and appear as legacy
rows in the administrator dashboard. New web onboarding creates the profile,
initial learner statistics, creation activity, and account in one transaction.

### lesson_progress

- `id`: integer primary key
- `learner_id`: foreign key to `learner_profiles`, cascade delete
- `lesson_id`: content identifier
- `status`: `not_started`, `in_progress`, or `completed`
- `percent`: integer from 0 to 100
- `completed_at`: nullable UTC timestamp
- `best_score`: nullable integer from 0 to 100

### quiz_attempts

- `id`: integer primary key
- `learner_id`: foreign key to `learner_profiles`, cascade delete
- `quiz_id`: content identifier
- `attempt_number`: positive sequence per learner and quiz
- `score`: integer from 0 to 100
- `passed`: backend-calculated boolean
- `answer_payload`: submitted option IDs serialized as JSON text
- `feedback_payload`: staged feedback snapshot serialized as JSON text
- `xp_awarded`: new XP awarded by this attempt, never cumulative XP
- `started_at`: UTC timestamp
- `completed_at`: UTC timestamp

The `(learner_id, quiz_id, attempt_number)` tuple is unique. Attempt rows are
immutable history; `lesson_progress.best_score` is maintained separately.

### lab_attempts

- `id`: integer primary key
- `learner_id`: foreign key to `learner_profiles`, cascade delete
- `lab_id`: content identifier
- `attempt_number`: positive sequence per learner and lab
- `submission_payload`: submitted object serialized as JSON text
- `validation_result`: code-owned check results serialized as JSON text
- `hints_used`: number of staged hints previously opened for this lab
- `passed`: backend-calculated boolean
- `xp_awarded`: new XP awarded by this attempt
- `completed_at`: UTC timestamp

The `(learner_id, lab_id, attempt_number)` tuple is unique.

### lab_hint_usage

- `id`: integer primary key
- `learner_id`: foreign key to `learner_profiles`, cascade delete
- `lab_id`: content identifier
- `hint_number`: integer from 1 to 4
- `created_at`: UTC timestamp

The `(learner_id, lab_id, hint_number)` tuple is unique. Once any hint is
opened for a lab, that learner is no longer eligible for its no-hint bonus.

### practice_day_progress

- `id`: integer primary key
- `learner_id`: foreign key to `learner_profiles`, cascade delete
- `track_id`: stable practice-track content identifier
- `day_id`: stable practice-day content identifier
- `status`: `submitted`, `changes_requested`, or `passed`
- `score`: nullable reviewer-owned integer from 0 to 100
- `submission_payload`: bounded summary and evidence references serialized as JSON text
- `review_feedback`: nullable bounded reviewer feedback
- `reviewed_by`: nullable foreign key to the reviewing administrator account
- `submitted_at`: latest submission UTC timestamp
- `reviewed_at`: nullable latest review UTC timestamp
- `passed_at`: nullable first successful-review UTC timestamp; never cleared
- `updated_at`: UTC timestamp

The `(learner_id, track_id, day_id)` tuple is unique. Learners may submit and
resubmit, but only an authenticated administrator can set the score and review
status. A passed day creates one idempotent XP award; passing all 14 days creates
one separate track-completion award. Evidence is stored as references only;
binary proof and arbitrary filesystem paths are not accepted.

### xp_awards

- `id`: integer primary key
- `learner_id`: foreign key to `learner_profiles`, cascade delete
- `source_type`: stable source category such as `quiz` or `lab`
- `source_id`: quiz or lab content identifier
- `award_key`: source-local achievement key
- `amount`: positive integer
- `created_at`: UTC timestamp

The `(learner_id, source_type, source_id, award_key)` tuple is unique and is
the idempotency boundary for backend-authoritative XP.

### learner_stats

- `learner_id`: primary and foreign key to `learner_profiles`, cascade delete
- `total_xp`: non-negative integer
- `current_level`: positive integer
- `streak_count`: non-negative integer
- `last_meaningful_activity_date`: nullable local learning date

### badges

- `id`: UUID string primary key
- `slug`: unique badge slug
- `title`
- `description`
- `icon`: local asset identifier
- `unlock_rule`: server-side rule definition

### learner_badges

- `learner_id`: foreign key to `learner_profiles`, cascade delete
- `badge_id`: foreign key to `badges`, cascade delete
- `unlocked_at`: UTC timestamp

The `(learner_id, badge_id)` pair is the composite primary key.

### capstone_progress

- `id`: integer primary key
- `learner_id`: foreign key to `learner_profiles`, cascade delete
- `milestone`: one of the eight stable capstone milestone IDs
- `status`: `submitted` or `passed`
- `score`: deterministic current rubric score
- `max_score`: milestone rubric maximum
- `submission_payload`: normalized bounded submission serialized as JSON text
- `feedback`: weighted rubric-check snapshot serialized as JSON text
- `passed_at`: first time mandatory checks passed; never cleared or duplicated
- `updated_at`: UTC timestamp

The `(learner_id, milestone)` tuple is unique. Resubmission updates the current
normalized result rather than creating scoring ambiguity. Overall completion is
derived from eight current rows, mandatory checks, and an 80/100 threshold;
the unique capstone XP award records the one-time completion achievement.

### final_assessment_attempts

- `id`: integer primary key
- `learner_id`: foreign key to `learner_profiles`, cascade delete
- `attempt_number`: positive sequence per learner
- `score`: backend-calculated integer from 0 to 100
- `passed`: backend-calculated boolean using the 80% threshold
- `answer_payload`: submitted option IDs serialized as JSON text
- `feedback_payload`: immutable scored feedback snapshot serialized as JSON text
- `completed_at`: UTC timestamp

The `(learner_id, attempt_number)` tuple is unique. Correct answers are private
until a complete submission is scored; best score is derived from immutable
attempt rows.

### boss_challenge_attempts

- `id`: integer primary key
- `learner_id`: foreign key to `learner_profiles`, cascade delete
- `challenge_id`: stable code-owned boss challenge ID
- `attempt_number`: positive sequence per learner and challenge
- `score`, `passed`: backend-calculated result
- `answer_payload`, `feedback_payload`: immutable JSON snapshots
- `xp_awarded`: newly awarded XP for this attempt
- `completed_at`: UTC timestamp

The `(learner_id, challenge_id, attempt_number)` tuple is unique. Each passed
challenge awards 300 XP once through the existing unique XP ledger.

### certificates

- `id`: UUID string primary key
- `certificate_code`: unique public local verification code
- `learner_id`: foreign key to `learner_profiles`, restrict delete
- `learner_name`: immutable display-name snapshot at issue time
- `course_name`: immutable course-name snapshot
- `completion_date`: local course-completion date
- `final_score`: weighted integer score from 0 to 100
- `classification`: score-derived completion classification
- `skills_json`: earned skill labels serialized as JSON text
- `project_name`: completed capstone project name
- `assessment_policy_version`: immutable assessment policy used for issuance
- `issued_at`: UTC timestamp
- `verification_hash`: SHA-256 HMAC of canonical certificate fields
- `status`: `valid` or `revoked`
- `pdf_path`: contained path to the generated local PDF

Certificate issuance is idempotent per learner. The configured HMAC secret is
never persisted, and verification recalculates the digest from stored canonical
fields. Revocation is an explicit status change and does not overwrite history.

### activity_events

- `id`: integer primary key
- `learner_id`: foreign key to `learner_profiles`, cascade delete
- `event_type`: stable event name
- `payload_json`: JSON serialized as text
- `created_at`: UTC timestamp

## Derived gamification projections

- Level is selected from configured XP thresholds and cached in `learner_stats.current_level`.
- Daily quests are derived for the UTC+7 learning date from attempts, XP awards, practice submissions, and meaningful activity events; no quest-progress table is required.
- Module completion requires every required lesson completed and every linked quiz passed. Labs remain available as optional practice and historical records.
- Practice-track completion and score are derived from all 14 current reviewed day rows; the track is an assessment gate independent from module unlocking.
- Module unlock state is calculated server-side from the prerequisite module's completion state.
- Badge definitions are idempotently seeded; earned state remains in `learner_badges`.
- Cultivation realm is derived from ordered `cultivation_breakthrough` activity
  events. The next realm requires its configured XP threshold and authoritative
  module mastery; the event contains only the confirmed realm number and does
  not award XP.

## Constraints

- Unique learner and lesson progress row.
- Unique normalized account username and unique account-to-learner link.
- Unique learner and badge row.
- Unique attempt number per learner and assessment.
- Unique staged lab hint per learner and lab.
- Unique practice day per learner, track, and day ID.
- Unique capstone milestone per learner.
- Unique final-assessment attempt number per learner.
- Unique boss-challenge attempt number per learner and challenge.
- Unique XP award source key per learner.
- Unique certificate code.
- Certificate status uses a constrained enum representation.
- Scores range from 0 to 100.
- XP cannot be negative.
- SQLite foreign-key enforcement is enabled on every application connection.
- Creating a learner profile, initial stats, and its creation activity is atomic.
