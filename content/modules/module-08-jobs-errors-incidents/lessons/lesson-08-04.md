---
id: lesson-08-04
module_id: module-08
slug: retry-strategies
title: Job and External Task Retries
order: 4
estimated_minutes: 15
objectives:
  - Explain job and external task retries with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-08-03
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about job and external task retries before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Engine jobs and external tasks have different execution ownership but both need bounded retry policy and observable failure details.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Use exponential operational delay for a transient vendor outage and stop after a documented limit.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Design retries for transient and permanent failures separately.

## Summary

Job and External Task Retries is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
