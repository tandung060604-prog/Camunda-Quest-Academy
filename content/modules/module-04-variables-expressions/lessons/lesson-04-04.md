---
id: lesson-04-04
module_id: module-04
slug: juel-conditions
title: Unified EL/JUEL Conditions
order: 4
estimated_minutes: 15
objectives:
  - Explain unified el/juel conditions with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-04-03
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about unified el/juel conditions before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Camunda 7 BPMN conditions commonly use Unified EL/JUEL-style expressions; nulls, coercion, and missing variables must be handled deliberately.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Use ${amount > 1000 && approved == true} on an exclusive gateway sequence flow.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Write two mutually exclusive conditions and state the null behavior.

## Summary

Unified EL/JUEL Conditions is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
