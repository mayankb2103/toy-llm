# LLM Foundations Primer for Applied Engineers

This primer defines the minimum model-level knowledge needed before building an
LLM application. The goal is not to train a competitive model or derive every
transformer equation. It is to understand the contract provided by a pretrained
model, predict important runtime behavior, and avoid incorrect assumptions while
building chat, tools, memory, agents, and orchestration around it.

## 1. The model's fundamental job

An autoregressive language model receives a sequence of token IDs and returns a
score for every possible next token.

```text
text
  -> tokenizer
  -> token IDs
  -> transformer using trained weights
  -> next-token logits
  -> sampling strategy
  -> selected token
  -> append and repeat
  -> generated text
```

The model does not directly produce a paragraph, call a tool, remember a user,
or execute a workflow. It repeatedly predicts one token. Everything that looks
more sophisticated emerges from this loop plus application infrastructure.

The output of a forward pass is a vector of **logits**. Each number corresponds
to one token in the model's vocabulary. Softmax converts these scores into a
probability distribution. Greedy decoding chooses the highest-probability token;
sampling chooses from the distribution according to settings such as
temperature, top-k, and top-p.

<div class="llm-visual" data-visual="autoregressive">
  <div class="llm-visual__header">
    <div>
      <p class="llm-visual__eyebrow">Step through it</p>
      <h3>One token, then the loop starts again</h3>
    </div>
  </div>
  <div class="viz-token-row" data-token-row>
    <span class="viz-token">An</span><span class="viz-token"> LLM</span>
  </div>
  <div class="viz-probabilities" data-probabilities></div>
  <div class="llm-visual__controls">
    <button type="button" data-primary data-next>Generate next token</button>
    <button type="button" data-reset>Reset</button>
  </div>
  <p class="llm-visual__caption" data-caption>
    The prompt is tokenized. One forward pass produces a score for every possible next token.
  </p>
  <noscript><p class="viz-noscript">Generation repeats: input tokens → logits → select one token → append → repeat.</p></noscript>
</div>

## 2. What comes in a pretrained model package

The complete model package is more than a weights file:

- **Weights:** learned numerical parameters.
- **Architecture configuration:** layer count, hidden dimensions, attention
  structure, vocabulary size, positional encoding, and other model details.
- **Tokenizer:** rules that convert text to token IDs and IDs back to text.
- **Special tokens:** control markers for boundaries, roles, padding, and the
  end of generation.
- **Chat template:** formatting that converts structured system, user, and
  assistant messages into the token sequence expected by an instruct model.

These components must match. A different tokenizer assigns different meanings to
token IDs. A different architecture cannot correctly place or interpret the
weights. An incorrect chat template may cause a working model to ignore roles,
continue the user's text, or fail to stop.

A GGUF file may bundle weights and much of this metadata into one artifact.
Hugging Face repositories commonly store them as files such as
`model.safetensors`, `config.json`, `tokenizer.json`, and
`tokenizer_config.json`.

<div class="llm-visual" data-visual="package">
  <div class="llm-visual__header">
    <div>
      <p class="llm-visual__eyebrow">Assemble the runtime</p>
      <h3>Weights alone are not a usable model</h3>
    </div>
  </div>
  <div class="viz-package-grid">
    <div class="viz-package" data-package="weights"><strong>Weights</strong>Learned numbers</div>
    <div class="viz-package" data-package="architecture"><strong>Architecture</strong>Where numbers go</div>
    <div class="viz-package" data-package="tokenizer"><strong>Tokenizer</strong>Text ↔ IDs</div>
    <div class="viz-package" data-package="special"><strong>Special tokens</strong>Control markers</div>
    <div class="viz-package" data-package="template"><strong>Chat template</strong>Role protocol</div>
  </div>
  <div class="viz-package-status" data-package-status></div>
  <div class="llm-visual__controls">
    <button type="button" data-primary data-package-action="complete">Compatible package</button>
    <button type="button" data-package-action="tokenizer">Swap tokenizer</button>
    <button type="button" data-package-action="template">Remove chat template</button>
  </div>
  <p class="llm-visual__caption">The files are separate, but their meanings were trained together.</p>
</div>

## 3. What training contributes

Training adjusts the weights so that useful tokens receive higher probability in
the appropriate contexts. Modern chat models generally pass through multiple
conceptual stages:

1. **Pretraining:** predict the next token across a large text and code corpus.
   This develops language patterns, factual associations, reasoning patterns,
   and broad completion ability.
2. **Instruction tuning:** train on examples of instructions and desirable
   responses. This teaches the model to behave like an assistant rather than
   merely continue arbitrary text.
3. **Preference or alignment training:** encourage responses preferred by human
   or synthetic evaluators and discourage undesirable behavior.

Training quality, data, architecture, and model size determine the capabilities
available to the application. The harness cannot manufacture reasoning ability
that the model lacks. It can, however, give the model better context, external
information, deterministic tools, verification, retries, and structured
workflows.

For the first applied course, these training stages can remain a black box. We
need to understand their effects and limitations, not reproduce them.

## 4. Tokens and context

Models process tokens, not characters or words. A token may be a word, part of a
word, punctuation, whitespace, a byte sequence, or a control marker. Therefore:

- Similar-looking text can have different token counts.
- JSON, source code, unusual Unicode, and repetitive metadata may be expensive.
- Tool descriptions, schemas, system instructions, chat history, retrieved
  documents, and tool results all consume input tokens.
- Generated reasoning, tool-call arguments, and the final answer consume output
  tokens.

The **context window** is the maximum token sequence the model can process for
one generation. It is not persistent memory. On every request, the application
constructs a new input containing the messages and information the model should
currently know.

Chat history is therefore serialized input. Long-term memory is application data
that must be selected and inserted into that input. If information is neither in
the weights nor in the current context, the model cannot use it.

<div class="llm-visual" data-visual="tokenizer">
  <div class="llm-visual__header">
    <div>
      <p class="llm-visual__eyebrow">Tokenizer microscope</p>
      <h3>Characters, bytes, and tokens are different layers</h3>
    </div>
    <select data-tokenizer-example aria-label="Tokenizer example">
      <option value="english">English</option>
      <option value="unicode">Unicode</option>
      <option value="json">Tool JSON</option>
    </select>
  </div>
  <div class="viz-tokenizer-grid">
    <div class="viz-panel"><h4>Characters</h4><div class="viz-character-row" data-characters></div></div>
    <div class="viz-panel"><h4>UTF-8 bytes</h4><div class="viz-byte-row" data-bytes></div></div>
    <div class="viz-panel"><h4>Illustrative tokens</h4><div class="viz-token-row" data-tokens></div></div>
  </div>
  <p class="llm-visual__caption" data-caption></p>
</div>

<div class="llm-visual" data-visual="context">
  <div class="llm-visual__header">
    <div>
      <p class="llm-visual__eyebrow">Context is not memory</p>
      <h3>Stored information must be moved into the current request</h3>
    </div>
  </div>
  <div class="viz-context-layout">
    <div class="viz-memory-bank">
      <strong>Long-term store</strong>
      <div class="viz-memory-card" data-memory-card>Preference: concise explanations</div>
      <div class="viz-memory-card">Past project decision</div>
    </div>
    <div class="viz-context-window">
      <strong>Current context window</strong>
      <div class="viz-memory-card">System instructions</div>
      <div class="viz-memory-card">Recent chat history</div>
      <div data-context-memory><div class="viz-memory-card">No retrieved memory</div></div>
      <div class="viz-budget">
        <div class="viz-budget__track">
          <span class="viz-budget__segment viz-budget__segment--system" style="width:22%"></span>
          <span class="viz-budget__segment viz-budget__segment--history" style="width:38%"></span>
          <span class="viz-budget__segment viz-budget__segment--memory" data-memory-segment style="width:0%"></span>
          <span class="viz-budget__segment viz-budget__segment--free" data-free-segment style="width:40%"></span>
        </div>
      </div>
    </div>
  </div>
  <div class="llm-visual__controls">
    <button type="button" data-primary data-retrieve>Retrieve relevant memory</button>
    <button type="button" data-clear-memory>Clear retrieval</button>
  </div>
  <p class="llm-visual__caption" data-caption></p>
</div>

## 5. Prefill, decoding, and the KV cache

Inference has two useful phases:

- **Prefill:** process all existing input tokens and build internal attention
  state.
- **Decode:** generate subsequent tokens one at a time.

Without caching, generating each new token would repeatedly recompute attention
for the entire preceding sequence. During the first pass, each transformer layer
produces key and value tensors for the input tokens. A **KV cache** retains these
tensors so that later decode steps calculate only the new token's contribution.

The cache improves decode speed but consumes memory that grows with context
length, layer count, representation dimensions, batch size, and numeric
precision. It does not give the model long-term memory and does not remove the
context-window limit.

Important runtime measurements include:

- Model loading time
- Input token count
- Prefill latency
- Time to first generated token
- Decode tokens per second
- Output token count
- Context capacity and utilization
- Process and KV-cache memory

<div class="llm-visual" data-visual="cache">
  <div class="llm-visual__header">
    <div>
      <p class="llm-visual__eyebrow">Compute versus memory</p>
      <h3>KV cache avoids recomputing the full prefix</h3>
    </div>
  </div>
  <div class="viz-cache-columns">
    <div class="viz-cache-column">
      <h4>Without cache: recompute every position</h4>
      <div class="viz-cache-row" data-no-cache></div>
    </div>
    <div class="viz-cache-column">
      <h4>With cache: reuse old K/V, compute one new position</h4>
      <div class="viz-cache-row" data-cache></div>
    </div>
  </div>
  <div class="viz-metrics">
    <div class="viz-metric"><strong data-compute>4 vs 1</strong><span>positions computed this step</span></div>
    <div class="viz-metric"><strong data-cache-memory>4 cached</strong><span>positions retained in memory</span></div>
    <div class="viz-metric"><strong>Same output</strong><span>cache changes efficiency, not meaning</span></div>
  </div>
  <div class="llm-visual__controls">
    <button type="button" data-primary data-cache-step>Generate another token</button>
    <button type="button" data-cache-reset>Reset</button>
  </div>
  <p class="llm-visual__caption" data-caption></p>
</div>

## 6. Sampling changes behavior, not knowledge

The same model and prompt can produce different outputs depending on decoding:

- **Greedy:** always select the highest-scoring token; more deterministic but
  not necessarily more correct.
- **Temperature:** flatten or sharpen the probability distribution.
- **Top-k:** sample only from the highest-scoring `k` tokens.
- **Top-p:** sample from the smallest set whose cumulative probability reaches a
  threshold.
- **Repetition controls:** discourage repeated tokens or phrases.

These controls influence diversity and stability. They do not add knowledge,
increase the context window, or guarantee factuality.

<div class="llm-visual" data-visual="sampling">
  <div class="llm-visual__header">
    <div>
      <p class="llm-visual__eyebrow">Sampling playground</p>
      <h3>Temperature reshapes probabilities, not knowledge</h3>
    </div>
  </div>
  <label class="viz-slider-row">
    <span>Temperature</span>
    <input type="range" min="0.3" max="1.6" value="0.7" step="0.1" data-temperature>
    <strong data-temperature-value>0.7</strong>
  </label>
  <div class="viz-probabilities" data-probabilities></div>
  <div class="llm-visual__controls">
    <button type="button" data-primary data-sample>Sample next token</button>
    <button type="button" data-sample-reset>Clear samples</button>
  </div>
  <div class="viz-samples" data-samples aria-live="polite"></div>
  <p class="llm-visual__caption">Lower temperature concentrates probability on likely tokens. Higher temperature makes alternatives easier to sample.</p>
</div>

## 7. Why models hallucinate

The model is optimized to predict plausible continuations, not to consult a
guaranteed source of truth. It can produce confident text when:

- The relevant information was absent or weak in training.
- The prompt is ambiguous or lacks necessary context.
- Retrieved information is incomplete or conflicting.
- The requested calculation requires exact execution.
- The model follows a pattern that sounds correct but is not.

Application techniques address different failure classes:

- Retrieval provides relevant external information.
- Tools perform deterministic calculations and actions.
- Structured output constrains shape, not truth.
- Validation rejects malformed or unsafe outputs.
- Evaluations measure recurring behavior.
- Human approval protects consequential actions.

## 8. The boundary of the applied system

For this project, the downloaded model provides this conceptual interface:

```python
result = model.generate(
    token_ids=input_tokens,
    max_new_tokens=200,
    sampling=sampling_config,
)
```

We will inspect tokens, prompts, logits where practical, generation events,
latency, and cache behavior. We will not initially implement matrix operations,
train the weights, or reproduce distributed training.

Everything above that boundary belongs to the applied course:

```text
Model runtime
  -> chat and context construction
  -> structured output
  -> tools
  -> agent harness
  -> memory and retrieval
  -> skills and plugins
  -> MCP
  -> graph orchestration
  -> tracing and evaluation
  -> API and user experience
```

<div class="llm-visual">
  <div class="llm-visual__header">
    <div>
      <p class="llm-visual__eyebrow">System boundary</p>
      <h3>The model predicts; the application makes it useful</h3>
    </div>
  </div>
  <div class="viz-stack">
    <div class="viz-stack__layer"><strong>Interface</strong><span>CLI, web chat, streaming and approvals</span></div>
    <div class="viz-stack__layer"><strong>Harness</strong><span>Context, budgets, permissions, loops and recovery</span></div>
    <div class="viz-stack__layer"><strong>Capabilities</strong><span>Tools, retrieval, memory, skills and MCP</span></div>
    <div class="viz-stack__layer"><strong>Model runtime</strong><span>Tokenizer, chat template, inference, cache and sampling</span></div>
    <div class="viz-stack__layer"><strong>Weights</strong><span>Learned capability and knowledge encoded in parameters</span></div>
  </div>
  <p class="llm-visual__caption">ChatGPT-, Claude-, and Gemini-like products combine all five layers. The model is central, but it is not the whole product.</p>
</div>

## 9. Required mental checklist

Before changing the surrounding system, ask:

1. What exact token sequence did the model receive?
2. Which content consumed the context budget?
3. Which tokenizer and chat template were used?
4. Is this failure caused by the model, prompt, context, tool, memory, or
   orchestration?
5. Is the output sampled or deterministic?
6. Did the model lack knowledge, or did the application fail to provide it?
7. Can a deterministic component perform or verify this task?
8. What evidence would show that the change improved quality rather than merely
   changing one example?

Understanding these questions is sufficient to begin applied LLM engineering.
Transformer training can later become a separate course when a real application
problem makes deeper model knowledge valuable.
