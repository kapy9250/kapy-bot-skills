---
name: voice-chat-cost-optimizer
description: Optimize Telegram/Discord voice-chat pipelines for low latency and low token/cost usage. Use when user asks to enable voice chat, improve STT/TTS performance, reduce API spend, design realtime voice workflow, or estimate voice operation costs.
---

# Voice Chat Cost Optimizer

Implement a cache-friendly, low-latency voice pipeline for Telegram/Discord while minimizing STT/LLM/TTS spend.

## Quick workflow

1. Detect inbound audio (`ogg/opus`) and normalize to `wav 16k mono`.
2. Run STT with fixed language when known (e.g., `zh`) to reduce recognition errors and retries.
3. Send only compact transcript + intent summary to LLM (not full raw logs).
4. Return short first response; expand only on user follow-up.
5. Use TTS only when requested or for short acknowledgements.
6. Track per-message cost and latency.

## Cost-control rules (must apply)

1. **STT first, LLM second**: never send raw audio into LLM.
2. **Default short answers**: 1–3 sentences unless user asks for detail.
3. **Stable system prefix**: keep system/tool prefix constant to maximize prompt cache hits.
4. **No mid-session tool/model churn**: switch via subagent handoff if needed.
5. **Use message reminders instead of rewriting system prompts**.
6. **Template common replies**: e.g., “收到，我在处理。” avoid unnecessary LLM calls.
7. **Defer heavy context**: load long references only when user asks.
8. **Cap transcript length**: summarize long audio before main reasoning.
9. **Retry policy**: one fast retry for low-confidence STT; then ask user to repeat.
10. **Observe metrics**: p95 latency, STT minutes, LLM input/output tokens, TTS seconds, cache hit rate.

## Channel-specific notes

### Telegram
- Inbound types: `voice`, `audio`, `document` (audio mime).
- Prefer voice-note responses for mobile UX.
- Add immediate ACK (<1.5s) before full answer when processing takes time.

### Discord
- Handle voice-message attachments first; keep gateway flow simple.
- For long voice messages, return text summary + optional TTS follow-up.

## Response policy

- If transcript confidence is low: ask a clarifying question, do not hallucinate.
- If user asks “just chat naturally”: keep terse, conversational, and continuous.
- If user asks for budgeting: provide per-minute and monthly estimates with assumptions.

## Cost estimation template

Use this simple format in replies:

- STT: `<minutes> * <price_per_min>`
- LLM: `<input_tokens/output_tokens estimate>`
- TTS: `<seconds> * <price_per_second or per-char>`
- Total monthly = STT + LLM + TTS (state assumptions)

For detailed formulas and recommended thresholds, read:
- `references/cost-and-latency-playbook.md`
