# Frontend Architecture

## Technology

- Jinja2
- HTML
- CSS
- Vanilla JavaScript
- Inline SVG where useful

No JavaScript package manager or build step.

## Page structure

- Base layout
- Navigation
- Login, logout, registration, and profile editing
- Main content
- Accessible status region
- Footer disclaimer

## JavaScript modules

Use small browser modules under:

```text
app/web/static/js/
├── experience.js
└── simulator.js
```

`experience.js` is a bounded progressive-enhancement module for the shared
shell: locale copy, generated opt-in interface tones and ambience, and
cultivation presentation. It also owns the shared guided academy tour: the
tour discovers route-relevant server-rendered landmarks, dims the remaining
page, positions a focus frame and animated pointer, and stores only a
device-local dismissed/completed flag. The same module rotates bilingual,
academy-authored Đạo ngôn, enhances fine-pointer devices with a decorative
brush cursor, locates the current server-confirmed learning region, and
progressively reveals learner-sanctuary regions. Dashboard hover tones reuse
the explicit sound opt-in and effects level; they are throttled presentation
cues and never communicate hidden learning state.
`simulator.js` remains page-specific and owns the local simulation forms plus
the accessible BPMN blueprint workshop. The workshop keeps draft state in the
page, uses native form controls for node and Sequence Flow editing, and sends
the bounded model to the backend for every authoritative validation result.
The fixed Smart Lab workflow trace is rendered as a horizontally navigable BPMN
stage with step, play, pause, replay, arrow-key controls, and localized wait,
gateway, end, and incident explanations. The browser only advances through the
ordered trace already returned by the backend.
Backend scoring, XP, unlocks, and validation never move into browser code.

## Locale presentation

- Jinja2 renders usable Vietnamese-first content before JavaScript runs.
- A `VI`/`EN` control replaces only annotated presentation copy.
- The selected locale is stored in browser local storage, not in learner data.
- Source-authored lesson, quiz, lab, and map pages include `?locale=vi|en` and
  reload on locale changes so the server renders the validated content pack.
- Locale reloads preserve learner IDs and unrelated query parameters.
- Technical identifiers, submissions, scores, and API payloads are never
  translated or rewritten by the locale layer.
- Vietnamese copy may retain canonical Camunda 7 terms such as User Task,
  External Task, incident, and deployment when that improves learning clarity.
- The canonical curriculum owns all IDs, scoring, prerequisites, and XP;
  translated packs own presentation text only.
- Lesson HTML remains fully readable before JavaScript. Progressive enhancement
  groups its validated headings into semantic study plates, builds a linked
  table of contents, tracks the active section, and displays device-local
  reading position without marking backend completion.

## Interaction principles

- Server rendering provides initial usable content.
- Signed-in navigation retains the learner identity across the map, lesson,
  quiz, lab, practice, project-showcase, and dashboard routes.
- Every learner-aware region exposes a server-rendered checklist of required
  lessons and linked quizzes plus the next incomplete action. Labs remain
  visible as optional exercises and do not gate module completion.
- The 14-day practice track is an independent reviewed journey with
  server-rendered status, evidence references, and prerequisite guidance.
- The OCR capstone page is a content-only project showcase. It must not upload
  identity images, run OCR, or call an external project from the Academy.
- A mastered region links directly to the next newly available region.
- The administrator dashboard renders aggregate statistics, a horizontally
  scrollable leaderboard table, and recent activity without client-side score
  calculation.
- JavaScript enhances quiz, simulator, and progress behavior.
- Native buttons and form controls.
- A bilingual guided tour appears once per device and remains replayable from
  the shared header. It uses a modal dialog, keyboard focus trapping, Escape
  and arrow-key controls, inert background regions, and route-aware targets.
- Tour motion and smooth scrolling stop under operating-system reduced motion
  or the persisted low-effects setting.
- A decorative brush pointer is enabled only on fine-pointer devices; text
  inputs keep their native cursor, touch remains unchanged, and low-effects
  mode restores the native pointer everywhere.
- Academy-authored bilingual reflections are clearly labeled as Camunda Quest
  copy rather than attributed to historical Taoist sources.
- BPMN Workshop editing remains operable without drag-and-drop through add,
  reorder, remove, and connection controls.
- Visible keyboard focus.
- No essential hover-only controls.
- Respect `prefers-reduced-motion`.
- Audio disabled by default.
- Ambience and semantic action effects have separate persisted device-local
  levels; both remain silent until the learner explicitly enables sound.
- River, wind, low-drone, temple bell, and sparse original pentatonic-flute
  ambience is synthesized with Web Audio only after explicit opt-in; there are
  no autoplaying, streamed, downloaded, or copied media files.
- A persisted opt-in is restored only after the learner's next browser gesture,
  in accordance with browser autoplay policies.
- Local semantic cues distinguish ordinary interaction, token waiting, incident,
  End Event, and breakthrough states without replacing visible feedback.
- A persisted low-effects control supplements operating-system reduced motion,
  removes expensive decoration, and prevents timed token playback.
- Dashboard scroll reveals are progressive enhancement: server-rendered blocks
  remain visible without JavaScript, reveal once on entry, and become
  immediately visible under reduced motion or low-effects mode.
- Dashboard ink-wash hover responds to pointer and keyboard focus, preserves
  text contrast, and remains silent until sound has been explicitly enabled.
- Error messages use an `aria-live` region.

## Visual direction

Academic process academy with a restrained cultivation metaphor:

- scholarly typography and manuscript-like BPMN study plates;
- lesson covers and reading bodies modeled as restrained scrolls with sticky
  academic navigation and distinct concept, example, check, challenge, and
  summary plates;
- project-local Playwrite VN (SIL OFL 1.1) for restrained calligraphic accents,
  with native Vietnamese Latin coverage and Unicode-complete serif fallbacks;
- primary headings use a compact scholarly serif stack, body copy uses a
  Vietnamese-safe system sans stack, and handwritten styling remains
  decorative so long Vietnamese titles keep a balanced reading rhythm;
- jade, ink, and gold visual tokens;
- a project-local WebP ink-wash landscape with mountains, river, cranes,
  pavilion, meditation figure, and scholarly tools;
- a learner sanctuary dashboard that reuses the local landscape and presents
  cultivation, study rhythm, scholarly seals, and badge-derived artifacts as a
  coherent wide bento study space on large displays while retaining a linear
  mobile reading order;
- code-native bagua, mist, crane-flight, and water-motion layers that remain
  decorative and accept the global reduced-motion override;
- workflow nodes, curriculum regions, quests, levels, and XP;
- XP-derived cultivation realms without random rewards or loss mechanics;
- an accessible twelve-region mountain path whose seals, progress, adaptive
  action, and breakthrough gate come from backend-authoritative learning state;
- an original xianxia adventure-atlas treatment with a journey HUD, overall
  exploration projection, current-position beacon, serpentine region route,
  map legend, and locate action; it does not copy third-party game assets;
- academic XP rank and competency-gated cultivation realm remain visibly
  distinct so XP alone never implies mastery;
- restrained animation that stops under `prefers-reduced-motion`;
- responsive layouts that remain usable in narrow local-app windows.

Do not copy Camunda brand assets or imply official affiliation.
