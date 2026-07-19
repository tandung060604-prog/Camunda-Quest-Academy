---
id: lesson-07-02
module_id: module-07
slug: message-events
title: Message Events
order: 2
estimated_minutes: 15
objectives:
  - Explain message events with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-07-01
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about message events before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Message events represent named communication and create or consume subscriptions at start, intermediate catch, boundary, or throw positions.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

vendor-response arrives at an intermediate catch event after the request is sent.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Name a message once and map sender, receiver, and subscription timing.

## Summary

Message Events is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
