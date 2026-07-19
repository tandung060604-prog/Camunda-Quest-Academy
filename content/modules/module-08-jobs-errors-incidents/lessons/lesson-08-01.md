---
id: lesson-08-01
module_id: module-08
slug: business-technical-errors
title: Business and Technical Errors
order: 1
estimated_minutes: 15
objectives:
  - Explain business and technical errors with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-07-05
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about business and technical errors before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Business errors are expected domain outcomes; technical errors mean execution could not perform the intended work.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Credit rejected is business; database unavailable is technical.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Classify outcomes by whether the business understands and models them.

## Summary

Business and Technical Errors is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
