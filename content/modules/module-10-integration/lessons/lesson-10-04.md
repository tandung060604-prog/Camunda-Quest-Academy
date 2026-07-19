---
id: lesson-10-04
module_id: module-10
slug: auth-timeout-secrets
title: Authentication, Timeout, and Secrets
order: 4
estimated_minutes: 15
objectives:
  - Explain authentication, timeout, and secrets with accurate Camunda 7 terminology.
  - Apply the concept to Smart Lab Purchase Approval.
prerequisites:
  - lesson-10-03
xp_reward: 20
required: true
---
## Story

The Smart Lab team must make a design choice about authentication, timeout, and secrets before its workflow can be reviewed and operated safely.

## Objectives

- Explain the execution meaning instead of relying on diagram appearance.
- Produce one testable design decision for the purchase-approval process.

## Concept

Basic credentials belong only in protected environment configuration and outbound headers; timeouts and sanitized errors prevent hangs and leaks.

## Everyday Example

Treat the process like a tracked delivery: each handoff needs an owner, a rule, and evidence that the expected state was reached.

## Camunda Example

Configure local .env, reject redirects, and never display the password or upstream error body.

## Knowledge Check

State what the engine or worker must observe, and identify one superficially similar choice with different semantics.

## Challenge

Threat-model credential logging, redirect, timeout, and fake-success risks.

## Summary

Authentication, Timeout, and Secrets is reliable when its meaning, data contract, failure behavior, and verification evidence are all explicit.
