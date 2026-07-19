---
id: lesson-03-01
module_id: module-03
slug: exclusive-gateway
title: Exclusive Gateway Decisions
order: 1
estimated_minutes: 15
objectives:
  - Explain exclusive gateway decisions with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-02-01
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about exclusive gateway decisions before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

An exclusive gateway selects exactly one outgoing sequence flow from data conditions, with a default flow for unmatched input.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Route a purchase request to manager approval or direct rejection using ordered conditions and a default path.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Define mutually exclusive amount and risk conditions, then identify the default route.

## Summary

Exclusive Gateway Decisions is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
