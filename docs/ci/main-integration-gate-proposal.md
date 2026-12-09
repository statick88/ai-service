# Main integration gate — PROPOSED / FUTURE RULE

This is the [issue #20](https://github.com/statick88/ai-service/issues/20) future-rule specification and evidence map for PRs to `main`. It does
not configure branch protection, CI, feedback automation, auto-merge, or any
application/data/API setting. Current observations and historical receipts below
are evidence limits, not active enforcement.

## Decision and eligibility

A future gate may mark a PR *eligible for a human-authorized protected merge*
only when **every** required check and required test has trusted `SUCCESS` on
the exact final PR head and intended base, applicable technical/native/independent
proof is present, and the repository's actual protected-merge authority permits
it. Eligibility never authorizes auto-merge, administrator bypass, force-push,
budget reset, or manufactured consent.

`SUCCESS` from an arbitrary similarly named check is insufficient: retain the
public required-check identity and context provenance (event, repository, head,
base, source, and conclusion). CI green is neither approval nor business, data,
model, or API-contract validation.

| State | Future gate decision | Required recorded diagnostic and supported next action |
| --- | --- | --- |
| `SUCCESS` (all required) | Candidate only; apply the eligibility rule above. | Record exact head/base, required check/test identities, trusted run/job/step, and proof references; request authorized protected merge review. |
| `FAILURE` (including cancelled or timed out) | Block. | Record head/base, failed requirement, run/job/step, and short sanitized log; a contributor may make a reviewed fix and rerun the normal check. |
| `UNKNOWN` (unreadable or untrusted) | Block fail-closed. | Record head/base, requirement, unavailable/untrusted provenance, and missing proof; obtain readable trusted evidence through the normal channel. |
| `SKIPPED`, neutral, or omitted | Block for every required check or test; a non-required result cannot satisfy a required one. | Record head/base, expected requirement, observed conclusion and run/job/step; correct policy/workflow coverage under maintainer authority. |
| `MISSING` (required check absent) | Block. | Record head/base, missing public check identity and observed check set; restore/execute the required check through approved configuration work. |
| `NOT EXECUTED` (required test not run) | Block, even if another check is green. | Record head/base, test identity, run/job/step and proof missing; run the required test in its trusted normal job. |
| `PENDING` or `RUNNING` | Block pending a terminal trusted result. | Record head/base, requirement and current run/job/step; wait for completion or use the provider's supported cancellation diagnosis. |
| `STALE` or `WRONGHEAD` | Block. | Record expected and observed head/base, requirement and run/job/step; rerun on the exact final PR head and intended base. |

Diagnostics must remain bounded and truthful: facts from records only, a short
sanitized log excerpt or explicit proof-missing statement, and no fake logs,
automatic patches, secrets, or permission escalation. Comments or suggestions
may use a human or separately trusted channel. Any future privileged feedback
must be isolated from untrusted PR execution; never expose a secret or write
token to PR code. No feedback bot is implemented by this proposal. An unavailable verifier or a
terminal provider outcome must not be retried, substituted, escalated, or given a
new budget; only an explicitly offered permitted continuation may be followed.

## Future safety constraints

Before implementation, authorized maintainers must read authenticated private
repository and branch-rule state. An inaccessible or missing policy is
`UNKNOWN` and blocks; it is not proof of a private-repository gateway. The
future design must avoid path-filter rules that leave a required check
indefinitely pending. Untrusted PR runs remain without secrets or write
permissions. Required checks alone may classify skipped results differently, so
this document does not claim that existing configuration implements this
fail-closed matrix.

A future implementation claim requires recorded evidence of the deployed rule,
its required identities/context, private-branch policy where applicable, and
observed merge outcomes for each blocking state. This documentation supplies no
such runtime proof.

## Current evidence and limits

The read-only snapshot observed a public repository, default `main`, required
`verify` from app `15368`, strict enforcement and administrator enforcement;
required peer reviews were `null`. It is a snapshot, not immutable historical
configuration proof, private-repository behavior proof, or proof that no human
technical review policy exists.

The pinned [CI source](https://github.com/statick88/ai-service/blob/b1f750758da45a219bca657d4aecfe74d6281152/.github/workflows/ci.yml)
has unconditional `pull_request` coverage (no path filters), `contents: read`,
pinned checkout `fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09`, and
`persist-credentials: false`. Its normal checks include Compose validation,
container lint/type/tests, runtime health, bounded failure logs, and always
cleanup. This supports source facts, not future gate enforcement.

| Receipt | What it supports | What remains NOT VERIFIED |
| --- | --- | --- |
| [Ruff failure](https://github.com/statick88/ai-service/actions/runs/48232761875/job/148060404087), head `4a9020719d8290b0c3aa96f24a742c094ca51794` | A real `verify` failure carried a Ruff `F401` path/line/removal suggestion. | A failed PR merge was rejected. |
| [PR 32 success](https://github.com/statick88/ai-service/actions/runs/48233550322/job/148063012928), head `1ff3cdd01cb1844781281242a4fe01daf9a0d57a` | After removing the diagnostic file, the final head had `verify` success. | Independent proof for unavailable #17; it remains blocked and is not retried, substituted, or escalated here. |
| [PR 33 success](https://github.com/statick88/ai-service/actions/runs/48240695258/job/148086732160), head `b859c6dd1665e1dcb06bde53481527901ff61ff6`; [main CI](https://github.com/statick88/ai-service/actions/runs/48241666061) | One authorized `verify` success merge reached protected main `b1f7507`; coordinator observed main CI success. | Rejection of skipped, missing, unknown, unexecuted, stale, or wrong-head attempts; private behavior. |

The latest #17 source is only one example that CI alone is insufficient; this
proposal makes no raw runtime-error claim and does not replace its unavailable
independent verifier.

## Acceptance mapping and verdicts

| Acceptance | Proposed design coverage | Runtime observation verdict |
| --- | --- | --- |
| S3: all required checks before eligibility; no auto-merge | Covered as proposed requirement by the eligibility rule and `SUCCESS` row. | NOT VERIFIED: no future gate or auto-merge prohibition is enforced by this document. |
| S4: failure/unknown/omitted/unexecuted block with record-based feedback | Covered as proposed requirement by the blocking rows and diagnostic rule. | NOT VERIFIED: no matrix enforcement or feedback bot exists; historical receipts do not test every blocking outcome. |
| S5: private rules, no path-filter pending, untrusted PR safety | Covered as proposed requirement by Future safety constraints and pinned source facts. | NOT VERIFIED: private rules and future protection behavior were not authenticated/tested; current public source is not proof. |

S1 is scheduling context only. S2 and S7 are honored: this remains a future
specification and evidence mapping, not configuration or enforcement work.
