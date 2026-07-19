---
id: lesson-11-03
module_id: module-11
slug: definition-versioning
title: Process Definition Versioning
order: 3
estimated_minutes: 15
objectives:
  - Explain process definition versioning with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-11-02
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about process definition versioning before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Each deployment may create a new definition version; new instances normally use the latest version while running instances stay on their original definition unless migrated.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Deploy version 2 for new requests while version 1 instances finish safely.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Plan compatibility for variables, messages, jobs, and external topics.

## Summary

Process Definition Versioning is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
