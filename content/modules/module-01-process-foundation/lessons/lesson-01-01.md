---
id: lesson-01-01
module_id: module-01
slug: discover-as-is-to-be
title: Discover the As-Is and Design the To-Be
order: 1
estimated_minutes: 16
objectives:
  - Define a useful process boundary and outcome.
  - Separate actors, systems, happy paths, and exception paths.
  - Turn observed As-Is pain into measurable To-Be goals.
prerequisites:
  - lesson-00-01
xp_reward: 20
required: true
---
## Story

Smart Lab purchase requests currently begin in chat, move to a spreadsheet, and sometimes disappear while waiting for a quotation. Modeling immediately would encode guesses, so the team first discovers the real work.

## Objectives

You will identify the trigger, final business outcome, participants, handoffs, rules, delays, and exceptions before selecting BPMN elements.

## Concept

The **As-Is** describes how work actually happens today, including workarounds and failure paths. The **To-Be** describes a deliberate future process with clear ownership and measurable improvement.

A strong process boundary names:

- the trigger that creates one process instance;
- the outcome that makes the instance complete;
- actors and systems inside the boundary;
- information entering and leaving;
- important exceptions, not only the happy path.

Avoid boundaries such as “handle purchasing” because they hide start and end conditions. “From submitted lab purchase request to requester notification with a persisted decision” is testable.

## Everyday Example

Before redesigning a restaurant kitchen, observe how orders enter, who prepares each part, where tickets wait, and how unavailable ingredients are handled. A polished future diagram is useless if it ignores the actual bottleneck.

## Camunda Example

For Smart Lab Purchase Approval, actors include requester, manager, finance, vendor, and automated persistence/notification services. The happy path ends with an approved purchase and notification. Rejection, vendor timeout, invalid data, and technical persistence failure are distinct paths.

## Knowledge Check

“Manager responds slowly” is an observation. “Escalate after two business days and expose elapsed approval time” is a measurable To-Be requirement. Feedback should distinguish a symptom from an implementable requirement.

## Challenge

Write one sentence each for the trigger, successful outcome, rejected outcome, timeout outcome, and out-of-scope work for Smart Lab Purchase Approval.

## Summary

Discover the real process before automating it. Explicit boundaries, actors, outcomes, and exceptions make later BPMN choices defensible and testable.
