---
id: lesson-10-02
module_id: module-10
slug: deployment-start
title: Deployment and Process Start
order: 2
estimated_minutes: 15
objectives:
  - Explain deployment and process start with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-10-01
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about deployment and process start before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Deployment is multipart BPMN data; starting by definition key uses typed variables and an optional business key.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Deploy purchase-approval.bpmn then POST process-definition/key/purchase-approval/start.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Map deployment response IDs and start-instance evidence.

## Summary

Deployment and Process Start is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
