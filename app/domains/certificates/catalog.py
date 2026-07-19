"""Private ten-question Camunda 7 final assessment catalog."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AssessmentOption:
    id: str
    text: str


@dataclass(frozen=True, slots=True)
class AssessmentQuestion:
    id: str
    prompt: str
    options: tuple[AssessmentOption, ...]
    correct_answer: str
    explanation: str


def _options(a: str, b: str, c: str) -> tuple[AssessmentOption, ...]:
    return (
        AssessmentOption("a", a),
        AssessmentOption("b", b),
        AssessmentOption("c", c),
    )


QUESTIONS = (
    AssessmentQuestion(
        "final-01",
        "Which flow crosses a BPMN participant boundary?",
        _options("Sequence flow", "Message flow", "Default flow"),
        "b",
        "Message flow connects separate participants; sequence flow remains inside a participant.",
    ),
    AssessmentQuestion(
        "final-02",
        "Which gateway selects exactly one condition path?",
        _options("Parallel gateway", "Exclusive gateway", "Complex event"),
        "b",
        "An exclusive gateway selects one outgoing path whose condition succeeds.",
    ),
    AssessmentQuestion(
        "final-03",
        "Where does a Camunda 7 user task normally wait for human completion?",
        _options("Cockpit only", "Tasklist or a task API client", "The Job Executor"),
        "b",
        "User tasks are human work exposed through Tasklist or task APIs.",
    ),
    AssessmentQuestion(
        "final-04",
        "What begins an external-task worker cycle?",
        _options(
            "Java Delegate compilation",
            "Message correlation",
            "Fetch and lock by topic",
        ),
        "c",
        "An external worker fetches and locks available tasks for configured topics.",
    ),
    AssessmentQuestion(
        "final-05",
        "Which language pairing matches this course's Camunda 7 scope?",
        _options(
            "FEEL for every BPMN delegate",
            "Unified EL/JUEL-style BPMN conditions and FEEL in DMN",
            "Python eval for both",
        ),
        "b",
        "Camunda 7 BPMN commonly uses Unified EL/JUEL while DMN uses FEEL.",
    ),
    AssessmentQuestion(
        "final-06",
        "What makes message correlation reproducible?",
        _options(
            "Diagram color",
            "Explicit message name plus business key or correlation variables",
            "A random task ID",
        ),
        "b",
        "Correlation needs stable message and instance-identifying data.",
    ),
    AssessmentQuestion(
        "final-07",
        "When can a failed asynchronous job create an incident?",
        _options(
            "After every business rejection",
            "When retries are exhausted",
            "Whenever a user task is claimed",
        ),
        "b",
        "Exhausted technical retries can create an incident for operator investigation.",
    ),
    AssessmentQuestion(
        "final-08",
        "How should an expected policy rejection usually be modeled?",
        _options(
            "As database corruption",
            "As a business path or BPMN error",
            "As a fake engine outage",
        ),
        "b",
        "Expected business outcomes belong in the process model rather than technical-incident handling.",
    ),
    AssessmentQuestion(
        "final-09",
        "What does this academy's token animation prove?",
        _options(
            "A BPMN deployment succeeded",
            "Tasklist is connected",
            "Only that local Simulation Mode ran",
        ),
        "c",
        "The local simulator never claims a Camunda engine connection or process instance.",
    ),
    AssessmentQuestion(
        "final-10",
        "Why should an external-task worker be idempotent?",
        _options(
            "To make labels shorter",
            "The same work may be delivered or retried again",
            "To disable business keys",
        ),
        "b",
        "Retries and delivery uncertainty mean repeated work must not duplicate side effects.",
    ),
)

QUESTIONS_BY_ID = {question.id: question for question in QUESTIONS}

BOSS_CHALLENGES = {
    "boss-routing": (
        AssessmentQuestion(
            "boss-routing-01",
            "An XOR split feeds an AND join. What is the main risk?",
            _options(
                "Duplicate deployment",
                "Deadlock because inactive branches never arrive",
                "Message correlation",
            ),
            "b",
            "The parallel join can wait for tokens the exclusive split never created.",
        ),
        AssessmentQuestion(
            "boss-routing-02",
            "A vendor response races an SLA timer. Which gateway fits?",
            _options("Parallel", "Event-based", "Inclusive"),
            "b",
            "An event-based gateway selects the first event that occurs.",
        ),
        AssessmentQuestion(
            "boss-routing-03",
            "Which flow crosses into the vendor pool?",
            _options("Message flow", "Sequence flow", "Default flow"),
            "a",
            "Separate participants communicate with message flow.",
        ),
        AssessmentQuestion(
            "boss-routing-04",
            "Several independent checks may apply. Which split fits?",
            _options("Exclusive", "Inclusive", "Event-based"),
            "b",
            "Inclusive routing can activate several condition paths.",
        ),
        AssessmentQuestion(
            "boss-routing-05",
            "What protects an XOR decision with no matching condition?",
            _options("A default sequence flow", "A Java object variable", "A new pool"),
            "a",
            "A modeled default makes unmatched data behavior explicit.",
        ),
    ),
    "boss-automation": (
        AssessmentQuestion(
            "boss-automation-01",
            "What starts an external worker lifecycle?",
            _options("Claim user task", "Fetch and lock by topic", "Deploy DMN"),
            "b",
            "Workers fetch and lock external tasks by topic.",
        ),
        AssessmentQuestion(
            "boss-automation-02",
            "Database unavailable should be reported as what?",
            _options(
                "Technical failure with retries",
                "Successful completion",
                "Business approval",
            ),
            "a",
            "Infrastructure outage is a technical failure.",
        ),
        AssessmentQuestion(
            "boss-automation-03",
            "Why use an idempotency key?",
            _options(
                "To color a lane",
                "To prevent duplicate side effects on redelivery",
                "To remove locks",
            ),
            "b",
            "Retries and lock expiry can repeat delivery.",
        ),
        AssessmentQuestion(
            "boss-automation-04",
            "Which expression belongs in a DMN unary test?",
            _options("${amount > 1000}", "> 1000", "python: amount"),
            "b",
            "DMN input entries use FEEL unary-test syntax.",
        ),
        AssessmentQuestion(
            "boss-automation-05",
            "Where should authoritative form validation run?",
            _options(
                "Only CSS", "Trusted API or process boundary", "Only browser JavaScript"
            ),
            "b",
            "Trusted validation cannot rely solely on the browser.",
        ),
    ),
    "boss-operations": (
        AssessmentQuestion(
            "boss-operations-01",
            "What can exhausted technical retries create?",
            _options("Incident", "Candidate group", "Message name"),
            "a",
            "Incidents surface technical execution that cannot proceed.",
        ),
        AssessmentQuestion(
            "boss-operations-02",
            "What remains true after deploying process version 2?",
            _options(
                "Running v1 instances migrate automatically",
                "Running v1 instances normally remain on v1",
                "Version 1 is deleted",
            ),
            "b",
            "Deployment versioning does not automatically migrate running instances.",
        ),
        AssessmentQuestion(
            "boss-operations-03",
            "Which test set is minimally credible?",
            _options(
                "Happy path only",
                "Happy, rejection, timeout, and failure",
                "Page colors only",
            ),
            "b",
            "A workflow test matrix covers modeled branches and failure recovery.",
        ),
        AssessmentQuestion(
            "boss-operations-04",
            "Where may a configured Basic password appear?",
            _options(
                "Outbound Authorization header", "Verification page", "engine-rest URL"
            ),
            "a",
            "Credentials stay in protected configuration and the outbound header.",
        ),
        AssessmentQuestion(
            "boss-operations-05",
            "What should happen when live Camunda is disabled?",
            _options(
                "Return a fake deployment ID",
                "Keep Simulation available and report no connection",
                "Start Java automatically",
            ),
            "b",
            "Disabled Live Mode stays explicit and never fakes engine success.",
        ),
    ),
}
