"""Deterministically seed the remaining Camunda 7 MVP curriculum files."""

import json
from dataclasses import dataclass

from app.core.config import PROJECT_ROOT

CONTENT_ROOT = PROJECT_ROOT / "content"


@dataclass(frozen=True, slots=True)
class LessonSeed:
    slug: str
    title: str
    concept: str
    example: str
    challenge: str


@dataclass(frozen=True, slots=True)
class QuestionSeed:
    prompt: str
    correct: str
    wrong_a: str
    wrong_b: str
    explanation: str


@dataclass(frozen=True, slots=True)
class LabSeed:
    lesson_number: int
    title: str
    profile: str
    goal: str


@dataclass(frozen=True, slots=True)
class ModuleSeed:
    order: int
    slug: str
    title: str
    description: str
    lessons: tuple[LessonSeed, ...]
    questions: tuple[QuestionSeed, ...]
    labs: tuple[LabSeed, ...]


def lesson(
    slug: str, title: str, concept: str, example: str, challenge: str
) -> LessonSeed:
    return LessonSeed(slug, title, concept, example, challenge)


def question(
    prompt: str, correct: str, wrong_a: str, wrong_b: str, explanation: str
) -> QuestionSeed:
    return QuestionSeed(prompt, correct, wrong_a, wrong_b, explanation)


MODULES = (
    ModuleSeed(
        3,
        "gateways",
        "Gateways",
        "Control branching and joining with explicit BPMN gateway semantics.",
        (
            lesson(
                "exclusive-gateway",
                "Exclusive Gateway Decisions",
                "An exclusive gateway selects exactly one outgoing sequence flow from data conditions, with a default flow for unmatched input.",
                "Route a purchase request to manager approval or direct rejection using ordered conditions and a default path.",
                "Define mutually exclusive amount and risk conditions, then identify the default route.",
            ),
            lesson(
                "parallel-gateway",
                "Parallel Gateway Synchronization",
                "A parallel split activates every outgoing branch; a matching join waits for a token from every active incoming branch.",
                "Request finance review and compliance screening concurrently, then synchronize before vendor contact.",
                "Draw the split and join and explain what each incoming token represents.",
            ),
            lesson(
                "inclusive-gateway",
                "Inclusive Gateway Activation",
                "An inclusive split activates every condition that evaluates true, while its join synchronizes only branches activated for that instance.",
                "Run finance, legal, and security checks only when their independent thresholds apply.",
                "List three overlapping conditions and show which branches join for two sample requests.",
            ),
            lesson(
                "event-based-gateway",
                "Event-Based Gateway Races",
                "An event-based gateway waits for one of several events; the first event wins and the other subscriptions are cancelled.",
                "Wait for either a vendor response message or an SLA timer without testing process data.",
                "Model the vendor-response versus timeout race and name both catch events.",
            ),
            lesson(
                "gateway-deadlocks",
                "Gateway Deadlocks and Safe Joins",
                "Splitting with one gateway type and joining with incompatible assumptions can leave tokens waiting forever.",
                "An XOR split followed by a parallel join deadlocks because only one incoming branch can ever receive a token.",
                "Review a mixed gateway pair and replace the unsafe join with semantics that match activation.",
            ),
        ),
        (
            question(
                "How many outgoing paths does an exclusive gateway select for one evaluation?",
                "Exactly one",
                "Every path",
                "At least two paths",
                "An exclusive data-based decision selects one matching path, using a default when needed.",
            ),
            question(
                "What does a parallel split evaluate before activating branches?",
                "No conditions; it activates all branches",
                "Only the first true condition",
                "The message name",
                "A parallel gateway activates all outgoing sequence flows without evaluating conditions.",
            ),
            question(
                "Which gateway can activate several condition-based branches?",
                "Inclusive gateway",
                "Exclusive gateway",
                "Event-based gateway",
                "Inclusive gateway conditions are independent, so several paths can be active.",
            ),
            question(
                "What selects the path after an event-based gateway?",
                "The first configured event that occurs",
                "A JUEL amount condition",
                "The highest-priority user",
                "Event-based routing is decided by which message, timer, or supported event occurs first.",
            ),
            question(
                "Why can an XOR split followed by an AND join deadlock?",
                "The join waits for branches the split never activated",
                "The join has no outgoing flow",
                "XOR always creates two tokens",
                "A parallel join expects every incoming token, but an exclusive split produces only one.",
            ),
            question(
                "Where should an unmatched exclusive decision go?",
                "A modeled default flow",
                "An implicit random path",
                "A message flow",
                "A default flow makes unmatched data explicit and prevents an execution error.",
            ),
            question(
                "What does an inclusive join wait for?",
                "Only branches activated upstream for that instance",
                "Every diagram branch whether active or not",
                "The Job Executor",
                "The inclusive join synchronizes the branches that can still deliver active tokens.",
            ),
            question(
                "Which connector leaves a gateway inside one process?",
                "Sequence flow",
                "Message flow",
                "Data association only",
                "Gateways control sequence flow within a process participant.",
            ),
        ),
        (
            LabSeed(
                1,
                "Design Gateway Routing",
                "gateway-routing-v1",
                "Define exclusive, inclusive, and default routing for purchase approval.",
            ),
            LabSeed(
                5,
                "Diagnose Gateway Deadlocks",
                "gateway-deadlock-v1",
                "Find unsafe split/join pairs and state a verifiable correction.",
            ),
        ),
    ),
    ModuleSeed(
        4,
        "variables-expressions",
        "Variables and Expressions",
        "Manage typed process data, scopes, mappings, and bounded expressions.",
        (
            lesson(
                "process-variables",
                "Typed Process Variables",
                "Camunda 7 REST variables carry a value and may carry an explicit type; names and types form part of the process contract.",
                "Start purchase-approval with amount as Integer, requester as String, and urgent as Boolean.",
                "Create a typed variable contract and reject ambiguous string-encoded numbers.",
            ),
            lesson(
                "variable-scope",
                "Process and Local Scope",
                "Process variables are visible broadly in an instance; local variables belong to a specific execution or task scope and can shadow wider values.",
                "Keep requestId at process scope and a worker retryNote local to one external task completion.",
                "Choose scope for six fields and explain one shadowing risk.",
            ),
            lesson(
                "input-output-mapping",
                "Input and Output Mapping",
                "Mappings create explicit activity inputs and control which results return to the parent scope, reducing accidental coupling.",
                "Map amount and currency into a scoring activity and map only riskClass back out.",
                "Specify a minimal input/output boundary for vendor scoring.",
            ),
            lesson(
                "juel-conditions",
                "Unified EL/JUEL Conditions",
                "Camunda 7 BPMN conditions commonly use Unified EL/JUEL-style expressions; nulls, coercion, and missing variables must be handled deliberately.",
                "Use ${amount > 1000 && approved == true} on an exclusive gateway sequence flow.",
                "Write two mutually exclusive conditions and state the null behavior.",
            ),
            lesson(
                "dmn-feel-boundary",
                "JUEL and FEEL Boundaries",
                "BPMN engine expressions and delegate expressions use Unified EL/JUEL conventions, while DMN inputs and unary tests use FEEL semantics.",
                "Keep ${...} on BPMN sequence flows and use [1000..5000] or > 1000 inside a DMN table.",
                "Classify six expressions by JUEL, FEEL, or unsupported simulator scope.",
            ),
        ),
        (
            question(
                "What is the safest REST representation for an amount used as a number?",
                "A numeric value with Integer, Long, or Double type",
                "A serialized Java object",
                "An untyped sentence",
                "Explicit numeric values avoid string coercion ambiguity.",
            ),
            question(
                "Where is a process variable normally visible?",
                "Across executions in the process instance subject to scope rules",
                "Only in Cockpit",
                "Only inside one HTML form",
                "Process variables are instance data; local variables have narrower execution scope.",
            ),
            question(
                "Why use input/output mapping?",
                "To make an activity data boundary explicit",
                "To create an extra process engine",
                "To replace sequence flow",
                "Mappings reduce coupling by selecting activity inputs and outputs.",
            ),
            question(
                "Which syntax belongs on a common Camunda 7 BPMN gateway condition?",
                "A Unified EL/JUEL-style ${...} expression",
                "A JavaScript npm callback",
                "A SQL trigger",
                "Camunda 7 BPMN condition expressions commonly use Unified EL/JUEL conventions.",
            ),
            question(
                "Which language is native to DMN unary tests?",
                "FEEL",
                "Unified EL only",
                "CSS",
                "DMN uses FEEL for input expressions and unary tests.",
            ),
            question(
                "What risk comes from a missing variable in a condition?",
                "Null or evaluation behavior may route incorrectly or fail",
                "It automatically becomes zero in every case",
                "It starts a new process",
                "Missing and null data must be modeled and tested explicitly.",
            ),
            question(
                "What can a local variable do to a wider variable with the same name?",
                "Shadow it in the local scope",
                "Delete the process definition",
                "Convert a user task to a service task",
                "Local scope can resolve a same-named value before a process-scope value.",
            ),
            question(
                "Which mapping minimizes accidental data exposure?",
                "Map only fields the activity needs and only required outputs",
                "Copy every variable both ways",
                "Serialize the whole engine context",
                "A narrow contract is easier to test and safer to evolve.",
            ),
        ),
        (
            LabSeed(
                2,
                "Design Variable Scope",
                "variable-scope-v1",
                "Classify process and local variables and define a narrow mapping.",
            ),
            LabSeed(
                5,
                "Separate JUEL from FEEL",
                "expression-boundary-v1",
                "Assign expressions to BPMN JUEL or DMN FEEL and define null handling.",
            ),
        ),
    ),
    ModuleSeed(
        5,
        "human-tasks-forms",
        "Human Tasks and Forms",
        "Design Tasklist work, assignment, form data, validation, and escalation.",
        (
            lesson(
                "user-task",
                "User Task Lifecycle",
                "A user task creates human work that waits in runtime state until an authorized user completes it, often through Tasklist.",
                "Manager Approval appears in Tasklist and the token waits until the task is completed.",
                "Define created, claimed, completed, and cancelled states for manager approval.",
            ),
            lesson(
                "task-assignment",
                "Assignees and Candidates",
                "An assignee owns a task, while candidate users or groups may discover and claim it; authorization and business routing remain explicit concerns.",
                "Make finance-approvers a candidate group and assign the task to the user who claims it.",
                "Choose assignment rules without hard-coding one employee name.",
            ),
            lesson(
                "claim-delegate-resolve",
                "Claim, Delegate, and Resolve",
                "Claim assigns unowned candidate work; delegation transfers work for help and resolve returns a delegated task to its owner before completion.",
                "A manager delegates a complex request to procurement, which resolves it back after review.",
                "Describe when claim, delegate, resolve, and complete are legal.",
            ),
            lesson(
                "form-options",
                "Camunda 7 Form Options",
                "Camunda 7 user tasks can reference generated forms, embedded forms, or Camunda Forms depending on deployment and web-app strategy.",
                "Use an embedded or deployed form that loads request variables and submits an explicit approval payload.",
                "Select a form approach and list its deployment and maintenance tradeoffs.",
            ),
            lesson(
                "form-validation-escalation",
                "Validation and Escalation",
                "Client validation improves usability, but authoritative validation and escalation policy must remain server or process controlled.",
                "Require a rejection reason on completion and trigger an SLA escalation timer when review remains open.",
                "Define three validation rules and a non-punitive escalation path.",
            ),
        ),
        (
            question(
                "What does a Camunda 7 user task represent?",
                "Human work that waits for completion",
                "An automatic Java callback only",
                "A message flow between pools",
                "A user task creates a runtime task and pauses the token for human action.",
            ),
            question(
                "What is the role of a candidate group?",
                "Its members may discover and claim eligible tasks",
                "It deploys BPMN XML",
                "It runs the Job Executor",
                "Candidate groups identify potential owners before claim.",
            ),
            question(
                "What does claiming a task do?",
                "Sets the user as assignee when allowed",
                "Completes the task immediately",
                "Creates a new process definition",
                "Claim transitions candidate work to explicit ownership.",
            ),
            question(
                "What happens when delegated work is resolved?",
                "It returns to its owner for completion",
                "The process instance is deleted",
                "The delegate becomes process administrator",
                "Resolve finishes the delegation without completing the underlying task.",
            ),
            question(
                "Where should authoritative form validation live?",
                "At the trusted API/process boundary",
                "Only in browser JavaScript",
                "Only in CSS",
                "Browser validation can be bypassed, so trusted validation must enforce rules.",
            ),
            question(
                "When is a rejection reason commonly required?",
                "When the reject outcome is selected",
                "For every page view",
                "Only after process deletion",
                "Conditional validation should align the data requirement with the selected outcome.",
            ),
            question(
                "What can model a task SLA timeout?",
                "A boundary timer or related escalation path",
                "A sequence-flow label alone",
                "A candidate group",
                "A modeled timer makes overdue behavior explicit and testable.",
            ),
            question(
                "Why avoid hard-coding a person as assignee?",
                "Roles change and assignment should follow maintainable rules",
                "Tasklist cannot display names",
                "BPMN forbids assignees",
                "Groups or expressions usually adapt better to organizational change.",
            ),
        ),
        (
            LabSeed(
                2,
                "Plan Task Assignment",
                "task-assignment-v1",
                "Define candidate, claim, delegation, and authorization behavior.",
            ),
            LabSeed(
                5,
                "Specify Form Validation",
                "form-validation-v1",
                "Create authoritative form rules and an SLA escalation path.",
            ),
        ),
    ),
    ModuleSeed(
        6,
        "service-external-tasks",
        "Service Tasks and External Tasks",
        "Separate embedded Java execution from reliable external-worker boundaries.",
        (
            lesson(
                "java-delegate",
                "Java Delegate Concepts",
                "A Java Delegate runs inside the Camunda 7 engine application transaction and is commonly referenced by class or delegate expression.",
                "A delegate expression invokes a managed bean to enrich an internal request in the engine runtime.",
                "Decide whether a tightly coupled internal operation belongs in a delegate.",
            ),
            lesson(
                "external-task-topic",
                "External Task Topics",
                "An external service task creates work under a stable topic that independent workers fetch through REST.",
                "Publish persist-request so a Python learning worker can fetch it without embedding Python in the Java engine.",
                "Name topics by business capability and document their variable contract.",
            ),
            lesson(
                "fetch-lock-complete",
                "Fetch, Lock, and Complete",
                "A worker fetches and locks tasks with its worker ID and duration, performs idempotent work, then completes with the same worker ID.",
                "academy_worker locks persist-request for ten seconds and completes it with persistenceId.",
                "Write the lifecycle including what happens when the lock expires.",
            ),
            lesson(
                "bpmn-error-failure",
                "BPMN Error versus Failure",
                "A BPMN error is a modeled business outcome caught by error events; failure reports a technical problem, retries, and retry timeout.",
                "Report supplier-rejected as BPMN error but database-unavailable as failure with retries.",
                "Classify six outcomes and justify modeled versus technical handling.",
            ),
            lesson(
                "worker-idempotency",
                "Worker Idempotency and Locks",
                "At-least-once delivery and lock expiry mean a worker must use business idempotency keys and choose a realistic lock duration.",
                "Persist request REQ-001 once even if a retry fetches the same external task after a timeout.",
                "Design an idempotency key, safe retry, and lock-extension rule.",
            ),
        ),
        (
            question(
                "Where does a Java Delegate execute?",
                "Inside the Camunda engine application context",
                "Inside Tasklist browser JavaScript",
                "Inside this academy simulator",
                "A Java Delegate is engine-side Java code.",
            ),
            question(
                "What identifies external task work for workers?",
                "A stable topic name",
                "A lane color",
                "A certificate code",
                "Workers subscribe to external task topics.",
            ),
            question(
                "Why must complete use the same worker ID?",
                "The lock belongs to that worker",
                "The process key changes",
                "Cockpit requires a display name",
                "Camunda validates the worker that owns the task lock.",
            ),
            question(
                "When should a worker report BPMN error?",
                "For a modeled business error with a matching catcher",
                "For every network timeout",
                "After every successful completion",
                "BPMN error is part of modeled business control flow.",
            ),
            question(
                "What does external-task failure communicate?",
                "A technical problem plus retry behavior",
                "A successful business rejection",
                "A new deployment",
                "Failure keeps technical retry and incident semantics separate from business errors.",
            ),
            question(
                "Why is idempotency necessary?",
                "A task may be delivered again after retry or lock expiry",
                "A worker can never see a task twice",
                "It changes FEEL syntax",
                "External work must tolerate at-least-once execution scenarios.",
            ),
            question(
                "What should lock duration reflect?",
                "Expected processing time with recovery margin",
                "The learner XP total",
                "The BPMN diagram width",
                "A too-short lock can expire during valid work; a too-long lock delays recovery.",
            ),
            question(
                "What happens when retries reach zero after failure?",
                "An incident can be created for operator resolution",
                "The task is silently successful",
                "The process definition undeploys",
                "Exhausted technical retries surface an incident.",
            ),
        ),
        (
            LabSeed(
                5,
                "Design an External Worker",
                "external-worker-v1",
                "Specify topic, lock, completion, BPMN error, failure, retry, and idempotency.",
            ),
        ),
    ),
    ModuleSeed(
        7,
        "events-messages",
        "Events and Messages",
        "Model time, communication, correlation, boundaries, and timeout outcomes.",
        (
            lesson(
                "timer-events",
                "Timer Events",
                "Timer events represent dates, durations, or cycles and can start, wait, or interrupt depending on placement and type.",
                "A PT48H boundary timer routes overdue manager approval to escalation.",
                "Choose date, duration, or cycle semantics for three SLA requirements.",
            ),
            lesson(
                "message-events",
                "Message Events",
                "Message events represent named communication and create or consume subscriptions at start, intermediate catch, boundary, or throw positions.",
                "vendor-response arrives at an intermediate catch event after the request is sent.",
                "Name a message once and map sender, receiver, and subscription timing.",
            ),
            lesson(
                "message-correlation",
                "Message Correlation",
                "Correlation uses message name plus business key, process instance ID, or typed correlation variables to select the intended subscription.",
                "Correlate vendor-response with business key REQ-001 and vendorId V-42.",
                "Design a correlation key that remains stable across retries.",
            ),
            lesson(
                "boundary-events",
                "Boundary Event Semantics",
                "Interrupting boundary events cancel their attached activity; non-interrupting events create another path while the activity continues.",
                "An interrupting timeout ends manager review, while a non-interrupting reminder leaves it active.",
                "Compare interrupting escalation and non-interrupting reminder outcomes.",
            ),
            lesson(
                "timeout-paths",
                "Explicit Timeout Paths",
                "Timeout is a modeled business outcome when the business expects it, not automatically a technical incident.",
                "Vendor silence reaches timed_out and records the reason instead of pretending persistence failed.",
                "Separate timeout, business rejection, and technical connection failure in a test table.",
            ),
        ),
        (
            question(
                "Which timer form represents a relative wait?",
                "A duration",
                "A message name",
                "A candidate group",
                "A duration such as PT48H measures relative time.",
            ),
            question(
                "What must match a catching message event?",
                "The message name",
                "The lane name",
                "The quiz ID",
                "Message subscriptions are identified by their modeled message name.",
            ),
            question(
                "What narrows correlation to one business instance?",
                "A business key or explicit correlation data",
                "A random process label",
                "The deployment filename only",
                "Stable correlation data selects the intended waiting instance.",
            ),
            question(
                "What does an interrupting boundary event do?",
                "Cancels the attached activity when triggered",
                "Leaves the activity running in every case",
                "Deploys another process",
                "Interrupting boundary semantics stop the attached scope.",
            ),
            question(
                "What does a non-interrupting reminder do?",
                "Starts another path while the activity continues",
                "Completes the activity",
                "Deletes the timer",
                "Non-interrupting boundary events preserve the attached activity.",
            ),
            question(
                "When is timeout a business outcome?",
                "When the process explicitly models expected silence or SLA expiry",
                "Only when Java crashes",
                "Never",
                "Expected timeout belongs in BPMN control flow rather than technical incident handling.",
            ),
            question(
                "When does a message catch subscription exist?",
                "When execution reaches the modeled waiting point",
                "Before deployment forever",
                "Only after Cockpit opens",
                "Correlation succeeds only when an appropriate subscription exists.",
            ),
            question(
                "What is unsafe correlation?",
                "Using a non-unique key that can match several subscriptions",
                "Using a stable business key",
                "Using typed variables",
                "Ambiguous correlation can fail or target unintended executions.",
            ),
        ),
        (
            LabSeed(
                5,
                "Model Correlation and Timeout",
                "message-timeout-v1",
                "Define message name, correlation, timer, boundary behavior, and timeout outcome.",
            ),
        ),
    ),
    ModuleSeed(
        8,
        "jobs-errors-incidents",
        "Jobs, Errors, and Incidents",
        "Operate asynchronous work with clear business-error, technical-failure, retry, and incident semantics.",
        (
            lesson(
                "business-technical-errors",
                "Business and Technical Errors",
                "Business errors are expected domain outcomes; technical errors mean execution could not perform the intended work.",
                "Credit rejected is business; database unavailable is technical.",
                "Classify outcomes by whether the business understands and models them.",
            ),
            lesson(
                "bpmn-error",
                "BPMN Error Events",
                "A BPMN error propagates to a matching boundary or event-subprocess catcher and changes modeled control flow.",
                "Throw approval-policy-violation and catch it at a subprocess boundary.",
                "Define error code, throw location, catcher, and fallback outcome.",
            ),
            lesson(
                "async-job-executor",
                "Async Continuations and Job Executor",
                "Async-before or async-after creates a transaction boundary and a job executed by the Job Executor outside the initiating call.",
                "Place async-before on persistence to commit user-task completion before technical integration work.",
                "Choose a transaction boundary and explain retry visibility.",
            ),
            lesson(
                "retry-strategies",
                "Job and External Task Retries",
                "Engine jobs and external tasks have different execution ownership but both need bounded retry policy and observable failure details.",
                "Use exponential operational delay for a transient vendor outage and stop after a documented limit.",
                "Design retries for transient and permanent failures separately.",
            ),
            lesson(
                "cockpit-incidents",
                "Cockpit Incident Resolution",
                "Incidents expose failed execution requiring operator investigation; resolution fixes the cause, adjusts state if authorized, and retries deliberately.",
                "Inspect error details, restore database access, set retries, and confirm token progression in Cockpit.",
                "Write a runbook with evidence, action, authorization, and verification.",
            ),
        ),
        (
            question(
                "Which is a business error?",
                "A modeled policy rejection",
                "Database connection refused",
                "Worker process crashed",
                "Policy rejection is an expected domain outcome.",
            ),
            question(
                "What catches a BPMN error?",
                "A matching error boundary event or event subprocess",
                "A CSS selector",
                "A message flow automatically",
                "BPMN error propagation follows modeled error catchers.",
            ),
            question(
                "What does async-before create?",
                "A transaction boundary and engine job",
                "A candidate user",
                "A DMN hit policy",
                "The Job Executor later executes the asynchronous continuation.",
            ),
            question(
                "Who executes Camunda engine jobs?",
                "The Job Executor",
                "Tasklist users",
                "The external task worker",
                "Engine jobs and external tasks have distinct executors.",
            ),
            question(
                "What should a retry policy distinguish?",
                "Transient from permanent failure",
                "Dark from light theme",
                "Pool from lane color",
                "Permanent failures should not loop like transient outages.",
            ),
            question(
                "When can an incident appear?",
                "When technical execution exhausts configured retries or cannot proceed",
                "After every business approval",
                "When a quiz answer is wrong",
                "Incidents signal operator attention for technical execution state.",
            ),
            question(
                "What is the first Cockpit incident step?",
                "Inspect evidence and identify the cause",
                "Delete the instance immediately",
                "Award XP",
                "Operators need error details and context before changing state.",
            ),
            question(
                "What proves incident recovery?",
                "The cause is fixed and execution advances as intended",
                "The error message is hidden",
                "The model label changes",
                "Resolution includes verification, not only changing retry count.",
            ),
        ),
        (
            LabSeed(
                5,
                "Build an Incident Runbook",
                "incident-runbook-v1",
                "Classify failure, set retries, define Cockpit recovery, and verify resolution.",
            ),
        ),
    ),
    ModuleSeed(
        9,
        "dmn",
        "DMN",
        "Build FEEL-based decisions with explicit inputs, rules, hit policies, and BPMN integration.",
        (
            lesson(
                "dmn-structure",
                "DMN Inputs, Outputs, and Rules",
                "A decision table maps named input expressions through ordered rules to explicit output clauses.",
                "Evaluate amount and risk to produce decision and reviewerGroup.",
                "Define typed inputs and outputs before adding rules.",
            ),
            lesson(
                "hit-policies",
                "DMN Hit Policies",
                "FIRST returns the first matching rule, UNIQUE requires at most one, and COLLECT returns every matching result with optional aggregation.",
                "Use UNIQUE for non-overlapping approval bands and COLLECT for applicable controls.",
                "Choose a hit policy and prove the rule set satisfies it.",
            ),
            lesson(
                "feel-unary-tests",
                "FEEL Unary Tests",
                "DMN input entries use FEEL unary tests such as comparisons, intervals, lists, and wildcard according to engine support.",
                "Use <= 1000, [1000..5000], and - for amount bands.",
                "Write non-overlapping tests and boundary cases.",
            ),
            lesson(
                "business-rule-task",
                "Business Rule Task Integration",
                "A BPMN Business Rule Task invokes a deployed decision by stable key and maps decision results back to process variables.",
                "Call purchase-approval-decision and map decision to the following gateway.",
                "Specify decision key, input mapping, result mapping, and no-result behavior.",
            ),
        ),
        (
            question(
                "What does a DMN input expression provide?",
                "The value tested by rule input entries",
                "A BPMN lane",
                "A Java class loader",
                "Each input clause evaluates a value for rule matching.",
            ),
            question(
                "What does UNIQUE require?",
                "At most one matching rule",
                "Every rule must match",
                "Rules have no outputs",
                "Multiple UNIQUE matches indicate an ambiguous table.",
            ),
            question(
                "What makes FIRST deterministic?",
                "Rule order plus the first match",
                "Random selection",
                "Candidate groups",
                "FIRST returns the earliest matching rule.",
            ),
            question(
                "What does COLLECT return?",
                "All matching rule outputs",
                "Only the first rule",
                "No result ever",
                "COLLECT is intended for multiple applicable results.",
            ),
            question(
                "Which is a FEEL interval unary test?",
                "[1000..5000]",
                "${amount > 1000}",
                "SELECT * FROM amount",
                "Bracket notation expresses an inclusive FEEL interval.",
            ),
            question(
                "What does the wildcard dash mean in a DMN input entry?",
                "Any input value matches",
                "The decision is deleted",
                "Only null matches",
                "The dash places no restriction for that input clause.",
            ),
            question(
                "How does BPMN invoke a deployed decision?",
                "With a Business Rule Task and decision key mapping",
                "With a message flow to Tasklist",
                "With CSS",
                "Business Rule Tasks integrate process flow with DMN decisions.",
            ),
            question(
                "What should be tested at interval boundaries?",
                "Values just below, at, and just above each boundary",
                "Only one middle value",
                "Only text labels",
                "Boundary tests detect gaps and overlaps.",
            ),
        ),
        (
            LabSeed(
                4,
                "Build an Approval Decision",
                "dmn-decision-v1",
                "Define inputs, FEEL tests, hit policy, outputs, and Business Rule Task mapping.",
            ),
        ),
    ),
    ModuleSeed(
        10,
        "integration",
        "Integration",
        "Use Camunda 7 engine-rest safely for deployment, start, correlation, and external work.",
        (
            lesson(
                "engine-rest",
                "Camunda 7 engine-rest",
                "The REST base URL exposes engine resources; the academy adapter appends fixed paths, applies timeouts, and remains disabled by default.",
                "Probe GET /engine and report a real connected, disabled, or error state.",
                "Document a base URL without embedding credentials or resource paths.",
            ),
            lesson(
                "deployment-start",
                "Deployment and Process Start",
                "Deployment is multipart BPMN data; starting by definition key uses typed variables and an optional business key.",
                "Deploy purchase-approval.bpmn then POST process-definition/key/purchase-approval/start.",
                "Map deployment response IDs and start-instance evidence.",
            ),
            lesson(
                "rest-message-external",
                "Message and External Task REST",
                "Message correlation, fetch-and-lock, complete, BPMN error, and failure use distinct Camunda 7 REST resources and contracts.",
                "Correlate vendor-response and handle persist-request with academy_worker.",
                "Create a request table with endpoint, required identifiers, and success status.",
            ),
            lesson(
                "auth-timeout-secrets",
                "Authentication, Timeout, and Secrets",
                "Basic credentials belong only in protected environment configuration and outbound headers; timeouts and sanitized errors prevent hangs and leaks.",
                "Configure local .env, reject redirects, and never display the password or upstream error body.",
                "Threat-model credential logging, redirect, timeout, and fake-success risks.",
            ),
        ),
        (
            question(
                "What URL should configuration contain?",
                "The engine-rest base URL",
                "A user-supplied arbitrary callback URL",
                "A deployment filename",
                "The adapter appends fixed REST resource paths to the configured base.",
            ),
            question(
                "What does GET /engine verify?",
                "Available process engine names and REST reachability",
                "A process was deployed",
                "A certificate is official",
                "Engine-list health proves a real REST response, not deployment success.",
            ),
            question(
                "How is deployment sent to Camunda 7 REST?",
                "As multipart form data with resources",
                "As a CSS file",
                "As a SQLite row only",
                "The deployment/create resource consumes multipart deployment data.",
            ),
            question(
                "How should a process be started by stable key?",
                "POST process-definition/key/{key}/start",
                "GET /tasklist/start",
                "POST /certificate",
                "Camunda provides a start-by-definition-key REST resource.",
            ),
            question(
                "What identifies fetch-and-lock ownership?",
                "The worker ID",
                "The learner avatar",
                "The message name only",
                "The same worker ID owns and completes the task lock.",
            ),
            question(
                "Where should a Basic password appear?",
                "Only in protected configuration and the outbound Authorization header",
                "In the URL",
                "In a template",
                "Secrets must not be persisted, logged, or rendered.",
            ),
            question(
                "Why reject redirects?",
                "To keep credentials and operations on the configured endpoint",
                "To improve quiz scoring",
                "To change BPMN semantics",
                "Following redirects could send authorization or mutations elsewhere.",
            ),
            question(
                "What must a connection error report?",
                "A real failure without simulated success",
                "A fake deployment ID",
                "The configured password",
                "Live failures stay distinct while Simulation remains available.",
            ),
        ),
        (
            LabSeed(
                4,
                "Map a Safe REST Integration",
                "rest-integration-v1",
                "Map fixed resources, typed variables, auth, timeout, redirect, and error behavior.",
            ),
        ),
    ),
    ModuleSeed(
        11,
        "testing-production",
        "Testing and Production Thinking",
        "Verify paths, observability, versioning, and safe operational change.",
        (
            lesson(
                "process-test-matrix",
                "Process Test Matrix",
                "A useful matrix covers happy, rejection, timeout, business-error, and technical-failure paths with inputs and observable assertions.",
                "Assert end state, variables, waiting tasks, incidents, and side effects for purchase approval.",
                "Build a matrix with at least five paths and authoritative evidence.",
            ),
            lesson(
                "observability-history",
                "History and Cockpit Observability",
                "Runtime state, history level, Cockpit views, logs, and business identifiers provide different evidence and retention tradeoffs.",
                "Find REQ-001 by business key, inspect the activity path, and correlate it with worker logs.",
                "Define what operators can observe without exposing secrets.",
            ),
            lesson(
                "definition-versioning",
                "Process Definition Versioning",
                "Each deployment may create a new definition version; new instances normally use the latest version while running instances stay on their original definition unless migrated.",
                "Deploy version 2 for new requests while version 1 instances finish safely.",
                "Plan compatibility for variables, messages, jobs, and external topics.",
            ),
            lesson(
                "migration-production-readiness",
                "Migration and Production Readiness",
                "Migration maps active activity instances between compatible definitions and requires backups, validation, authorization, rollback thinking, and operational rehearsal.",
                "Map task_manager_review from v1 to a compatible v2 activity only after testing the migration plan.",
                "Create a go/no-go checklist covering recovery, security, load, and support ownership.",
            ),
        ),
        (
            question(
                "Which paths belong in a minimum process test matrix?",
                "Happy, rejection, timeout, and technical failure",
                "Only the happy path",
                "Only page rendering",
                "Branch and failure coverage proves modeled outcomes and recovery.",
            ),
            question(
                "What is an observable process assertion?",
                "Expected end state, variable, task, incident, or side effect",
                "A diagram color",
                "A developer opinion",
                "Tests need evidence available from engine state or controlled integrations.",
            ),
            question(
                "Why use a business key in operations?",
                "It connects business requests with process evidence",
                "It replaces the process definition key",
                "It stores a password",
                "A stable business identifier helps support and correlation.",
            ),
            question(
                "What happens to running instances after a new deployment by default?",
                "They remain on their original definition version",
                "They all migrate automatically",
                "They are deleted",
                "Version deployment and running-instance migration are separate decisions.",
            ),
            question(
                "Which instances usually start on the latest version?",
                "New instances started by definition key without a version",
                "Every historic instance",
                "Only failed jobs",
                "Start-by-key resolves the latest eligible process definition.",
            ),
            question(
                "What must migration map?",
                "Active activity instances to compatible target activities",
                "Quiz options to CSS",
                "Passwords to URLs",
                "Migration instructions relate current execution state to the target definition.",
            ),
            question(
                "What belongs in production readiness?",
                "Recovery, security, capacity, observability, and ownership",
                "Only BPMN colors",
                "Only a successful local simulation",
                "Production operation spans technical and organizational controls.",
            ),
            question(
                "What is a safe rollout principle?",
                "Test, observe, limit impact, and retain a recovery path",
                "Change every instance at once without backup",
                "Hide failures",
                "Controlled rollout makes evidence and rollback possible.",
            ),
        ),
        (
            LabSeed(
                4,
                "Create a Production Test Plan",
                "production-test-plan-v1",
                "Cover paths, evidence, versioning, migration, observability, and recovery.",
            ),
        ),
    ),
)


def _lesson_markdown(module: ModuleSeed, seed: LessonSeed, number: int) -> str:
    previous = f"lesson-{module.order:02d}-{number - 1:02d}"
    if number == 1:
        previous_module = (
            next(item for item in MODULES if item.order == module.order - 1)
            if module.order > 3
            else None
        )
        previous = (
            f"lesson-{module.order - 1:02d}-{len(previous_module.lessons):02d}"
            if previous_module
            else "lesson-02-01"
        )
    return f"""---
id: lesson-{module.order:02d}-{number:02d}
module_id: module-{module.order:02d}
slug: {seed.slug}
title: {seed.title}
order: {number}
estimated_minutes: 15
objectives:
  - Explain {seed.title.lower()} with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - {previous}
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about {seed.title.lower()} before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

{seed.concept}

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

{seed.example}

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

{seed.challenge}

## Summary

{seed.title} is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
"""


def _quiz_payload(module: ModuleSeed) -> dict[str, object]:
    questions: list[dict[str, object]] = []
    for index, seed in enumerate(module.questions, start=1):
        values = [seed.wrong_a, seed.correct, seed.wrong_b]
        rotation = (module.order + index) % 3
        values = values[rotation:] + values[:rotation]
        correct_answer = "abc"[values.index(seed.correct)]
        questions.append(
            {
                "id": f"question-{module.order:02d}-01-{index:02d}",
                "type": "single_choice",
                "category": (
                    "foundation"
                    if index <= 3
                    else "scenario"
                    if index <= 8
                    else "debugging"
                ),
                "prompt": seed.prompt,
                "options": [
                    {"id": option_id, "text": value}
                    for option_id, value in zip("abc", values, strict=True)
                ],
                "correct_answer": correct_answer,
                "explanation": seed.explanation,
                "feedback": {
                    "misconception": "That choice uses a different Camunda 7 semantic boundary.",
                    "conceptual_hint": seed.explanation,
                    "similar_example": f"Apply the same distinction to {module.title} in Smart Lab Purchase Approval.",
                },
                "difficulty": "medium" if index > 4 else "easy",
            }
        )
    return {
        "id": f"quiz-{module.order:02d}-01",
        "lesson_id": f"lesson-{module.order:02d}-{len(module.lessons):02d}",
        "title": f"{module.title} Check",
        "passing_score": 80,
        "questions": questions,
    }


def _lab_markdown(module: ModuleSeed, seed: LabSeed, number: int) -> str:
    return f"""---
id: lab-{module.order:02d}-{number:02d}
lesson_id: lesson-{module.order:02d}-{seed.lesson_number:02d}
title: {seed.title}
estimated_minutes: 30
xp_reward: 100
required: true
validation_profile: {seed.profile}
---
## Scenario

Smart Lab Purchase Approval needs a reviewable artifact for {module.title.lower()} before implementation continues.

## Goal

{seed.goal}

## Starter state

The process key is `smart-lab-purchase-approval`; requester, manager, finance, vendor integration, timeout, and persistence behavior are already known.

## Steps

1. Name at least four relevant Camunda 7 concepts.
2. Explain how they apply to the Smart Lab scenario.
3. Identify one semantic or operational risk.
4. Provide at least two observable verification checks.

## Submission format

Submit JSON with `concepts` as a string list, `application` and `risk` as explanatory strings, and `verification` as a string list.

## Hints

- Use execution semantics rather than diagram appearance.
- Keep Simulation and Live Camunda 7 evidence separate.
- Verification should name observable state, not personal confidence.

## Completion criteria

The concepts cover the lab domain, the application and risk are concrete, and at least two checks can be reproduced by another learner.
"""


def _module_yaml(module: ModuleSeed) -> str:
    lesson_paths = "\n".join(
        f"  - lessons/lesson-{module.order:02d}-{number:02d}.md"
        for number in range(1, len(module.lessons) + 1)
    )
    lab_paths = "\n".join(
        f"  - labs/lab-{module.order:02d}-{number:02d}.md"
        for number in range(1, len(module.labs) + 1)
    )
    total_xp = len(module.lessons) * 20 + len(module.labs) * 100
    return f"""id: module-{module.order:02d}
slug: {module.slug}
title: {module.title}
order: {module.order}
description: {module.description}
unlock:
  type: module_completed
  module_id: module-{module.order - 1:02d}
total_xp: {total_xp}
lessons:
{lesson_paths}
quizzes:
  - quizzes/quiz-{module.order:02d}-01.json
labs:
{lab_paths}
"""


def main() -> int:
    """Write deterministic module 03–11 content and the complete manifest."""
    for module in MODULES:
        directory = (
            CONTENT_ROOT / "modules" / f"module-{module.order:02d}-{module.slug}"
        )
        lesson_directory = directory / "lessons"
        quiz_directory = directory / "quizzes"
        lab_directory = directory / "labs"
        lesson_directory.mkdir(parents=True, exist_ok=True)
        quiz_directory.mkdir(parents=True, exist_ok=True)
        lab_directory.mkdir(parents=True, exist_ok=True)
        (directory / "module.yaml").write_text(_module_yaml(module), encoding="utf-8")
        for number, lesson_seed in enumerate(module.lessons, start=1):
            (
                lesson_directory / f"lesson-{module.order:02d}-{number:02d}.md"
            ).write_text(
                _lesson_markdown(module, lesson_seed, number), encoding="utf-8"
            )
        (quiz_directory / f"quiz-{module.order:02d}-01.json").write_text(
            json.dumps(_quiz_payload(module), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        for number, lab_seed in enumerate(module.labs, start=1):
            (lab_directory / f"lab-{module.order:02d}-{number:02d}.md").write_text(
                _lab_markdown(module, lab_seed, number), encoding="utf-8"
            )

    module_lines = [
        "version: 1",
        "modules:",
        "  - modules/module-00-orientation",
        "  - modules/module-01-process-foundation",
        "  - modules/module-02-bpmn-foundation",
        *[f"  - modules/module-{module.order:02d}-{module.slug}" for module in MODULES],
        "glossary: glossary/terms.json",
        "",
    ]
    (CONTENT_ROOT / "manifest.yaml").write_text(
        "\n".join(module_lines), encoding="utf-8"
    )
    print("Seeded modules 03-11 with 42 lessons, 72 questions, and 12 labs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
