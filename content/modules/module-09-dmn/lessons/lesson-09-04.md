---
id: lesson-09-04
module_id: module-09
slug: business-rule-task
title: Business Rule Task Integration
order: 4
estimated_minutes: 15
objectives:
  - Explain business rule task integration with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-09-03
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about business rule task integration before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

A BPMN Business Rule Task invokes a deployed decision by stable key and maps decision results back to process variables.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Call purchase-approval-decision and map decision to the following gateway.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Specify decision key, input mapping, result mapping, and no-result behavior.

## Summary

Business Rule Task Integration is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
