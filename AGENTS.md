# ToyLLM Agent Instructions

## Validation

Validate changes with Ruff, documentation builds, and targeted manual smoke
runs of the CLI or web application. This project intentionally excludes
automated tests; keep test frameworks, test directories, and test files out
unless the user explicitly reverses this decision.

## Content review

After editing a lesson, blog, primer, or visualization, run the read-only
`.github/agents/tech-review.agent.md` agent. Report its bounded feedback to the
user and wait for explicit approval before applying review-driven revisions.
