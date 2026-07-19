---
id: lesson-05-02
module_id: module-05
slug: task-assignment
title: Assignees and Candidates
order: 2
estimated_minutes: 15
objectives:
  - Explain assignees and candidates with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-05-01
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about assignees and candidates before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

An assignee owns a task, while candidate users or groups may discover and claim it; authorization and business routing remain explicit concerns.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Make finance-approvers a candidate group and assign the task to the user who claims it.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Choose assignment rules without hard-coding one employee name.

## Summary

Assignees and Candidates is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
