# Post catalog

Generated from post metadata. Edit posts, then run `python3 scripts/catalog.py build`.

## By type

### Mental models

- [An agent is a feedback loop](../posts/agent-feedback-loop/) — An agent becomes useful when it checks what happened and uses that evidence to decide what to do next.

### Skill commentary

- [Give a skill an activation boundary](../posts/skill-activation-boundary/) — Reusable instructions work better when they say when to activate, what to produce, and when to stop.

### Pseudocode blueprints

- [A budgeted agent loop](../posts/budgeted-agent-loop/) — Give an agent a finish condition and a budget before giving it another tool.

### Production patterns

- [Retries need an operation identity](../posts/idempotent-tool-writes/) — A retry should repeat the same intended operation, not create a second one.

### Research

- [Evaluate the outcome, not just the answer](../posts/outcome-evaluation/) — An agent’s final message is one observation; the state it leaves behind is the result you need to evaluate.

## By topic

| Topic | Posts |
| --- | --- |
| `agent-loops` | [An agent is a feedback loop](../posts/agent-feedback-loop/), [A budgeted agent loop](../posts/budgeted-agent-loop/), [Evaluate the outcome, not just the answer](../posts/outcome-evaluation/) |
| `budgets` | [A budgeted agent loop](../posts/budgeted-agent-loop/) |
| `evaluation` | [Evaluate the outcome, not just the answer](../posts/outcome-evaluation/) |
| `idempotency` | [Retries need an operation identity](../posts/idempotent-tool-writes/) |
| `instructions` | [Give a skill an activation boundary](../posts/skill-activation-boundary/) |
| `reliability` | [Retries need an operation identity](../posts/idempotent-tool-writes/), [Evaluate the outcome, not just the answer](../posts/outcome-evaluation/) |
| `skills` | [Give a skill an activation boundary](../posts/skill-activation-boundary/) |
| `tool-use` | [An agent is a feedback loop](../posts/agent-feedback-loop/), [A budgeted agent loop](../posts/budgeted-agent-loop/), [Retries need an operation identity](../posts/idempotent-tool-writes/), [Give a skill an activation boundary](../posts/skill-activation-boundary/) |

## By source

| Source ID | Primary source | Posts |
| --- | --- | --- |
| `anthropic-skills` | [Anthropic skills repository](<https://github.com/anthropics/skills>) | [Give a skill an activation boundary](../posts/skill-activation-boundary/) |
| `react` | [ReAct: Synergizing Reasoning and Acting in Language Models](<https://arxiv.org/abs/2210.03629>) | [An agent is a feedback loop](../posts/agent-feedback-loop/), [A budgeted agent loop](../posts/budgeted-agent-loop/) |
| `stripe-idempotency` | [Stripe: Idempotent requests](<https://docs.stripe.com/api/idempotent_requests>) | [Retries need an operation identity](../posts/idempotent-tool-writes/) |
| `swe-bench` | [SWE-bench: Can Language Models Resolve Real-World GitHub Issues?](<https://arxiv.org/abs/2310.06770>) | [Evaluate the outcome, not just the answer](../posts/outcome-evaluation/) |
| `tau-bench` | [τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](<https://arxiv.org/abs/2406.12045>) | [Evaluate the outcome, not just the answer](../posts/outcome-evaluation/) |
