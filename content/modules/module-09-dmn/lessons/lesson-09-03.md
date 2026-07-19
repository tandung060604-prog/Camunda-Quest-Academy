---
id: lesson-09-03
module_id: module-09
slug: feel-unary-tests
title: FEEL Unary Tests
order: 3
estimated_minutes: 15
objectives:
  - Explain feel unary tests with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-09-02
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about feel unary tests before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

DMN input entries use FEEL unary tests such as comparisons, intervals, lists, and wildcard according to engine support.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Use <= 1000, [1000..5000], and - for amount bands.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Write non-overlapping tests and boundary cases.

## Summary

FEEL Unary Tests is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
