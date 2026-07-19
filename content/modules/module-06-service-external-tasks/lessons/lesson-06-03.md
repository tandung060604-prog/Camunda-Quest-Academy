---
id: lesson-06-03
module_id: module-06
slug: fetch-lock-complete
title: Fetch, Lock, and Complete
order: 3
estimated_minutes: 15
objectives:
  - Explain fetch, lock, and complete with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-06-02
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about fetch, lock, and complete before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

A worker fetches and locks tasks with its worker ID and duration, performs idempotent work, then completes with the same worker ID.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

academy_worker locks persist-request for ten seconds and completes it with persistenceId.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Write the lifecycle including what happens when the lock expires.

## Summary

Fetch, Lock, and Complete is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
