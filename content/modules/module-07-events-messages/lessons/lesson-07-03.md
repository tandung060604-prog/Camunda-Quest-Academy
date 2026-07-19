---
id: lesson-07-03
module_id: module-07
slug: message-correlation
title: Message Correlation
order: 3
estimated_minutes: 15
objectives:
  - Explain message correlation with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-07-02
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about message correlation before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Correlation uses message name plus business key, process instance ID, or typed correlation variables to select the intended subscription.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Correlate vendor-response with business key REQ-001 and vendorId V-42.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Design a correlation key that remains stable across retries.

## Summary

Message Correlation is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
