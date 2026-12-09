# Uber Helper Agent

Telegram agent that answers questions about my own driving earnings — per
session and per hour — using tool calling over a small retrieval layer.
Single user, self-hosted.

## Status

Early scaffold. Built in four steps: Python and `uv` setup, a bare
tool-calling loop against an OpenAI-compatible endpoint, retrieval with an
eval set, then the Telegram bot in Docker.

## What it does

- Answers "how much did I make per hour last week?" with numbers from a
  tool, never estimates.
- Says it does not know when the data is not there.
- Keeps the source data local: session files are read from disk, never
  committed.

## Conventions

How agents and humans work in this repo: [AGENTS.md](AGENTS.md).
