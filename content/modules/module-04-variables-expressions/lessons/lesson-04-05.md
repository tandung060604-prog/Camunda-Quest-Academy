---
id: lesson-04-05
module_id: module-04
slug: dmn-feel-boundary
title: JUEL and FEEL Boundaries
order: 5
estimated_minutes: 15
objectives:
  - Explain juel and feel boundaries with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-04-04
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about juel and feel boundaries before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

BPMN engine expressions and delegate expressions use Unified EL/JUEL conventions, while DMN inputs and unary tests use FEEL semantics.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Keep ${...} on BPMN sequence flows and use [1000..5000] or > 1000 inside a DMN table.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Classify six expressions by JUEL, FEEL, or unsupported simulator scope.

## Summary

JUEL and FEEL Boundaries is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
