---
id: lesson-09-01
module_id: module-09
slug: dmn-structure
title: DMN Inputs, Outputs, and Rules
order: 1
estimated_minutes: 15
objectives:
  - Explain dmn inputs, outputs, and rules with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-08-05
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about dmn inputs, outputs, and rules before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

A decision table maps named input expressions through ordered rules to explicit output clauses.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Evaluate amount and risk to produce decision and reviewerGroup.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Define typed inputs and outputs before adding rules.

## Summary

DMN Inputs, Outputs, and Rules is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
