---
id: lesson-06-02
module_id: module-06
slug: external-task-topic
title: External Task Topics
order: 2
estimated_minutes: 15
objectives:
  - Explain external task topics with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-06-01
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about external task topics before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

An external service task creates work under a stable topic that independent workers fetch through REST.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Publish persist-request so a Python learning worker can fetch it without embedding Python in the Java engine.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Name topics by business capability and document their variable contract.

## Summary

External Task Topics is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
