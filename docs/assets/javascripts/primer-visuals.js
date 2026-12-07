(() => {
  const $ = (root, selector) => root.querySelector(selector);
  const $$ = (root, selector) => [...root.querySelectorAll(selector)];

  const escapeHtml = (value) =>
    String(value)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");

  const token = (text, modifier = "") =>
    `<span class="viz-token ${modifier}">${escapeHtml(text)}</span>`;

  function initAutoregressive(root) {
    const steps = [
      {
        generated: [],
        probabilities: [
          ["is", 0.46],
          ["was", 0.21],
          ["can", 0.12],
          ["feels", 0.08],
        ],
        selected: null,
        caption:
          "The prompt is tokenized. One forward pass produces a score for every possible next token.",
      },
      {
        generated: [" is"],
        probabilities: [
          ["a", 0.62],
          ["not", 0.11],
          ["the", 0.09],
          ["useful", 0.06],
        ],
        selected: "is",
        caption:
          "A decoding rule selects “ is”. The token is appended, changing the next model input.",
      },
      {
        generated: [" is", " a"],
        probabilities: [
          ["model", 0.41],
          ["system", 0.26],
          ["tool", 0.12],
          ["probability", 0.07],
        ],
        selected: "a",
        caption:
          "The model runs again over the longer sequence. It never writes the whole answer at once.",
      },
      {
        generated: [" is", " a", " model"],
        probabilities: [
          [".", 0.53],
          [" that", 0.18],
          [",", 0.09],
          [" trained", 0.07],
        ],
        selected: "model",
        caption:
          "This loop continues until EOS or an application limit stops generation.",
      },
    ];
    let index = 0;
    const prompt = ["An", " LLM"];
    const tokenRow = $(root, "[data-token-row]");
    const bars = $(root, "[data-probabilities]");
    const caption = $(root, "[data-caption]");
    const next = $(root, "[data-next]");
    const reset = $(root, "[data-reset]");

    const render = () => {
      const step = steps[index];
      tokenRow.innerHTML = [
        ...prompt.map((value) => token(value)),
        ...step.generated.map((value) => token(value, "viz-token--generated")),
      ].join("");
      bars.innerHTML = step.probabilities
        .map(
          ([value, probability]) => `
            <div class="viz-probability" data-selected="${
              value.trim() === step.selected
            }">
              <span>${escapeHtml(value)}</span>
              <span class="viz-probability__track">
                <span class="viz-probability__bar" style="width:${
                  probability * 100
                }%"></span>
              </span>
              <span>${Math.round(probability * 100)}%</span>
            </div>`,
        )
        .join("");
      caption.textContent = step.caption;
      next.disabled = index === steps.length - 1;
    };

    next.addEventListener("click", () => {
      index = Math.min(index + 1, steps.length - 1);
      render();
    });
    reset.addEventListener("click", () => {
      index = 0;
      render();
    });
    render();
  }

  function initPackage(root) {
    const packages = $$(root, "[data-package]");
    const status = $(root, "[data-package-status]");
    const controls = $$(root, "[data-package-action]");

    const setState = (mode) => {
      packages.forEach((item) => {
        item.dataset.state = "";
      });
      status.dataset.error = "false";
      if (mode === "complete") {
        status.textContent =
          "Compatible pieces: text can become the token IDs the trained weights understand.";
      } else if (mode === "tokenizer") {
        $(root, '[data-package="tokenizer"]').dataset.state = "mismatch";
        status.dataset.error = "true";
        status.textContent =
          "Wrong tokenizer: the same ID now refers to a different text fragment. The model receives nonsense.";
      } else {
        $(root, '[data-package="template"]').dataset.state = "missing";
        status.dataset.error = "true";
        status.textContent =
          "Missing chat template: the model may continue the user’s text instead of answering as an assistant.";
      }
    };

    controls.forEach((button) => {
      button.addEventListener("click", () => setState(button.dataset.packageAction));
    });
    setState("complete");
  }

  function initTokenizer(root) {
    const examples = {
      english: {
        text: "This is a test sentence",
        tokens: ["This", " is", " a", " test", " sentence"],
      },
      unicode: {
        text: "Hello 👋 नमस्ते",
        tokens: ["Hello", " 👋", " नम", "स्त", "े"],
      },
      json: {
        text: '{"tool":"search","query":"KV cache"}',
        tokens: ['{"', "tool", '":"', "search", '","', "query", '":"', "KV", " cache", '"}'],
      },
    };
    const select = $(root, "[data-tokenizer-example]");
    const chars = $(root, "[data-characters]");
    const bytes = $(root, "[data-bytes]");
    const tokens = $(root, "[data-tokens]");
    const caption = $(root, "[data-caption]");

    const render = () => {
      const example = examples[select.value];
      chars.innerHTML = [...example.text]
        .map((character) => `<span class="viz-character">${escapeHtml(character === " " ? "␠" : character)}</span>`)
        .join("");
      bytes.innerHTML = [...new TextEncoder().encode(example.text)]
        .map((byte) => `<span class="viz-byte">${byte}</span>`)
        .join("");
      tokens.innerHTML = example.tokens.map((value) => token(value)).join("");
      caption.textContent = `${[...example.text].length} characters → ${
        new TextEncoder().encode(example.text).length
      } UTF-8 bytes → ${example.tokens.length} illustrative tokens. Exact splits are model-specific.`;
    };
    select.addEventListener("change", render);
    render();
  }

  function initContext(root) {
    const memory = $(root, "[data-memory-card]");
    const target = $(root, "[data-context-memory]");
    const segment = $(root, "[data-memory-segment]");
    const free = $(root, "[data-free-segment]");
    const caption = $(root, "[data-caption]");
    const retrieve = $(root, "[data-retrieve]");
    const clear = $(root, "[data-clear-memory]");

    const setRetrieved = (retrieved) => {
      memory.dataset.retrieved = String(retrieved);
      target.innerHTML = retrieved
        ? '<div class="viz-memory-card" data-retrieved="true">Preference: concise explanations</div>'
        : '<div class="viz-memory-card">No retrieved memory</div>';
      segment.style.width = retrieved ? "18%" : "0%";
      free.style.width = retrieved ? "22%" : "40%";
      caption.textContent = retrieved
        ? "Long-term memory becomes usable only after the harness retrieves it and inserts it into the current context."
        : "Stored memory is outside the model. If the harness does not retrieve it, the model cannot use it.";
    };
    retrieve.addEventListener("click", () => setRetrieved(true));
    clear.addEventListener("click", () => setRetrieved(false));
    setRetrieved(false);
  }

  function initCache(root) {
    const noCache = $(root, "[data-no-cache]");
    const cache = $(root, "[data-cache]");
    const step = $(root, "[data-cache-step]");
    const reset = $(root, "[data-cache-reset]");
    const caption = $(root, "[data-caption]");
    const compute = $(root, "[data-compute]");
    const memory = $(root, "[data-cache-memory]");
    let count = 4;

    const cells = (total, mode) =>
      Array.from({ length: total }, (_, index) => {
        const attribute =
          mode === "recompute"
            ? 'data-recompute="true"'
            : index === total - 1
              ? 'data-new="true"'
              : "";
        return `<span class="viz-cache-cell" ${attribute}></span>`;
      }).join("");

    const render = () => {
      noCache.innerHTML = cells(count, "recompute");
      cache.innerHTML = cells(count, "cache");
      compute.textContent = `${count} vs 1`;
      memory.textContent = `${count} cached`;
      caption.textContent =
        count === 4
          ? "Prefill computes the prompt once and stores K/V tensors for each token."
          : `Decode step ${count - 4}: without cache, all ${count} positions are recomputed; with cache, only the new position is computed.`;
    };
    step.addEventListener("click", () => {
      count = Math.min(count + 1, 8);
      render();
    });
    reset.addEventListener("click", () => {
      count = 4;
      render();
    });
    render();
  }

  function initSampling(root) {
    const baseLogits = [2.4, 1.7, 1.1, 0.45];
    const labels = ["clear", "useful", "short", "surprising"];
    const slider = $(root, "[data-temperature]");
    const value = $(root, "[data-temperature-value]");
    const bars = $(root, "[data-probabilities]");
    const samples = $(root, "[data-samples]");
    const sampleButton = $(root, "[data-sample]");
    const reset = $(root, "[data-sample-reset]");

    const probabilities = () => {
      const temperature = Number(slider.value);
      const exps = baseLogits.map((logit) => Math.exp(logit / temperature));
      const total = exps.reduce((sum, item) => sum + item, 0);
      return exps.map((item) => item / total);
    };

    const render = () => {
      const probs = probabilities();
      value.textContent = Number(slider.value).toFixed(1);
      bars.innerHTML = probs
        .map(
          (probability, index) => `
            <div class="viz-probability">
              <span>${labels[index]}</span>
              <span class="viz-probability__track">
                <span class="viz-probability__bar" style="width:${probability * 100}%"></span>
              </span>
              <span>${Math.round(probability * 100)}%</span>
            </div>`,
        )
        .join("");
    };

    const sample = () => {
      const probs = probabilities();
      let random = Math.random();
      let selected = labels.at(-1);
      for (let index = 0; index < probs.length; index += 1) {
        random -= probs[index];
        if (random <= 0) {
          selected = labels[index];
          break;
        }
      }
      samples.textContent = samples.textContent
        ? `${samples.textContent} · ${selected}`
        : selected;
    };
    slider.addEventListener("input", render);
    sampleButton.addEventListener("click", sample);
    reset.addEventListener("click", () => {
      samples.textContent = "";
    });
    render();
  }

  function initVisuals() {
    document.querySelectorAll("[data-visual]").forEach((root) => {
      if (root.dataset.initialized) return;
      root.dataset.initialized = "true";
      const type = root.dataset.visual;
      if (type === "autoregressive") initAutoregressive(root);
      if (type === "package") initPackage(root);
      if (type === "tokenizer") initTokenizer(root);
      if (type === "context") initContext(root);
      if (type === "cache") initCache(root);
      if (type === "sampling") initSampling(root);
    });
  }

  if (typeof document$ !== "undefined") {
    document$.subscribe(initVisuals);
  } else {
    document.addEventListener("DOMContentLoaded", initVisuals);
  }
})();
