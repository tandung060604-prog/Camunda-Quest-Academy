---
id: lesson-07-05
module_id: module-07
slug: timeout-paths
title: Explicit Timeout Paths
order: 5
estimated_minutes: 15
objectives:
  - Explain explicit timeout paths with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-07-04
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about explicit timeout paths before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Timeout is a modeled business outcome when the business expects it, not automatically a technical incident.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Vendor silence reaches timed_out and records the reason instead of pretending persistence failed.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Separate timeout, business rejection, and technical connection failure in a test table.

## Summary

Explicit Timeout Paths is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
