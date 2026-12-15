# An agent is a feedback loop

> An agent becomes useful when it checks what happened and uses that evidence to decide what to do next.

A language model can suggest an action. An agent runs that action through a tool and checks whether its plan worked. The result gives it evidence to correct its course and decide whether another action is needed. This forms a feedback loop: choose, act, observe, update.

![Choose an action, act through a tool, observe the result, and update before choosing again.](assets/feedback-loop.svg)

## Example: fixing a failing test

Suppose a developer asks an agent to repair a parser.

1. The agent runs the failing test and reads the error.
2. It inspects the relevant code and proposes a small change.
3. It applies the change and runs the test again.
4. It uses the result to finish, revise the change, or report a blocker.

The agent needs the test result to support its claim that “I fixed the parser”.

Three questions help define the loop: What do I know? What can I do? What would show that I'm done? The last question gives the loop a stopping condition. Without one, the agent can keep taking steps after they stop helping the task.

## When to use it

Use a feedback loop when the next useful step depends on information you cannot know in advance: a test failure, a search result, or the response to an API call. If every step is already known, a fixed workflow may be easier to understand and operate.

A test can miss a regression, and a successful API response can describe the wrong write. Along with feedback, the agent needs limits on its available tools, a budget for the loop, and a definition of success before execution.

Start with one tool call in a loop with an observable result and a clear finish condition. Check whether it completes the task before adding more autonomy.

## Sources

- [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) explores interleaving reasoning and actions. The three questions above are a local explanatory model, not a quotation from the paper.

<!-- navigation:start -->
## Explore connected posts

**Topics:** `agent-loops`, `tool-use`

### Follow-ups

- [A budgeted agent loop](../budgeted-agent-loop/) — Give an agent a finish condition and a budget before giving it another tool.

### Related reading

- [Evaluate the outcome, not just the answer](../outcome-evaluation/) — An agent’s final message is one observation; the state it leaves behind is the result you need to evaluate.

<!-- navigation:end -->
