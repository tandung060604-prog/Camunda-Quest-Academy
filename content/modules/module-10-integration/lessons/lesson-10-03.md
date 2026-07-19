---
id: lesson-10-03
module_id: module-10
slug: rest-message-external
title: Message and External Task REST
order: 3
estimated_minutes: 15
objectives:
  - Explain message and external task rest with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-10-02
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about message and external task rest before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Message correlation, fetch-and-lock, complete, BPMN error, and failure use distinct Camunda 7 REST resources and contracts.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Correlate vendor-response and handle persist-request with academy_worker.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Create a request table with endpoint, required identifiers, and success status.

## Summary

Message and External Task REST is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
