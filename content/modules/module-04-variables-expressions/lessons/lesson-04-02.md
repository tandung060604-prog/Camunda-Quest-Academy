---
id: lesson-04-02
module_id: module-04
slug: variable-scope
title: Process and Local Scope
order: 2
estimated_minutes: 15
objectives:
  - Explain process and local scope with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-04-01
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about process and local scope before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Process variables are visible broadly in an instance; local variables belong to a specific execution or task scope and can shadow wider values.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Keep requestId at process scope and a worker retryNote local to one external task completion.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Choose scope for six fields and explain one shadowing risk.

## Summary

Process and Local Scope is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
