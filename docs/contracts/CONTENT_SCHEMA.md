# Content Schema

## Module file

`module.yaml`

Required:

```yaml
id: module-00
slug: orientation
title: Orientation
order: 0
description: ""
unlock:
  type: always
total_xp: 0
lessons:
  - lessons/lesson-00-01.md
quizzes:
  - quizzes/quiz-00-01.json
labs:
  - labs/lab-00-01.md
```

All listed paths are relative to the module directory and must remain inside it.

## Lesson front matter

```yaml
id: lesson-00-01
module_id: module-00
slug: what-is-camunda
title: What is Camunda?
order: 1
estimated_minutes: 12
objectives:
  - Explain workflow orchestration.
prerequisites: []
xp_reward: 20
required: true
```

Lesson body headings:

```text
Story
Objectives
Concept
Everyday Example
Camunda Example
Knowledge Check
Challenge
Summary
```

## Quiz JSON

Required:

- id
- lesson_id
- title
- passing_score
- questions

Question:

- id
- type
- prompt
- options
- correct_answer
- explanation
- feedback
- difficulty

`feedback` contains private `misconception`, `conceptual_hint`, and
`similar_example` strings. The backend reveals these in stages on wrong
attempts; the full explanation and correct option are not exposed by the
public curriculum endpoint.

Options use stable IDs:

```json
{
  "id": "a",
  "text": "Option shown to the learner"
}
```

Correct answers remain server-side.

## Lab file

Required metadata:

- id
- lesson_id
- title
- estimated_minutes
- xp_reward
- required
- validation_profile

Lab body:

- Scenario
- Goal
- Starter state
- Steps
- Submission format
- Hints
- Completion criteria

Private validation profiles live outside public content responses.

## Manifest

`content/manifest.yaml` lists module directories in display order, the glossary
file, and optional local translation packs:

```yaml
version: 1
modules:
  - modules/module-00-orientation
glossary: glossary/terms.json
locales:
  vi:
    path: locales/vi.json
    complete: true
```

Locale keys use a two-letter language code, optionally followed by an uppercase
region. Locale paths are relative to the content root and must remain inside it.
`complete: true` means content validation requires an entry for every canonical
module, lesson, quiz, quiz question, lab, and glossary term.

## Locale pack JSON

The canonical English files own IDs, order, prerequisites, timing, XP, passing
scores, correct answers, and validation profiles. A locale pack contains only
presentation fields and is keyed by those canonical IDs:

```json
{
  "version": 1,
  "locale": "vi",
  "modules": {
    "module-00": {"title": "...", "description": "..."}
  },
  "lessons": {
    "lesson-00-01": {
      "title": "...",
      "objectives": ["..."],
      "markdown": "## Câu chuyện\n..."
    }
  },
  "quizzes": {
    "quiz-00-01": {
      "title": "...",
      "questions": {
        "question-00-01-01": {
          "prompt": "...",
          "options": {"a": "...", "b": "..."},
          "explanation": "...",
          "feedback": {
            "misconception": "...",
            "conceptual_hint": "...",
            "similar_example": "..."
          }
        }
      }
    }
  },
  "labs": {
    "lab-00-01": {"title": "...", "markdown": "## Bối cảnh\n..."}
  },
  "glossary": {
    "process-engine": {"term": "...", "definition": "..."}
  }
}
```

Translated option-key sets must match the canonical option IDs exactly. Unknown
IDs fail validation. Lesson and lab Markdown uses the same safe renderer as the
canonical content and must contain the required localized headings. Private
quiz explanations and staged feedback remain private in every locale.

## Supported Markdown subset

Lesson and lab bodies support headings, paragraphs, ordered and unordered lists,
bold text, emphasis, inline code, and fenced code blocks. Raw HTML is escaped.
