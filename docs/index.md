# ToyLLM Course

ToyLLM is a mentor-led, hands-on course for understanding how modern LLM
applications are built around a pretrained open-weight model.

The primary track is **applied LLM engineering**. Transformer training and
research-level model internals are treated as a separate learning track so that
they do not delay practical work on inference, tools, agents, memory, and
orchestration.

## Start here

[Read the LLM Foundations Primer](llm-foundations-primer.md){ .md-button .md-button--primary }

The primer establishes the model-level concepts needed for the applied course:
tokens, logits, sampling, model packages, context windows, KV caching,
hallucination, and the boundary between the model and its surrounding system.

## Interactive lessons

[Lesson 0001: From `toyllm --debug` to Python](https://mayankb2103.github.io/toy-llm/learn/lessons/0001-from-command-to-python.html)

Trace the installed command through its Python entry point, argument parser, and
file logger, then complete a short retrieval check.

## Course direction

The project will progress through:

1. Local pretrained-model inference
2. Chat and context management
3. Structured output and tools
4. Agent harnesses
5. Memory and retrieval
6. Skills, plugins, and MCP
7. LangGraph orchestration
8. Tracing, LangSmith, and evaluation
9. Token, latency, and quality analysis
10. A portfolio-quality interactive explainer

Each abstraction will be introduced only after demonstrating the problem it
solves and measuring its impact.
