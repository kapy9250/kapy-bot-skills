# Cost and Latency Playbook

## Baseline assumptions

- STT (Whisper-like): about `$0.006/min` (verify with current provider pricing).
- Most mobile voice turns are 2–12 seconds.
- Cost leaks usually come from retries, long prompts, and unnecessary TTS.

## Per-turn cost quick math

1. **STT cost**
   - `stt_cost = audio_seconds / 60 * stt_price_per_min`

2. **LLM cost**
   - `llm_cost = input_tokens * in_price + output_tokens * out_price`

3. **TTS cost**
   - `tts_cost = tts_seconds * tts_price_per_second` (or chars-based equivalent)

4. **Total turn cost**
   - `turn_total = stt_cost + llm_cost + tts_cost`

## Monthly estimate

- `monthly_total = daily_turns * 30 * avg_turn_total`
- Provide 3 scenarios: low / base / high traffic.

## Latency budget targets

- ACK response: <= 1.5s
- STT completion (short clip): <= 3–6s
- First useful answer: <= 5–10s total

## Practical optimization knobs

1. **Force language when known** (`zh`) for short clips.
2. **Use VAD** to trim silence before STT.
3. **Summarize transcripts > N chars** before reasoning.
4. **Default concise mode** and expand on demand.
5. **TTS-on-demand** instead of always-on.
6. **Cache fixed response snippets** for acknowledgements.
7. **Keep prompt prefix stable** to improve cache hit rate.
8. **Avoid changing toolset mid-session**.

## Reliability guardrails

- If STT returns low confidence or gibberish:
  - Retry once with same language.
  - If still poor, ask user to repeat with a short prompt.
- Never fabricate transcript meaning.

## Suggested telemetry fields

- `channel` (telegram/discord)
- `audio_seconds`
- `stt_provider`, `stt_latency_ms`, `stt_cost`
- `llm_model`, `input_tokens`, `output_tokens`, `llm_cost`
- `tts_enabled`, `tts_seconds`, `tts_cost`
- `cache_hit_rate` (if available)
- `turn_total_cost`, `turn_total_latency_ms`
