---
id: lesson-04-03
module_id: module-04
slug: input-output-mapping
title: Input and Output Mapping
order: 3
estimated_minutes: 15
objectives:
  - Explain input and output mapping with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-04-02
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about input and output mapping before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Mappings create explicit activity inputs and control which results return to the parent scope, reducing accidental coupling.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Map amount and currency into a scoring activity and map only riskClass back out.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Specify a minimal input/output boundary for vendor scoring.

## Summary

Input and Output Mapping is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
