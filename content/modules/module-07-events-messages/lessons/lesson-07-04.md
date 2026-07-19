---
id: lesson-07-04
module_id: module-07
slug: boundary-events
title: Boundary Event Semantics
order: 4
estimated_minutes: 15
objectives:
  - Explain boundary event semantics with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-07-03
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about boundary event semantics before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Interrupting boundary events cancel their attached activity; non-interrupting events create another path while the activity continues.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

An interrupting timeout ends manager review, while a non-interrupting reminder leaves it active.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Compare interrupting escalation and non-interrupting reminder outcomes.

## Summary

Boundary Event Semantics is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
