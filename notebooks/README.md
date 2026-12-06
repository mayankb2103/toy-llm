# ToyLLM Notebooks

These notebooks are executable lessons. Run them in order:

1. [`01-tokenizer-laboratory.ipynb`](01-tokenizer-laboratory.ipynb) — inspect
   token IDs, whitespace, Unicode, code, and round-trip decoding.
2. [`02-chat-templates-and-context.ipynb`](02-chat-templates-and-context.ipynb)
   — see how roles, special tokens, system prompts, and tool schemas consume
   context.
3. [`03-generation-and-sampling.ipynb`](03-generation-and-sampling.ipynb) —
   load a small real model, inspect next-token probabilities, compare decoding
   strategies, and stream generated text.

The tokenizer notebooks use `Qwen/Qwen3-4B-Instruct-2507`, our intended
application model, but download only its small tokenizer/configuration files.
The generation notebook uses `Qwen/Qwen2.5-0.5B-Instruct` so the mechanics are
quick to run on Colab or a laptop.
