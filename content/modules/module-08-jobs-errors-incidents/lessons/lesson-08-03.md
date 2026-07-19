---
id: lesson-08-03
module_id: module-08
slug: async-job-executor
title: Async Continuations and Job Executor
order: 3
estimated_minutes: 15
objectives:
  - Explain async continuations and job executor with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-08-02
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about async continuations and job executor before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Async-before or async-after creates a transaction boundary and a job executed by the Job Executor outside the initiating call.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Place async-before on persistence to commit user-task completion before technical integration work.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Choose a transaction boundary and explain retry visibility.

## Summary

Async Continuations and Job Executor is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
