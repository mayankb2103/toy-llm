# Lesson 2: Streaming Before the Model

The first echo implementation returned one completed string. Real
autoregressive models generate incrementally, so the application now establishes
a streaming boundary before model integration.

## Updated architecture

```text
EchoBackend.stream(prompt)
       |
       | yields text chunks
       v
ChatService.stream_reply(prompt)
       |
       +--> CLI writes and flushes each chunk
       |
       +--> Streamlit consumes chunks with st.write_stream
```

`ChatService.reply()` still exists for callers that need a completed response.
It is now implemented by collecting the stream:

```python
complete_text = "".join(service.stream_reply(prompt))
```

This makes streaming the primary operation rather than an animation added after
generation.

## Simulated chunks are not tokens

The echo backend divides text into fixed-size character slices and optionally
waits between slices. This creates observable streaming without pretending that
the slices are model tokens.

A real model backend will eventually yield decoded text produced from generated
token IDs. Chunk boundaries may differ from token boundaries because runtimes
can buffer tokens to decode Unicode safely or improve transport efficiency.

## Why use a Python iterator?

The model will initially run in the same process as the application. A normal
Python iterator is therefore sufficient:

```python
for chunk in service.stream_reply(prompt):
    display(chunk)
```

No HTTP streaming protocol is needed yet. If the backend later moves behind
FastAPI, the same conceptual stream can be transported using Server-Sent Events
or WebSockets.

## Complete messages still matter

The interfaces display each chunk immediately but also accumulate the final
assistant response:

- The CLI writes each chunk and flushes standard output.
- Streamlit's `st.write_stream` returns the complete rendered string.
- The web interface stores that completed string in its session history.

Streaming is a delivery mechanism. Conversation history should contain complete
messages, not an arbitrary list of transport chunks.

## Run it

```bash
uv sync --dev
uv run toyllm
```

Or start the browser interface:

```bash
uv run toyllm-web
```

Enter a sufficiently long prompt to make the incremental output visible.

## Debug and latency modes

ToyLLM configures its own logger namespace at `DEBUG` by default. It records
stream start, chunk sizes, accumulated characters, and completion without
enabling noisy debug logs from Streamlit or other dependencies.

Start both comparison modes from one terminal:

```bash
./scripts/run-servers.sh
```

The script starts:

- `http://127.0.0.1:8501` with debug logging and the visible echo delay.
- `http://127.0.0.1:8502` with debug logs suppressed and no artificial delay.

Logs from both processes remain visible in the terminal without launcher-added
prefixes. Press `Ctrl+C` to stop both processes.

## Private access through the tailnet hub

To open the learning UI from another device in the same tailnet:

```bash
./scripts/run-tailscale.sh
```

The root hostname presents a landing portal. `/myFinance`, `/jellyfin`, and
`/toyllm` redirect to HTTPS ports 8443, 8444, and 8445 respectively. Ports are
part of the browser origin, so the applications remain isolated even though the
portal exposes memorable path entry points.

ToyLLM remains bound to `127.0.0.1`; Tailscale Serve terminates HTTPS and proxies
tailnet-authorized traffic to it. Remote ToyLLM runs at WARNING log level so
prompt contents are not written to debug logs.

This is **Tailscale Serve**, not Funnel. It is private to devices and users
allowed by the tailnet policy, but it does not add a separate ToyLLM login.

Application modules can create loggers in the normal Python style:

```python
import logging

logger = logging.getLogger(__name__)
logger.debug("useful diagnostic value=%s", value)
```

Because the module name begins with `toyllm`, the package logger configuration
automatically applies.

The interactive CLI sends its debug logs to
`~/.local/state/toyllm/cli.log` instead of mixing them with prompts and streamed
responses. Use `tail -f ~/.local/state/toyllm/cli.log` in another terminal when
you want to observe them.

## Deliberately deferred

The stream currently contains only strings. Later lessons will introduce
structured events for token deltas, tool execution, approvals, errors, usage,
and completion metadata. Deferring those events keeps this lesson focused on the
fundamental producer-consumer streaming relationship.
