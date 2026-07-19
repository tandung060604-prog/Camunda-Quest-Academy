---
id: lesson-09-02
module_id: module-09
slug: hit-policies
title: DMN Hit Policies
order: 2
estimated_minutes: 15
objectives:
  - Explain dmn hit policies with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-09-01
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about dmn hit policies before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

FIRST returns the first matching rule, UNIQUE requires at most one, and COLLECT returns every matching result with optional aggregation.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Use UNIQUE for non-overlapping approval bands and COLLECT for applicable controls.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Choose a hit policy and prove the rule set satisfies it.

## Summary

DMN Hit Policies is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
