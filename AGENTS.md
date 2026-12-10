# AGENTS.md

Instructions for AI coding agents working in this repository.

## Project

Telegram agent that answers questions about personal earnings data
(per-session and per-hour profitability) using tool calling and a
small retrieval layer. Single-user, self-hosted.

## Stack

- Python 3.14, dependencies managed with `uv`
- FastAPI (HTTP) + aiogram (Telegram)
- LLM access via OpenAI-compatible API, tool calling + structured outputs
- SQLite + sqlite-vec for retrieval
- Docker for deployment
- pytest + ruff

## Model access

The LLM provider is configuration, not code. The same code must run
against a local model and a hosted one.

- All model calls go through one client, `app/agent/client.py`.
  Nothing else talks to a provider.
- Connection comes from env: `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY`.
  Any OpenAI-compatible endpoint must work (Ollama, llama.cpp, vLLM,
  LM Studio, hosted APIs). No provider-specific SDKs.
- Never hardcode a model name outside `config.py` and `.env.example`.
- Local models are weaker at tool calling and structured output:
  validate every response against the schema, retry once on a parse
  failure, then fail loudly. Never silently fall back to another model.
- Prompts and tools must work on the smallest model we support, not
  only on the largest one.
- The local path must stay functional: no feature may require a
  hosted-only capability (provider-side file upload, hosted retrieval,
  server-side tools).
- With a local model, latency and context size are the budget, not
  tokens. Keep prompts lean.

## Conventions

- Type hints everywhere. No untyped public functions.
- Pydantic models for anything crossing a boundary (LLM I/O, HTTP, config).
- No bare `except`. Catch specific exceptions; let unexpected ones surface.
- `logging`, never `print`.
- Async for I/O. No blocking calls inside async paths.
- Pure functions in `tools/`: the schema is the contract, the side effects
  are explicit and injected, so every tool is testable without network.
- Secrets only via environment variables. Never hardcode, never log them.

## Agent and LLM code

- Every tool call must be schema-validated before execution.
- Bound the tool-calling loop (max iterations) so a malformed response
  cannot spin forever.
- Prompts live in `app/agent/prompts/`, not inline in logic.
- Any prompt or model change requires a run of the eval set in
  `tests/evals/`; report the pass rate in the PR description.
- Respect the per-request cost ceiling in `config.py`. Do not raise it
  without discussion.
- Log model, tokens, latency, and tool calls per turn.

## Testing

- New tool: unit test for schema + happy path + one failure path.
- New retrieval behavior: add a case to the eval set, not just a unit test.
- Bug fix: test that fails before the fix.
- Tests must not hit the network or a real model. Use fakes.

## Branching

Gitflow, single developer for now. Two long-lived branches: `main` and
`develop`.

- `main` is production. It only receives merges from `release/*` and
  `hotfix/*`, and every commit on it is tagged. Never commit to it directly.
- `develop` is the integration branch and the base for all new work.
  It must always build and pass tests.

### Work branches

A work branch is one work unit: the smallest change that adds a capability,
fixes a defect, or changes tooling, together with the tests and docs that
prove it. It branches off `develop`, merges back into `develop`, and is
deleted after the merge.

Name it `type/<slug>`, matching
`^(feat|fix|refactor|docs|chore|test)/[a-z0-9._-]+$`:

| Type | Use for |
| --- | --- |
| `feat/<slug>` | A new capability of the app |
| `fix/<slug>` | A defect in existing behavior |
| `refactor/<slug>` | Same behavior, better structure |
| `docs/<slug>` | Documentation only |
| `chore/<slug>` | Tooling, dependencies, scaffolding |
| `test/<slug>` | Test-only work |

The `slug` names what the app gains when the branch merges
(`feat/earnings-per-session-cli`), not the phase of the plan that produced it
(`feature/week1-env` is wrong). It doubles as the PR title.

- One branch, one unit. Never mix a capability with unrelated tooling or an
  unrelated fix.
- Tests and docs of the behavior travel in the same branch, never as a
  follow-up.
- Every commit on the branch leaves the repo building and passing tests.
- Under a week is a ceiling, not a target: it exists to keep the diff
  reviewable, around 400 authored changed lines. A unit that does not fit is
  not a unit — split it by capability, not by day. Several branches in one
  day, or one branch across two days, are both normal.

### Release branches

`release/` and `hotfix/` are exempt from the `type/` vocabulary: they mark
points in the release cycle, not capabilities.

- `release/<version>` branches off `develop` when the scope for a version
  is closed. Only fixes, version bump and changelog land there — no new
  features. It lives hours, not weeks.
- `hotfix/<version>` branches off the tag on `main`, fixes production, and
  merges into both `main` and `develop`.

### Merging

- Merge with `--no-ff` so branch topology stays visible. Do not squash:
  it destroys the merge base that the release/hotfix merge-backs rely on.
- Tag on `main` after merging a release or hotfix: annotated, semver
  (`v0.2.0`). The version bump happens on the release branch, before merging.
- After tagging, merge the `release/*` branch back into `develop`, then
  delete it. Same for `hotfix/*`. Skipping this is how the next release
  reintroduces a bug you already fixed.
- Commit messages: imperative, conventional prefix (`feat:`, `fix:`,
  `chore:`, `docs:`, `test:`).
- Merging into `main`/`develop` and creating a tag require an explicit
  request in the current message. Do not do it on your own initiative.
- Never force-push `main` or `develop`, never rewrite published history.

## Pull requests

- One logical change per PR. Explain the why, not the what.
- Include how the change was verified.
- Do not commit: `.env`, local databases, raw user data, or anything
  under `data/`.
- Do not force-push to `main`.

## Out of scope

Multi-tenant support, web UI, and fine-tuning. Do not add dependencies
or scaffolding for these without an explicit request.

