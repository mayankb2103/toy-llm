# ToyLLM

ToyLLM is a hands-on course and evolving Python project for learning how modern
LLM applications are built around a pretrained open-weight model.

**Course website:** <https://mayankb2103.github.io/toy-llm/>

The project prioritizes applied LLM engineering:

- Local model inference and token generation
- Chat and context management
- Tools and structured output
- Agent harnesses
- Memory and retrieval
- Skills, plugins, and MCP
- LangGraph orchestration
- Tracing, evaluation, and token-cost analysis

Transformer training and model internals are treated as a separate learning
track. The application course begins with a practical understanding of the
model's inputs, outputs, runtime behavior, and limitations.

## Current material

- [LLM Foundations Primer for Applied Engineers](docs/llm-foundations-primer.md)
- [Lesson 1: One Backend, Two Chat Interfaces](docs/lessons/01-echo-chat.md)
- [Lesson 2: Streaming Before the Model](docs/lessons/02-streaming-echo.md)

The implementation will be developed incrementally. Each abstraction will be
introduced only after demonstrating the problem it solves and measuring its
impact on behavior, latency, context usage, and complexity.

## Run the echo chat

Install the application and development dependencies:

```bash
uv sync --dev
```

Start the terminal interface:

```bash
uv run toyllm
```

Install the CLI globally in editable mode:

```bash
uv tool install --editable .
toyllm
```

The global command continues using this local checkout, so source changes are
available without reinstalling the tool.

The CLI keeps debug output out of the interactive terminal. Logs are written to:

```text
~/.local/state/toyllm/cli.log
```

Follow them from another terminal when troubleshooting:

```bash
tail -f ~/.local/state/toyllm/cli.log
```

Enable debug logging for a CLI session:

```bash
toyllm --debug
```

Override the location with `TOYLLM_LOG_FILE`.

Start the browser interface:

```bash
uv run toyllm-web
```

Start the debug and latency comparison servers together:

```bash
./scripts/run-servers.sh
```

The script keeps both processes attached to the terminal and stops both when
you press `Ctrl+C`. Override the default ports with `TOYLLM_DEBUG_PORT` and
`TOYLLM_LATENCY_PORT`.

## Run the private tailnet application hub

With Tailscale connected on this Mac and the client device:

```bash
./scripts/run-tailscale.sh
```

The root URL becomes a private landing page for three isolated applications:

```text
https://arushi-mac.tail617221.ts.net/
├── /myFinance → HTTPS port 8443
├── /jellyfin  → HTTPS port 8444
└── /toyllm    → HTTPS port 8445
```

The paths are portal redirects. Each destination uses a different HTTPS port,
which gives it a separate browser origin and protects myFinance from
same-origin access by the other apps.

The script starts myFinance when needed, leaves the existing Jellyfin process
running, starts ToyLLM, prevents idle sleep, and owns the portal/ToyLLM Serve
processes. Press `Ctrl+C` to stop what it started. This does not use Tailscale
Funnel and is not public internet hosting.

## Edit in PyCharm

Open the repository root as the project and select `.venv/bin/python` as the
Python interpreter. The editable project files are:

- `src/toyllm/` for application code
- `docs/` for course material
- `pyproject.toml` for Python configuration and dependencies

Do not edit files under `.venv/`; PyCharm displays them as external library
source. Do not edit `site/` either—it is generated from `docs/` by MkDocs and is
replaced on every documentation build.
