---
id: lesson-00-01
module_id: module-00
slug: camunda-7-orientation
title: Camunda 7 and Workflow Orchestration
order: 1
estimated_minutes: 14
objectives:
  - Explain why a process engine coordinates work across people and systems.
  - Distinguish Simulation Mode from a live Camunda 7 Process Engine.
  - Identify the roles of Tasklist, Cockpit, and Admin.
prerequisites: []
xp_reward: 20
required: true
---
## Story

A university lab buys equipment through email, spreadsheets, and chat messages. Nobody can answer one simple question: *where is this request now?* A workflow engine gives the request an explicit route and durable state.

## Objectives

By the end of this lesson you can explain orchestration, name the main Camunda 7 runtime components, and tell whether an exercise is simulated or connected to a real engine.

## Concept

Camunda 7 executes BPMN process definitions in a **Process Engine**. A deployed model becomes a process definition; each started run is a process instance. The engine persists state when work waits for a person, timer, message, or external system.

This academy has two modes:

- **Simulation Mode** uses local Python logic to demonstrate tokens, variables, and routing. It is not a Camunda engine.
- **Live Camunda 7 Mode** is an optional REST adapter to a separately configured `engine-rest` endpoint. It remains disabled by default.

Camunda 7 web applications have different responsibilities:

- Tasklist lets people find, claim, and complete user tasks.
- Cockpit helps operators inspect process instances, failed jobs, and incidents.
- Admin manages users, groups, tenants, and authorizations when those features are configured.

Camunda 7.24 LTS is the final Camunda 7 minor line. A real project should understand its support lifecycle and migration options; this course focuses on mastering its established concepts accurately.

## Everyday Example

Think of an airport control tower. Pilots still fly aircraft and ground teams still load baggage, but the tower coordinates order, state, and exceptions. The process engine plays the coordination role without doing every business task itself.

## Camunda Example

The Smart Lab Purchase Approval process starts when a requester submits a purchase. It may wait in Tasklist for a manager, call an external task worker for persistence, wait for a vendor message, and expose a failed job or external-task incident for investigation.

## Knowledge Check

If this academy animates a token through a gateway without contacting `engine-rest`, the run is a simulation. Feedback should say which rule selected the path, but must never call the run a deployed Camunda process instance.

## Challenge

Classify each action as learner work, business work, or operational work:

1. A manager approves a request in Tasklist.
2. Cockpit shows a job with zero retries.
3. The academy predicts the next token position locally.

Then explain which actions require a real Camunda 7 engine.

## Summary

Camunda 7 coordinates durable BPMN process instances. Tasklist serves human work, Cockpit serves operations, and this academy's Simulation Mode teaches the concepts without installing or pretending to be the engine.
