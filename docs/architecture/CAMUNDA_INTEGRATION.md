# Camunda 7 Integration

## Platform target

The optional adapter targets the Camunda 7.24 LTS REST API exposed under a user-configured `engine-rest` base URL. The academy never downloads, starts, or embeds the Java process engine.

## Modes

### Simulation Mode

Always available.

Supports learning demonstrations for:

- token movement;
- gateway conditions;
- process variables;
- user-task waiting;
- service-task and external-task execution;
- timer outcomes;
- message outcomes;
- retry and incident examples.

It is not a Camunda engine.

### Documented simulator limits

- BPMN trainer recognizes a small semantic element catalog. The guided workshop
  validates a bounded single-pool node-and-Sequence-Flow blueprint; neither tool
  parses, edits, deploys, or executes BPMN XML.
- Unified EL/JUEL-style conditions support scalar variables, grouping, boolean operators, and comparisons only. Beans, methods, properties, arithmetic, and arbitrary code are rejected.
- FEEL conditions support scalar variables, grouping, boolean operators, and comparisons only. Contexts, lists, functions, dates, and arithmetic are rejected.
- DMN tables support exact values, ordered comparisons, comma OR, interval ranges, wildcard, and FIRST/UNIQUE/COLLECT hit policies.
- Token simulation runs the fixed `smart-lab-purchase-approval` teaching graph
  and always returns `engine_instance_id: null`. Its backend-produced trace may
  be presented through step, play, pause, and replay controls; those controls
  never calculate a path or mutate an engine instance.
- Incident scenarios teach classification and operator choices without changing a live engine.

All parsers are allow-listed local Python logic. Learner input is never passed to
`eval`, `exec`, a shell, a template evaluator, or a Camunda endpoint.

### Live Camunda 7 Mode

Optional and disabled by default.

Expected environment variables:

```env
CAMUNDA_QUEST_CAMUNDA_7_ENABLED=false
CAMUNDA_QUEST_CAMUNDA_7_REST_URL=
CAMUNDA_QUEST_CAMUNDA_7_AUTH_MODE=none
CAMUNDA_QUEST_CAMUNDA_7_USERNAME=
CAMUNDA_QUEST_CAMUNDA_7_PASSWORD=
```

## MVP integration

- Health check via `GET /engine`.
- Clear connection status.
- Deploy resources via `POST /deployment/create`.
- Start a process via `POST /process-definition/key/{key}/start`.
- Correlate a message via `POST /message` using message name, business key, or correlation variables.
- Demonstrate the external-task fetch-and-lock, complete, BPMN-error, and failure lifecycle.
- Readable errors.
- No automatic engine installation.
- No hidden fallback pretending a live request succeeded.

## Safety

- Allow only the explicitly configured base URL.
- Apply timeouts.
- Limit uploaded BPMN file size.
- Parse XML defensively.
- Never log credentials.
- Never expose secrets to templates.
- Do not deserialize arbitrary Java objects returned as typed variables.

## Implemented adapter boundary

- The adapter is disabled unless `CAMUNDA_QUEST_CAMUNDA_7_ENABLED=true`.
- The configured base URL must use HTTP(S), contain a hostname, and contain no embedded credentials, query, or fragment.
- Only code-owned resource paths are appended to that base URL; callers cannot supply an outbound URL.
- HTTP redirects are rejected so a configured endpoint cannot redirect credentials or operations elsewhere.
- All calls use the configured timeout from 0.1 to 30 seconds; responses are capped at 2 MB.
- Basic credentials exist only in the outbound Authorization header. Upstream response bodies and network exception text are not included in public errors.
- Local variable input accepts only String, Integer, Long, Double, Boolean, and JSON scalar values. Camunda serialized Java `Object` variables are not accepted or deserialized.
- Deployment accepts one JSON-carried BPMN XML resource capped at 1,000,000 UTF-8 bytes, rejects DTD/entity declarations, requires a BPMN `definitions` root, and requires unique kebab-case process IDs.
- Outbound deployment is encoded as the multipart form expected by Camunda 7 REST.
- No background fetch loop is started. Fetch-and-lock is an explicit bounded learning API call.

## Official references

- [Camunda 7 Manual](https://docs.camunda.org/manual/latest/)
- [Camunda 7 REST API](https://docs.camunda.org/manual/7.24/reference/rest/)
- [Camunda 7 External Tasks](https://docs.camunda.org/manual/7.24/user-guide/process-engine/external-tasks/)
