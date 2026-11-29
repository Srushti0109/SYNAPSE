# SYNAPSE – Agent Collaboration Module

## Overview

The Agent Collaboration Module is a part of SYNAPSE, a multi-agent AI system.

It provides the functionality required for specialist agents to work together, communicate, share findings, record decisions, and review claims.

The module is designed to integrate with the SYNAPSE Lead Agent and the main backend.

## Features

### 1. Specialist Agent Management
- Dynamically creates specialist agents.
- Assigns roles and tasks.
- Tracks agent status and outputs.
- Supports task dependencies.

### 2. Agent Communication
- Allows agents to exchange messages.
- Maintains communication history.
- Supports challenges and corrections between agents.

### 3. Shared Ledger
- Stores findings and claims.
- Records evidence and assumptions.
- Maintains decisions and disagreements.
- Tracks the status of records.

### 4. Reviewer Verification
- Reviews claims and their supporting evidence.
- Identifies missing or insufficient evidence.
- Requests corrections.
- Limits correction requests to two rounds.
- Records final review statuses such as verified, corrected, needs_verification, and unverified.

Note: The current reviewer module records review decisions; it does not independently verify external sources.

### 5. Execution Records
- Records actions performed during a task.
- Stores agent names, task IDs, details, and timestamps.
- Provides task-wise and agent-wise execution history.

## Project Structure

```text
SYNAPSE/
│
└── agent_collaboration/
    ├── specialist_agents.py
    ├── agent_communication.py
    ├── shared_ledger.py
    ├── reviewer_verification.py
    ├── execution_records.py
    └── workflow.py
```

## Technologies

- Python
- Object-Oriented Programming
- Python Standard Library

## How to Run

Run the following command from the SYNAPSE project root directory:

```bash
python -m agent_collaboration.workflow
```

This executes the sample collaboration workflow.

## Workflow

1. Specialist agents are created and assigned tasks.
2. Agents submit findings to the shared ledger.
3. Agents exchange information and messages.
4. The reviewer examines submitted claims and evidence.
5. The reviewer can request corrections.
6. Execution records capture the workflow activities.
7. A structured result is produced.

## Current Implementation

The current workflow is a demonstration using sample agent outputs.

It uses in-memory storage, so records are not permanently saved after the program exits.

Integration with the main SYNAPSE backend and actual AI-powered specialist agents will be completed as part of the overall project integration.

## Purpose

The purpose of this module is to support collaboration, communication, review, and accountability between dynamically created AI specialist agents in SYNAPSE.