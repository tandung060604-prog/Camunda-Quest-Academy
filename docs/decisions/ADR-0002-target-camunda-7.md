# ADR-0002: Target Camunda 7.24 LTS

- Status: Accepted
- Date: 2026-07-18

## Context

The academy must teach Camunda 7 rather than Camunda 8 while preserving a Python-only, local-first application runtime. Camunda 7 uses an embedded or shared Java Process Engine, Unified EL/JUEL in BPMN expressions, Tasklist and Cockpit web applications, jobs and incidents, and a REST-based external-task pattern.

## Decision

- Target Camunda 7.24 LTS terminology, BPMN behavior, DMN behavior, and REST resources.
- Teach Unified EL/JUEL for BPMN conditions and delegate expressions.
- Teach FEEL within the DMN scope.
- Teach both Java Delegate concepts and the language-independent external-task pattern.
- Prefer external tasks in Python-facing integration exercises because they communicate through Camunda 7 REST and do not embed Java in the academy.
- Keep Simulation Mode independent of a Camunda installation.
- Keep Live Camunda 7 Mode disabled until the learner supplies an `engine-rest` URL and optional Basic authentication.
- Never bundle, download, start, or report a fake connection to the Camunda 7 Java engine.

## Alternatives considered

### Keep Camunda 8 terminology

Rejected because job workers, Zeebe-specific behavior, and Camunda 8 operational components would teach the wrong target platform.

### Bundle Camunda 7 Run or a Java process application

Rejected because it violates the Python-only application runtime and lightweight local setup constraints.

### Teach only Java Delegates

Rejected because it would require a Java learning/runtime path and would omit Camunda 7's REST-based external-task integration model.

## Consequences

Positive:

- curriculum, simulations, capstone, and optional REST integration use one consistent Camunda 7 model;
- Python remains the only academy runtime;
- learners can distinguish BPMN expressions, DMN FEEL, jobs, and external tasks;
- Simulation Mode remains useful without a process engine.

Tradeoffs:

- Java Delegate labs are conceptual or simulated rather than compiled by the academy;
- the expression playground supports documented safe subsets, not full JUEL or FEEL engines;
- live exercises require a separately managed Camunda 7 installation;
- Camunda 7 lifecycle and maintenance status must be stated accurately in course content.

## References

- [Camunda 7 Manual](https://docs.camunda.org/manual/latest/)
- [Camunda 7 release policy](https://docs.camunda.org/enterprise/release-policy/)
- [Camunda 7 external tasks](https://docs.camunda.org/manual/7.24/user-guide/process-engine/external-tasks/)
