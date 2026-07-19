---
id: lesson-05-05
module_id: module-05
slug: form-validation-escalation
title: Validation and Escalation
order: 5
estimated_minutes: 15
objectives:
  - Explain validation and escalation with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-05-04
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about validation and escalation before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Client validation improves usability, but authoritative validation and escalation policy must remain server or process controlled.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Require a rejection reason on completion and trigger an SLA escalation timer when review remains open.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Define three validation rules and a non-punitive escalation path.

## Summary

Validation and Escalation is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
