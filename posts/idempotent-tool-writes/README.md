# Retries need an operation identity

> A retry should repeat the same intended operation, not create a second one.

An agent asks a payment tool to issue a refund. The request times out. Did the refund fail, or did it succeed while the response was lost? A timeout alone cannot answer that question.

Retrying with a fresh request can issue another refund. An idempotency key identifies one intended operation so a service can recognize repeated attempts and avoid repeating its effect.

## The application pattern

Create an operation record in your application before sending the write. It should contain a stable ID, the intended action and arguments, and a status such as `pending`, `confirmed`, or `unknown`.

Send the stable ID as the service’s idempotency key and reuse it when retrying the same operation. Store the result when the service confirms completion. If the response is lost, reconcile through a status lookup or retry using the same key according to the service’s contract.

```text
operation = persist_new_intent(action="refund", arguments=refund)
result = refund_api(refund, idempotency_key=operation.id)

if result.confirmed:
    mark_confirmed(operation.id, result.reference)
else:
    mark_unknown(operation.id)
    schedule_reconciliation(operation.id)
```

The application must also distinguish a retry from a new intent. Map a stable task/action identity to the existing operation record, with a uniqueness constraint, so concurrent workers cannot each create an operation for the same intent. Do not let the model invent a new key after an error. Reusing a key with changed arguments is also unsafe; keep the recorded payload fixed.

## When to use it

Use this for external writes such as payments, record creation, or job submission when the downstream service supports deduplication. Read the service’s retention period, payload-matching rules, and error behavior. A key is useful only within that contract.

If a service has no idempotency or status lookup, a local record cannot guarantee a single external effect after a crash. Report the uncertain result for reconciliation before retrying. You still need authorization and limits on allowed actions.

Start by simulating “write succeeded, response lost.” Your system should recover the same operation without creating another effect.

## Sources

- [Stripe: Idempotent requests](https://docs.stripe.com/api/idempotent_requests) documents one service’s concrete contract. The operation-record design here is a broader application recommendation.

<!-- navigation:start -->
## Explore connected posts

**Topics:** `idempotency`, `reliability`, `tool-use`

### Related reading

- [A budgeted agent loop](../budgeted-agent-loop/) — Give an agent a finish condition and a budget before giving it another tool.

<!-- navigation:end -->
