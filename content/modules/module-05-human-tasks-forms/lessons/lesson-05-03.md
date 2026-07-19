---
id: lesson-05-03
module_id: module-05
slug: claim-delegate-resolve
title: Claim, Delegate, and Resolve
order: 3
estimated_minutes: 15
objectives:
  - Explain claim, delegate, and resolve with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-05-02
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about claim, delegate, and resolve before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Claim assigns unowned candidate work; delegation transfers work for help and resolve returns a delegated task to its owner before completion.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

A manager delegates a complex request to procurement, which resolves it back after review.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Describe when claim, delegate, resolve, and complete are legal.

## Summary

Claim, Delegate, and Resolve is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
