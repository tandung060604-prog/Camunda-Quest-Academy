---
id: lesson-03-02
module_id: module-03
slug: parallel-gateway
title: Parallel Gateway Synchronization
order: 2
estimated_minutes: 15
objectives:
  - Explain parallel gateway synchronization with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-03-01
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about parallel gateway synchronization before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

A parallel split activates every outgoing branch; a matching join waits for a token from every active incoming branch.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Request finance review and compliance screening concurrently, then synchronize before vendor contact.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Draw the split and join and explain what each incoming token represents.

## Summary

Parallel Gateway Synchronization is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
