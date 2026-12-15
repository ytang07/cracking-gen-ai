# Evaluate the outcome, not just the answer

> An agent’s final message is one observation; the state it leaves behind is the result you need to evaluate.

A support agent says it changed a delivery address. Its reply sounds correct, but the order still has the old address. A review of the message alone would miss the failure.

An outcome evaluation checks whether the environment reached the required state. A trace records the steps taken along the way. Use both to check that the task was completed and understand how the agent got there.

## What the research contributes

[SWE-bench](https://arxiv.org/abs/2310.06770) frames software tasks around real repository issues and evaluates proposed changes using tests. The tests check execution results that a review of the patch's explanation alone would miss.

[τ-bench](https://arxiv.org/abs/2406.12045) studies agents interacting with users and tools under domain policies. It evaluates task success and reliability across repeated trials in those environments.

You can adapt these evaluation designs to your application. Benchmark scores alone do not establish its reliability: your tools, tasks, users, and failure costs differ.

## A small experiment you can run

Choose ten representative tasks from your application. For each, define a success check before running the agent: the right record changed, required tests passed, or a permitted action was completed.

Run each task multiple times with the same starting conditions. Record outcome success, disallowed actions, cost, and stop reason. Compare final-answer ratings with outcome checks. Investigate cases where the answer sounds successful but the state check fails.

Inspect the traces manually in your first iteration. Ten tasks can reveal failure modes, but they are too few for a precise production reliability estimate. Record the model version, tool setup, and evaluation conditions with your results so you can compare later runs.

## An open question

Which intermediate observations best predict eventual failure early enough to stop or escalate a run? Repeated tool errors might help, but some successful tasks require recovery. Test a proposed signal on held-out tasks and report both missed failures and unnecessary stops.

## Sources

- [SWE-bench: Can Language Models Resolve Real-World GitHub Issues?](https://arxiv.org/abs/2310.06770)
- [τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](https://arxiv.org/abs/2406.12045)

The small experiment and open question are local proposals, not reported results from these papers.

<!-- navigation:start -->
## Explore connected posts

**Topics:** `agent-loops`, `evaluation`, `reliability`

### Related reading

- [An agent is a feedback loop](../agent-feedback-loop/) — An agent becomes useful when it checks what happened and uses that evidence to decide what to do next.

<!-- navigation:end -->
