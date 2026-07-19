---
id: lesson-03-05
module_id: module-03
slug: gateway-deadlocks
title: Gateway Deadlocks and Safe Joins
order: 5
estimated_minutes: 15
objectives:
  - Explain gateway deadlocks and safe joins with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-03-04
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about gateway deadlocks and safe joins before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Splitting with one gateway type and joining with incompatible assumptions can leave tokens waiting forever.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

An XOR split followed by a parallel join deadlocks because only one incoming branch can ever receive a token.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Review a mixed gateway pair and replace the unsafe join with semantics that match activation.

## Summary

Gateway Deadlocks and Safe Joins is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
