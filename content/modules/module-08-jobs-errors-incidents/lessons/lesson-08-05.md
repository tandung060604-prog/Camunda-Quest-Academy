---
id: lesson-08-05
module_id: module-08
slug: cockpit-incidents
title: Cockpit Incident Resolution
order: 5
estimated_minutes: 15
objectives:
  - Explain cockpit incident resolution with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-08-04
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about cockpit incident resolution before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Incidents expose failed execution requiring operator investigation; resolution fixes the cause, adjusts state if authorized, and retries deliberately.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Inspect error details, restore database access, set retries, and confirm token progression in Cockpit.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Write a runbook with evidence, action, authorization, and verification.

## Summary

Cockpit Incident Resolution is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
