---
id: lesson-03-03
module_id: module-03
slug: inclusive-gateway
title: Inclusive Gateway Activation
order: 3
estimated_minutes: 15
objectives:
  - Explain inclusive gateway activation with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-03-02
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about inclusive gateway activation before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

An inclusive split activates every condition that evaluates true, while its join synchronizes only branches activated for that instance.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Run finance, legal, and security checks only when their independent thresholds apply.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

List three overlapping conditions and show which branches join for two sample requests.

## Summary

Inclusive Gateway Activation is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
