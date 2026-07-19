---
id: lesson-04-01
module_id: module-04
slug: process-variables
title: Typed Process Variables
order: 1
estimated_minutes: 15
objectives:
  - Explain typed process variables with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-03-05
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about typed process variables before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Camunda 7 REST variables carry a value and may carry an explicit type; names and types form part of the process contract.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Start purchase-approval with amount as Integer, requester as String, and urgent as Boolean.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Create a typed variable contract and reject ambiguous string-encoded numbers.

## Summary

Typed Process Variables is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
