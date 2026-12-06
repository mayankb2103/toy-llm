# Teaching Notes

- The learner is a senior engineer; skip generic Python and API introductions.
- Use a mentor posture: explain decisions and leave meaningful implementation
  work understandable rather than presenting framework magic.
- Prefer applied LLM systems; model training is a separate optional course.
- Keep lessons short, practical, and tied to the evolving ToyLLM application.
- Treat nested sessions, forked sessions, memory, context, compaction, and
  related agent utilities as course material. Introduce them slowly by first
  demonstrating the limitation, then building a simplified version and
  measuring its context/token implications.
- The project intentionally excludes automated tests. Validate with lint,
  documentation builds, and targeted manual smoke runs.
