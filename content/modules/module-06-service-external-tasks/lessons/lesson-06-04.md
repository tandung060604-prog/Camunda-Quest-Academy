---
id: lesson-06-04
module_id: module-06
slug: bpmn-error-failure
title: BPMN Error versus Failure
order: 4
estimated_minutes: 15
objectives:
  - Explain bpmn error versus failure with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-06-03
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about bpmn error versus failure before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

A BPMN error is a modeled business outcome caught by error events; failure reports a technical problem, retries, and retry timeout.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Report supplier-rejected as BPMN error but database-unavailable as failure with retries.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Classify six outcomes and justify modeled versus technical handling.

## Summary

BPMN Error versus Failure is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
