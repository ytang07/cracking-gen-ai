# A budgeted agent loop

> Give an agent a finish condition and a budget before giving it another tool.

An agent loop repeatedly chooses an action and observes its result. A budget limits the work it can perform: elapsed time, model calls, tool calls, or cost. A finish condition describes the evidence that the task succeeded.

Enforce both in the controller, the code running the loop. A prompt that says “don’t spend too much” gives the controller no measurable limit.

## Blueprint

Inputs: a task, allowed tools, a deadline, and maximum model and tool calls. Output: `completed`, `stopped`, or `blocked`, with supporting evidence. This is pseudocode; the model and tool adapters must enforce the supplied timeout.

```text
state = observations_for(task)
model_calls = 0
tool_calls = 0

while time_now() < deadline and model_calls < max_model_calls:
    if verified_success(state):
        return completed(evidence=state)

    model_calls += 1
    decision = choose_next(state, timeout=remaining_time(deadline))

    if decision.kind == "finish":
        if verified_success(state):
            return completed(evidence=state)
        return blocked("finish claim lacks success evidence", state)

    if decision.kind == "ask_for_input":
        return blocked(decision.question, state)

    if not valid_allowed_call(decision, allowed_tools):
        return blocked("invalid or disallowed tool call", state)

    if tool_calls >= max_tool_calls or time_now() >= deadline:
        break

    tool_calls += 1
    result = execute(decision, timeout=remaining_time(deadline))
    state = record(state, decision, result)

if verified_success(state):
    return completed(evidence=state)
return stopped("budget exhausted", evidence=state)
```

Every attempted tool call consumes budget, including failed calls. `record` keeps failures as observations. Convert model and tool errors into explicit outcomes in your implementation, and count retries against the same budget.

## When to use it

Use this loop for a coding agent or support assistant with a small tool set. Define `verified_success` for your application: a passing targeted test, a confirmed record update, or a check against a user-defined requirement. Tasks that need human judgment should return a result for review before claiming success.

Deadlines only work if underlying calls can time out. An external write may still finish after a client times out; cancelling a call does not undo it. Add operation identities before enabling retries for writes.

Record the counters and structured stop reasons so you can debug failed runs and decide whether a larger budget would help.

## Sources

- [ReAct](https://arxiv.org/abs/2210.03629) motivates interleaving reasoning and action. Budget enforcement and this controller are local design recommendations, not an implementation from that paper.

<!-- navigation:start -->
## Explore connected posts

**Topics:** `agent-loops`, `budgets`, `tool-use`

### Prerequisites

- [An agent is a feedback loop](../agent-feedback-loop/) — An agent becomes useful when it checks what happened and uses that evidence to decide what to do next.

### Related reading

- [Retries need an operation identity](../idempotent-tool-writes/) — A retry should repeat the same intended operation, not create a second one.
- [Give a skill an activation boundary](../skill-activation-boundary/) — Reusable instructions work better when they say when to activate, what to produce, and when to stop.

<!-- navigation:end -->
