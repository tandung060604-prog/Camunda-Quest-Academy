---
id: lesson-05-01
module_id: module-05
slug: user-task
title: User Task Lifecycle
order: 1
estimated_minutes: 15
objectives:
  - Explain user task lifecycle with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-04-05
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about user task lifecycle before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

A user task creates human work that waits in runtime state until an authorized user completes it, often through Tasklist.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Manager Approval appears in Tasklist and the token waits until the task is completed.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Define created, claimed, completed, and cancelled states for manager approval.

## Summary

User Task Lifecycle is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
