# Applied LLM Engineering Resources

## Knowledge

- [Python Packaging: Entry Points](https://packaging.python.org/en/latest/specifications/entry-points/)
  Primary specification for mapping installed commands to Python objects. Use
  for understanding how `toyllm` reaches `toyllm.cli:main`.
- [uv: Using Tools](https://docs.astral.sh/uv/guides/tools/)
  Official guide to isolated global tool installation and executable placement.
  Use for `uv tool install`, editable tools, and PATH behavior.
- [Python: `argparse`](https://docs.python.org/3/library/argparse.html)
  Standard-library reference for command flags, parsing `sys.argv`, generated
  help, and argument errors.
- [Python: Logging Handlers](https://docs.python.org/3/library/logging.handlers.html)
  Primary reference for `StreamHandler`, `FileHandler`, and separating
  diagnostics from interactive output.
- [Hugging Face: Tokenizer Summary](https://huggingface.co/docs/transformers/tokenizer_summary)
  Practical overview of model-specific subword tokenization. Use when replacing
  simulated echo chunks with a real tokenizer.
- [Hugging Face: Chat Templates](https://huggingface.co/docs/transformers/chat_templating)
  Primary guide to converting role-based messages into the control-token format
  expected by an instruction-tuned model.
- [Hugging Face: Text Generation](https://huggingface.co/docs/transformers/main_classes/text_generation)
  Reference for decoding configuration, sampling, generation outputs, and
  streaming utilities.
- [Qwen3 4B Instruct 2507 Model Card](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507)
  Official configuration and usage guidance for the intended ToyLLM application
  model.
- [Qwen2.5 0.5B Instruct Model Card](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)
  Small laboratory model used to inspect logits and generation without a large
  memory or download commitment.

## Wisdom (Communities)

- [Hugging Face Forums](https://discuss.huggingface.co/)
  Practitioner community for model loading, tokenizer behavior, quantization,
  and local inference problems.
- [LangChain Forum](https://forum.langchain.com/)
  Framework practitioner discussions. Use later for LangGraph and LangSmith
  trade-offs, after building the equivalent mechanism directly.

## Gaps

- Select authoritative documentation for the exact local model and runtime once
  the model is chosen.
