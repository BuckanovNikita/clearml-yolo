# Working on clearml-yolo

## Start and deliver

- Fetch remote refs. Report worktree, branch and relation to local and remote default branches. Inspect working and staged changes. Preserve local overrides. Stage task-owned hunks and inspect the staged diff.
- Search open and closed GitHub issues in `BuckanovNikita/clearml-yolo` before filing one. Each change has an issue, a task branch on the existing SSH remote and a PR. Use one open stage label. Start current work in `stage: In Progress`, then move it to `stage: In Review`.
- For triage use `stage: Triage`, for missing information `stage: Backlog`, for agent-ready work `stage: Todo`, and for human implementation `stage: Triage` plus `ready-for-human`. Remove that extra label when the role changes. Use `bug` or `enhancement` for category. Explain a wontfix decision, apply `wontfix` and close as not planned. For duplicates, link the canonical issue and close as not planned. Imported SIP identifiers support historical search.
- Record dependencies as GitHub blocked-by relations or qualified issue URLs. Verify a prerequisite on its base branch before starting dependent work. Replan if the prerequisite was canceled.
- Split large changes among independent agents with explicit write ownership and acceptance evidence. Delegates work directly. Record checks, SHAs, environment and outstanding gaps in the issue and PR. Split automated formatting from logic. Conventional local commits need no approval.
- Target `master` or the parent task branch for a stack. Link each included issue in the PR body (`Closes #123` for completed work). Force-with-lease applies only to task-owned branches. Humans squash-merge bottom-up after verification and review. Never push to or merge into `master`. Honor explicit no-push or no-commit limits.
- Behavior, interface, dependency, security and operational-policy changes need fresh independent review after verification. Small wording edits may be self-reviewed. Close as completed after merge with acceptance criteria met.

## Documentation

Give each fact one owner per audience. Write the user manual in Russian for practicing CV engineers. Keep established CV terminology, exact CLI keys, runnable examples and CY-specific consequences. Write agent guidance, contracts, decision rationale and terminology definitions in English.

Keep the Russian manual’s page structure, examples and cross-links when correcting it. Check linked pages and glossary anchors after renames. In English maintainer documentation, put navigation and literal URLs in README indexes and use configured variables for endpoints elsewhere. Update the affected contract, user-facing topic and decision rationale when their content changes. Index new or moved topics and check installed command names and CLI-emitted help paths. Record unrelated discrepancies in the issue. Machine-specific settings belong in local configuration. Keep release history generated and operational evidence dated.

## Environment

Git installs need SSH read access to the metrics and reporting repositories. Authenticate `gh` for the private contract wheel or stage its verified wheel in `external/wheelhouse`. Unset inherited `UV_PROJECT_ENVIRONMENT`.

```bash
uvx --from go-task-bin task local-deps
uv sync --locked --dev
uv run --locked cy --help
```

Preserve ignored `uv.toml` and the wheelhouse. Distribution metadata pins metrics and reporting to upstream release tags. Change those pins and their locked commits only on explicit user intent. Adapt CY or report upstream issues. Use `uv add` or `uv remove` and commit manifest and lock together. Never commit local uv sources or run a blanket lock upgrade. For ad hoc commands use `uv run --frozen --no-sync`. Build temporary CY wheels only for installed-product verification or migration rehearsals.

## Verification

Run stages with `uv run --locked task --exit-code <stage>`. Run `fix` before staging. Run `verify` on the final committed tip. Select branch-wide checks from the merge base with `master` and record both SHAs. The router checks one change set (staged, else working, else final commit). A prose-only tip can hide earlier product changes.

| Change | Evidence |
| --- | --- |
| Prose or tooling | Whole-tree `check`. Inspect hygiene fixes before retrying. |
| Tests | Bounded selection from `verify`. Exit 3 with `TARGETED VERIFICATION GAP` requires explicit coverage of dependents. |
| Local product behavior | Focused tests and routed `test`. |
| Shared runtime, config, broad or uncertain impact | `coverage` runs the full unit suite and establishes the branch-coverage floor. |
| Imports, initializers, composition or worker/plugin targets | `architecture` and full unit suite. Check installed helps and worker imports, config export per command/model, regenerated YAML, scratch retention on success/failure/cancel and bounded warnings on subprocess hangs. Review effect ownership. |
| Dependency, installation or scheduling interface | `paired-check` installs the proposed wheel and exercises workers outside the checkout. For a changed dependency floor also check lowest-direct installs on each supported Python minor. |

For every product change, run branch-wide mutation against the merge base. Record a disposition for each survivor and unreached function. Exit 0 is advisory, 1 means strict survivors, and 2 means tool failure.

Test product behavior, including untyped inputs and CY's side of SDK boundaries. Reproduce order failures with the reported seed. Preserve Hypothesis counterexamples. Run `pytest -m ddp_cpu` and `pytest -m process_capabilities` directly when applicable. Check host and GPU load before heavy stages. A skipped or interrupted stage supplies no evidence.

Report passed, failed, deferred, waived or error. Only the user waives a required check. A deferral blocks acceptance and merge. Infrastructure exit 3 or a busy GPU defers live work. Infrastructure preflight exit 1 is a configuration error. Mock SDK, TensorRT, Gloo or telemetry results establish only the exercised simulation.

## Live environments

Pass ClearML project names and tags explicitly. Keep harness-specific settings out of application config. Use session credentials from `infra-env` without printing them. Tag ClearML projects and resources with `INTEGRATION_RUN_TAG`. Preserve shared services, data and SDK settings. Shared resources require ownership evidence and authorization. Only the creator may remove its namespace using the recorded run tag. For retained environments run `task infra-down ENV=<id>` within 48 hours. Preview with `python -m tests.integration.lifecycle stop --dry-run`. Record live, native, upload, Agent, multi-user and pairing outcomes only for the environment actually exercised.

## Implementation constraints

- Keep imports inward from entrypoints through adapters and application to core. Scope SDKs to their adapters. Core is pure. Inject effects through typed ports in `WorkflowDependencies`. Package imports have no runtime effect. CY never imports the queue package, Textual or NVML.
- Treat public command and Python interfaces, serialized formats and scientific values as compatibility boundaries. Preserve unavailable metrics as NA. Use explicit types. Limit dynamic access and casts to justified external boundaries. Pydantic and Hydra inspect annotations at runtime. Keep Python 3.12.13 compatibility and omit `from __future__ import annotations` from product code.
- Use Pydantic for config and records, Pandera for frames, pathlib for paths and Loguru through the observability adapter. Catch specific failures where recovery is possible and preserve causes. Keep strict mypy and Ruff checks enabled. Document any narrow suppression. Verify consumers before deleting validators, SDK attributes or serialized fields.
- Give each experiment one task and one upload owner. Confirm delivery, verify Output Model bytes and preserve uncertainty on failed confirmation. Treat frozen run settings as replay inputs and provenance as evidence. Keep credentials out of published settings and status.
- Confine project writes to `CY_HOME`. Preserve user and library environment selectors. Clean up proven descendants by PID and start time. Fit thresholds on validation data only. Propagate training failures with the requested batch, precision, compiler and initialization. Never resume, substitute weights or nonfinite values, weaken integrity or TLS checks, rewrite input sidecars or install packages at runtime.

## Release

The PR title becomes the squash header. The parser also reads headers in the body. Use `feat`, `fix`, `perf` or a breaking header for a version bump. Other supported types are `build`, `chore`, `ci`, `docs`, `refactor`, `style` and `test`. After merge, record the release run, source and final SHAs, version or no-version outcome, and tag on the issue. Preserve branch protections and existing tags. Changes to required signatures, linear history or required status checks must account for the deploy-key release job before enforcement. Code releases are commits and annotated version tags. Publish weight releases only on explicit request.
