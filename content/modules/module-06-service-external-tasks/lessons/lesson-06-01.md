---
id: lesson-06-01
module_id: module-06
slug: java-delegate
title: Java Delegate Concepts
order: 1
estimated_minutes: 15
objectives:
  - Explain java delegate concepts with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-05-05
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about java delegate concepts before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

A Java Delegate runs inside the Camunda 7 engine application transaction and is commonly referenced by class or delegate expression.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

A delegate expression invokes a managed bean to enrich an internal request in the engine runtime.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Decide whether a tightly coupled internal operation belongs in a delegate.

## Summary

Java Delegate Concepts is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
