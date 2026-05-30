# TODO_PROGRESS

This file tracks implementation progress for `TODO.md`.

## Status Legend
- [ ] Not started
- [~] In progress
- [x] Done
- [!] Blocked

## Items
- [ ] Fix generate_design_studio image generation to avoid duplicate/incorrect image prompts and align with ImageVariant schema.
- [ ] Improve performance by batching/caching Pollinations fetches and using the dedicated generate_five_variations / generate_angle_views helpers.
- [ ] Correct JSON response issues (ensure GenerateResponse + ImageVariant metadata are always serializable and fields exist).
- [ ] Reduce redundant LLM calls and shorten/normalize prompts consistently.
- [ ] Add deterministic prompt/seeding and de-duplication.
- [ ] Run backend smoke test (uvicorn endpoint /api/ai/generate) after changes.

