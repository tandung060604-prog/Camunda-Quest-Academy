---
id: lesson-03-04
module_id: module-03
slug: event-based-gateway
title: Event-Based Gateway Races
order: 4
estimated_minutes: 15
objectives:
  - Explain event-based gateway races with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-03-03
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about event-based gateway races before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

An event-based gateway waits for one of several events; the first event wins and the other subscriptions are cancelled.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Wait for either a vendor response message or an SLA timer without testing process data.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Model the vendor-response versus timeout race and name both catch events.

## Summary

Event-Based Gateway Races is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
