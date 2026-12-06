# Lesson 1: One Backend, Two Chat Interfaces

The first application milestone deliberately uses an echo backend: every prompt
is returned unchanged. This behavior is trivial, but it lets us establish and
test the application boundaries before model loading, tokenization, and
generation introduce additional variables.

## What we are building

```text
Terminal CLI ─┐
              ├─> ChatService ─> ChatBackend ─> EchoBackend
Streamlit UI ─┘
```

The two interfaces do not implement response behavior. They both call the same
`ChatService`, which delegates generation to a `ChatBackend`.

Later, the only intentional substitution is:

```text
EchoBackend -> LocalModelBackend
```

The CLI, web UI, tests, and future orchestration can continue using the same
application boundary.

## Why begin with an echo backend?

It proves several things independently of the model:

- The project can be installed and executed.
- Both interfaces use the same backend.
- Prompts cross the interface boundary without being modified.
- Chat presentation state is separate from response generation.
- The backend can be replaced without rewriting the interfaces.

This is a useful systems technique: validate the surrounding path using the
simplest possible implementation before introducing an expensive or
probabilistic dependency.

## Run the project

Install the application and development dependencies:

```bash
uv sync --dev
```

Start the terminal chat:

```bash
uv run toyllm
```

Start the browser chat:

```bash
uv run toyllm-web
```

Streamlit prints the local browser URL, normally
`http://localhost:8501`.

## Current state model

The CLI holds no conversation history. It reads a prompt, obtains one reply, and
prints it.

The Streamlit interface stores displayed messages in its browser session. That
history is currently presentation state only: the backend receives just the
latest prompt. This distinction will become important when we add chat history
to the model context.

## What to inspect

1. `src/toyllm/backends.py` defines the replaceable generation contract.
2. `src/toyllm/chat.py` defines the application service used by every client.
3. `src/toyllm/cli.py` adapts terminal input and output.
4. `src/toyllm/web.py` adapts Streamlit chat components.
5. `tests/` verifies that the shared behavior is exact and deterministic.

## Next pressure point

The echo backend does not generate anything. The next backend will load a
pretrained model package and expose token-by-token generation while preserving
this interface boundary.
