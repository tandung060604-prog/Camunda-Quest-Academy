"""Page, accessibility-baseline, and broken-route smoke checks."""

from pathlib import Path

from fastapi import FastAPI

from tests.test_assessments import create_learner, request


def test_core_pages_render_semantic_shell_and_broken_routes_stay_404(
    test_app: FastAPI,
) -> None:
    learner_id = create_learner(test_app, "Quality Learner")
    paths = (
        "/",
        "/onboarding",
        f"/learners/{learner_id}/dashboard",
        f"/map?learner_id={learner_id}",
        "/lessons/camunda-7-orientation",
        f"/learners/{learner_id}/quizzes/quiz-00-01",
        f"/learners/{learner_id}/labs/lab-00-01",
        f"/learners/{learner_id}/capstone",
        f"/learners/{learner_id}/boss-challenges",
        f"/learners/{learner_id}/assessment",
        "/certificates/MISSING/verify",
        "/playground",
    )
    for path in paths:
        response = request(test_app, "GET", path)
        assert response.status_code == 200, path
        assert "<title>" in response.text, path
        assert '<main id="main-content">' in response.text, path
        assert 'aria-live="polite"' in response.text, path
        assert "onclick=" not in response.text.lower(), path

    missing_page = request(test_app, "GET", "/this-route-does-not-exist")
    missing_api = request(test_app, "GET", "/api/modules/not-a-real-module")
    assert missing_page.status_code == 404
    assert missing_api.status_code == 404


def test_styles_preserve_keyboard_focus_and_reduced_motion() -> None:
    css = (
        Path(__file__).parents[1] / "app" / "web" / "static" / "css" / "styles.css"
    ).read_text(encoding="utf-8")
    assert ":focus-visible" in css
    assert "prefers-reduced-motion: reduce" in css
    assert "token-study" in css
    assert "ascension-reveal" in css
    assert "crane-crossing" in css
    assert "river-glide" in css
    assert "bagua-turn" in css
    assert "vista-water" in css
    assert "ambient-note" in css
    assert "@font-face" in css
    assert '"Playwrite VN"' in css
    assert "PlaywriteVN-Variable.ttf" in css
    assert '"Noto Serif SC"' in css
    assert '"Segoe Print"' not in css
    assert "--display-typeface" in css
    assert '"Palatino Linotype"' in css
    assert "--body-typeface" in css
    assert ".hero-copy h1 { line-height: 1.08; text-wrap: pretty; }" in css


def test_home_exposes_bilingual_academic_bpmn_and_opt_in_sound(
    test_app: FastAPI,
) -> None:
    home = request(test_app, "GET", "/")
    assert home.status_code == 200
    assert 'data-locale-choice="vi"' in home.text
    assert 'data-locale-choice="en"' in home.text
    assert 'data-sound-toggle aria-pressed="false"' in home.text
    assert 'class="hero-bpmn"' in home.text
    assert 'class="flow-token"' in home.text
    assert 'class="bagua-emblem"' in home.text
    assert 'class="cultivation-vista"' in home.text
    assert 'class="cultivation-tools"' in home.text
    assert 'class="crane-flight"' in home.text
    assert "/static/js/experience.js" in home.text
    assert "Thiền âm: Tịch" in home.text
    landscape = request(test_app, "GET", "/static/images/cultivation-landscape.webp")
    assert landscape.status_code == 200
    assert landscape.headers["content-type"] == "image/webp"
    calligraphy_font = request(
        test_app,
        "GET",
        "/static/fonts/playwrite-vn/PlaywriteVN-Variable.ttf",
    )
    assert calligraphy_font.status_code == 200
    assert calligraphy_font.headers["content-type"] == "font/ttf"


def test_experience_audio_is_generated_locally_after_opt_in() -> None:
    javascript = (
        Path(__file__).parents[1] / "app" / "web" / "static" / "js" / "experience.js"
    ).read_text(encoding="utf-8")
    assert "function startAmbience()" in javascript
    assert "createBufferSource" in javascript
    assert "AudioContext" in javascript
    assert "autoplay" not in javascript.lower()
    assert "ambienceLevel" in javascript
    assert "effectsLevel" in javascript
    assert "ZEN_FLUTE_PHRASES" in javascript
    assert "function playOriginalZenPhrase()" in javascript
    assert "function ambientTone(" in javascript
    assert 'addEventListener("cqa:simulation-step"' in javascript
    assert 'state === "incident"' in javascript


def test_experience_settings_offer_separate_levels_and_low_effects(
    test_app: FastAPI,
) -> None:
    page = request(test_app, "GET", "/")
    assert page.status_code == 200
    assert "data-ambience-level" in page.text
    assert "data-effects-level" in page.text
    assert "data-low-effects-toggle" in page.text
    assert "Thiền âm nguyên bản được tổng hợp cục bộ" in page.text

    root = Path(__file__).parents[1]
    javascript = (root / "app" / "web" / "static" / "js" / "experience.js").read_text(
        encoding="utf-8"
    )
    simulator = (root / "app" / "web" / "static" / "js" / "simulator.js").read_text(
        encoding="utf-8"
    )
    css = (root / "app" / "web" / "static" / "css" / "styles.css").read_text(
        encoding="utf-8"
    )
    assert 'const lowEffectsKey = "cqa-low-effects"' in javascript
    assert "function applyExperienceSettings" in javascript
    assert "document.body.dataset.lowEffects = String(lowEffects)" in javascript
    assert 'document.body.dataset.lowEffects === "true"' in simulator
    assert 'body[data-low-effects="true"]' in css


def test_bpmn_workshop_uses_accessible_native_controls() -> None:
    root = Path(__file__).parents[1]
    template = (root / "app" / "web" / "templates" / "playground.html").read_text(
        encoding="utf-8"
    )
    javascript = (root / "app" / "web" / "static" / "js" / "simulator.js").read_text(
        encoding="utf-8"
    )
    assert 'aria-labelledby="bpmn-workshop-title"' in template
    assert "data-workshop-flow-form" in template
    assert 'aria-live="polite"' in template
    assert "onclick=" not in template.lower()
    assert "function validateWorkshop()" in javascript
    assert 'fetch("/api/simulation/bpmn/workshop/validate"' in javascript
    assert 'addEventListener("cqa:locale-change"' in javascript


def test_workflow_stage_has_keyboard_and_reduced_motion_controls() -> None:
    root = Path(__file__).parents[1]
    template = (root / "app" / "web" / "templates" / "playground.html").read_text(
        encoding="utf-8"
    )
    javascript = (root / "app" / "web" / "static" / "js" / "simulator.js").read_text(
        encoding="utf-8"
    )
    css = (root / "app" / "web" / "static" / "css" / "styles.css").read_text(
        encoding="utf-8"
    )
    assert "data-workflow-viewport" in template
    assert 'role="group" aria-label="Token playback"' in template
    assert 'event.key === "ArrowRight"' in javascript
    assert 'event.key === "ArrowLeft"' in javascript
    assert 'matchMedia("(prefers-reduced-motion: reduce)")' in javascript
    assert "function prepareWorkflowStage(body)" in javascript
    assert ".workflow-token-step.is-active" in css


def test_lesson_scroll_progressively_builds_semantic_study_plates() -> None:
    root = Path(__file__).parents[1]
    template = (root / "app" / "web" / "templates" / "lesson.html").read_text(
        encoding="utf-8"
    )
    javascript = (root / "app" / "web" / "static" / "js" / "experience.js").read_text(
        encoding="utf-8"
    )
    css = (root / "app" / "web" / "static" / "css" / "styles.css").read_text(
        encoding="utf-8"
    )
    assert "data-lesson-content" in template
    assert "<nav aria-label=" in template
    assert "function setupLessonReader()" in javascript
    assert "IntersectionObserver" in javascript
    assert 'section.setAttribute("aria-labelledby", child.id)' in javascript
    assert ".study-knowledge-check" in css
    assert ".study-challenge" in css


def test_shared_shell_offers_accessible_bilingual_spotlight_tour(
    test_app: FastAPI,
) -> None:
    page = request(test_app, "GET", "/onboarding")
    assert page.status_code == 200
    assert "data-tour-start" in page.text
    assert "data-guided-tour" in page.text
    assert "data-tour-spotlight" in page.text
    assert "data-tour-pointer" in page.text
    assert 'role="dialog"' in page.text
    assert 'aria-modal="true"' in page.text
    assert "data-tour-back" in page.text
    assert "data-tour-next" in page.text
    assert "data-tour-skip" in page.text

    root = Path(__file__).parents[1]
    javascript = (root / "app" / "web" / "static" / "js" / "experience.js").read_text(
        encoding="utf-8"
    )
    css = (root / "app" / "web" / "static" / "css" / "styles.css").read_text(
        encoding="utf-8"
    )
    assert 'const guidedTourKey = "cqa-guided-tour-completed-v1"' in javascript
    assert "function startGuidedTour()" in javascript
    assert 'document.addEventListener("keydown"' in javascript
    assert 'document.addEventListener("cqa:locale-change"' in javascript
    assert "scrollIntoView" in javascript
    assert ".tour-spotlight" in css
    assert "9999px" in css
    assert ".tour-pointer" in css
    assert 'body[data-low-effects="true"] .tour-pointer' in css


def test_shared_shell_adds_academy_quotes_and_accessibility_safe_brush_cursor(
    test_app: FastAPI,
) -> None:
    page = request(test_app, "GET", "/")
    assert page.status_code == 200
    assert "data-dao-wisdom" in page.text
    assert "data-dao-quote" in page.text
    assert "data-dao-next" in page.text
    assert "Đạo ngôn Học viện" in page.text
    assert "data-scholar-cursor" in page.text

    root = Path(__file__).parents[1]
    javascript = (root / "app" / "web" / "static" / "js" / "experience.js").read_text(
        encoding="utf-8"
    )
    css = (root / "app" / "web" / "static" / "css" / "styles.css").read_text(
        encoding="utf-8"
    )
    assert "const DAO_QUOTES" in javascript
    assert "function renderDaoQuote()" in javascript
    assert "function applyScholarCursorMode()" in javascript
    assert '(hover: hover) and (pointer: fine)' in javascript
    assert ".scholar-cursor-brush" in css
    assert '@media (hover: hover) and (pointer: fine)' in css
    assert 'body[data-low-effects="true"]' in css


def test_dashboard_uses_wide_ink_hover_and_progressive_scroll_reveal(
    test_app: FastAPI,
) -> None:
    learner_id = create_learner(test_app, "Immersive Dashboard Learner")
    page = request(test_app, "GET", f"/learners/{learner_id}/dashboard")
    assert page.status_code == 200
    assert 'class="dashboard-page"' in page.text
    assert page.text.count("data-sanctuary-reveal") >= 8
    assert page.text.count("data-ink-interactive") >= 20
    assert "data-hover-sound" in page.text

    root = Path(__file__).parents[1]
    javascript = (root / "app" / "web" / "static" / "js" / "experience.js").read_text(
        encoding="utf-8"
    )
    css = (root / "app" / "web" / "static" / "css" / "styles.css").read_text(
        encoding="utf-8"
    )
    assert "function setupSanctuaryExperience()" in javascript
    assert "SANCTUARY_HOVER_TONES" in javascript
    assert 'dashboard.classList.add("has-reveal-motion")' in javascript
    assert 'if (!soundEnabled || effectsLevel <= 0) return;' in javascript
    assert "body.dashboard-page main" in css
    assert ".ink-wash-layer" in css
    assert ".sanctuary-dashboard.has-reveal-motion" in css
    assert 'body[data-low-effects="true"] .ink-wash-layer' in css
