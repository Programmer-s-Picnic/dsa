# Ask Champuter — Python tutor

A free, static, knowledge-based tutor for Learn With Champak. No generative AI provider, credentials, backend, or paid API is used.

- `knowledge.js`: curated bilingual topic records with aliases, examples, related lessons, and one sample-output exercise per topic.
- `app.js`: topic matching, limited contextual follow-ups, chat, editor, execution controls and sample-output feedback. Unknown questions are explicitly declined rather than inventing answers.
- `worker.js`: on-demand Pyodide v0.27.7 runtime, a separate worker per execution, stop button and load/run time limits.
- `engine.py`: real Python AST explanations, standard input/output, exception details and limited line-by-line traces. Explanations are statement templates, not AI code analysis.
- `index.html` and `style.css`: responsive chat and editor, light/dark theme.

Serve this directory over HTTP(S); opening index.html from file:// will not support the worker. The curated chatbot needs no external AI connection; running Python needs internet access to download Pyodide and any required supported packages. Python executes in the user's browser context; it is not a security boundary for untrusted code. No code is executed automatically. Exercise checks only compare one sample output and do not prove correctness.

Add new topics by following the existing record structure. Related lesson URLs should point to existing DSA content. Keep future paid/provider credentials on a backend, never in static JavaScript.
