# B3 W2 implementation report

**Blocked before implementation** on 2026-12-06 UTC at `287ddedf57da8eb9b7fe25d537e0d1ab86fc1b8b`. The first unmet prerequisite was writer custody before exclusive B3 store creation. W2 stopped at the requested contract checkpoint. There is no completion commit.

## Owner inputs

1. **C01 storage and B03/B04 recovery.** W1 assigns the deployment owner the distinct OS writer identity, private DB/artifact root, controlled executable and archived-writer positive control. This task supplied a build scratch root. Inspection showed that the implementer runs as UID 1000 (`cosmo`) and that scratch has mode 0700 under the same UID. These observations establish no restriction on which executable that identity can launch. No owner provisioning record identifying the qualified deployment was supplied. The missing binding matters before fresh creation and again when a read-only rollback error would authorize one writable probe of the original file. To resume, supply the provisioned writer/root and launch controls, the archive control under its ordinary identity, and the trusted store-identity record arrangement for reopen. [Custody and recovery procedure](w1-contract.md#L38-L44) · [Owner assignment](w1-contract.md#L320)
2. **B01–B05 paid admission.** W1 freezes the operator record fields and leaves its deployment binding open. The producer currently accepts a grant in the request and clones it into the listener budget. The grant supplies only one of the two ceiling operands. For B01, grant = 250000 and raw operator inputs = 300000 and 400000 produce the same effective ceiling. Reconstructing the raw input from the grant would make that retry check impossible. To resume, identify the trusted deployment principal and how the ordinary producer obtains its independently supplied per-order record, bound to installation, database, order and lifecycle. [W1 spending-cap disposition](w1-contract.md#L321) · [Producer request and listener construction](../../../crates/foundry/src/isolation/dispatch.rs#L21-L32) · [Admission call site](../../../crates/foundry/src/isolation/dispatch.rs#L216-L228)

## Oracle results

| Row | Frozen target and exact test name | Status | Unmeasured observation |
|---|---|---|---|
| C01 storage | `b3_storage::c01_storage` | BLOCKED / NOT-RUN | Archive OS exclusion, format refusal, positive legacy controls, bootstrap cuts, schema and reopen integrity |
| B01 | `b3_budget::b01` | BLOCKED / NOT-RUN | Two settled calls, raw-ceiling collision, scope and zero-send inspection |
| B02 | `b3_budget::b02` | BLOCKED / NOT-RUN | Competing handles, duplicate denial, changed-limit retry and first money stop |
| B03 | `b3_budget::b03` | BLOCKED / NOT-RUN | Reservation and broker cuts, retained hold after broker-only actual, interrupted settlement COMMIT and external hot-journal recovery evidence |
| B04 | `b3_budget::b04` | BLOCKED / NOT-RUN | Four-key settlement, authority and delivery cuts, conflict stop and atomic settlement outcomes on reopen |
| B05 | `b3_budget::b05` | BLOCKED / NOT-RUN | Durable run consumption, independent engine limits, call exhaustion, zero-call work and arithmetic denials |

## Test counts

Zero Cargo invocations and zero tests executed. The observed totals are 0 passed and 0 failed. All lanes below are **NOT-RUN**. There are no harness exit codes, ignore/filter counts, broker traces or restart observations. No unrelated test failure occurred. [Frozen commands](w1-contract.md#command-inventory-and-implementation-boundaries)

| Lane | Targets or selectors |
|---|---|
| W2 storage and budget | `b3_storage c01_storage -- --exact --test-threads=1` and `b3_budget -- --test-threads=1` |
| Engine regression | `foundry-exec` integration targets `holds_attempt_budget` and `lifecycle` |
| Pack regression | `foundry-pack` integration target `golden_executor` |
| W23 regression | `w2 w23_grant_is_first_admission_scoped_and_loss_survives_reopen -- --exact` |
| C01 legacy controls | OFF `b2_w1_product_open`, OFF `b2_w1_runtime r1_resume_reopens_the_same_product_store_and_continues_the_accepted_hold`, ON `b2_w1_runtime product_pin::feature_on_genuine_v3_resumes_accepted_fixed_pack_hold`, archived writer |

## Changed-file inventory

| Category | Files changed by W2 |
|---|---|
| Production | None |
| Tests and fixtures | None |
| Report | `docs/acceptance/b3/w2-implementation-report.md` |

The initial worktree already contained edits to `docs/design/b3-learning-eval-budget.md`, `graphify-out/GRAPH_REPORT.md` and `graphify-out/graph.json`.
