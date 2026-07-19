---
id: lesson-06-05
module_id: module-06
slug: worker-idempotency
title: Worker Idempotency and Locks
order: 5
estimated_minutes: 15
objectives:
  - Explain worker idempotency and locks with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-06-04
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about worker idempotency and locks before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

At-least-once delivery and lock expiry mean a worker must use business idempotency keys and choose a realistic lock duration.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Persist request REQ-001 once even if a retry fetches the same external task after a timeout.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Design an idempotency key, safe retry, and lock-extension rule.

## Summary

Worker Idempotency and Locks is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
