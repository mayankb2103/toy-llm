# ToyLLM Glossary

Canonical terminology already established during the ToyLLM course.

## Terms

**Token**:
A model-specific vocabulary unit represented by an integer ID. It may contain a
word, subword, punctuation, whitespace, or bytes.
_Avoid_: Word

**Tokenizer**:
The model-specific component that converts text to token IDs and token IDs back
to text. Token boundaries and IDs are not portable across model families.
_Avoid_: Word splitter

**Chat template**:
The model-specific formatting rule that serializes system, user, and assistant
messages with the control tokens expected during instruction tuning.
_Avoid_: Prompt wrapper

**Streaming chunk**:
A fragment delivered incrementally by an application or runtime. A chunk may
contain one token, several tokens, part of decoded text, or simulated characters.
_Avoid_: Token
