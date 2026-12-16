# ElevenLabs narration (default narrator for B · Code Engine)

ElevenLabs is the **default narrator for every narrated B film, and always for B3, B7 and B9**. It replaces `edge-tts` as the default; use `scripts/edge-tts-narrate.mjs` only when the user explicitly asks for the free Microsoft voice or when neither ElevenLabs route is available (say so, never switch silently). Style rules that name a specific voice (for example Brian in B4/B9 samples) still apply when the user keeps that voice; ElevenLabs is the provider, the style decides the voice character.

Both routes below end in `scripts/elevenlabs-narrate.mjs`, which writes the same files every renderer already consumes: `narration.wav`, `narration.m4a`, `words.json`, `captions.json`, `timings.json` (plus `provider`, `route`, `voiceId`, `modelId`, `tokenDrift`). The word cleaner keeps accents, so Portuguese/Spanish/French captions align correctly.

## Script file

```json
{
  "voiceId": "<from creative_list_voices or the user — never invented>",
  "voiceName": "<name shown in the list>",
  "modelId": "eleven_multilingual_v2",
  "languageCode": "pt",
  "leadSec": 0.20,
  "tailSec": 0.45,
  "lines": [{ "shot": 1, "text": "Frase falada.", "caption": "Frase falada." }]
}
```

- Narration language = the language the user writes in, unless they choose another. For Brazilian Portuguese use `languageCode: "pt"` and a Brazilian voice.
- Model: `eleven_multilingual_v2` (stable, best for pt/es/fr) by default; `eleven_v3`/`eleven_v4` when the user wants expressive audio tags such as `[whispers]` or `[laughs]`. Do not put audio tags in captions.
- Write numbers, currencies and acronyms in `text` the way they should be spoken ("dez reais", not "R$10") and keep the visual form in `caption`. This keeps `tokenDrift` at 0.

## Route 1 — ElevenLabs connector (MCP), no API key needed

Use this when the `creative_*` ElevenLabs tools are available.

1. **Voice:** chosen by the user in the [intake poll](video-intake-poll.md#step-4--voice--credit-cost-fourth-poll) step 4: Brian – Conversational & Educational (`CEEotQ77rJAbl6nANYsK`) is always offered, plus 5 other voices found with `creative_list_voices` (`languages: ["pt"]` or the narration language; B3 calm/serious/deep, B7 warm storyteller, B9 clear/friendly/informative). Never generate voice samples or script previews to help the choice: the user can play each voice's own free preview on ElevenLabs. Price the approved script first with `creative_generate_speech` + `estimate_only: true` (free) and show the credits in the poll. Reuse the same voice for the whole film and its ratio versions.
2. **One flow:** `creative_create_flow` first, then pass its `flow_id` to every call below.
3. **Speech:** `creative_generate_speech` with the full narration text (all lines joined, exactly as in `script.json`), `voice_id`, `model_id`, `generations_count: 1`. Poll `creative_get_flow_run_status` until `all_completed`. Never call generate again to "retry" — each call is billed.
4. **Word timings:** pin the take with `creative_add_flow_asset_node` (its `generation_id`), then `creative_transcribe_audio` with `model_id: "eleven_scribe_v1"` and `connect_from: [<that node_id>]`. Poll until complete; save the `words` list (or download `words_download_url`) as `scribe.json`.
5. **Download** the speech file from its generation link as `take.mp3` (or `.wav`).
6. **Build the narration package:**

```sh
node scripts/elevenlabs-narrate.mjs /abs/project/script.json /abs/project/audio --audio /abs/project/take.mp3 --words /abs/project/scribe.json
```

If the download host is blocked in the current sandbox, report that specific limitation (and the generation link) instead of falling back to another voice.

## Route 2 — API key

When `ELEVENLABS_API_KEY` is set (and `api.elevenlabs.io` is reachable), one command generates the take **and** exact character timestamps (`/with-timestamps`), no transcription step:

```sh
node scripts/elevenlabs-narrate.mjs /abs/project/script.json /abs/project/audio
```

Never ask the user to paste the key into chat; on hosts that offer a secure credential form, use it.

## Checks before rendering

- `tokenDrift` printed by the script must be `0`, or explained (numbers/symbols spoken as several words). Otherwise fix `text` vs `caption` and rebuild — **do not** regenerate the voice just to fix captions; the import route can be rerun on the same take for free.
- Listen to the actual `narration.wav` once at normal speed: pronunciation of names/numbers, no cut words, natural pace. Regenerate (one new take) only for a real speech defect, with the user's OK if credits matter.
- Record `voiceId`, `voiceName`, `modelId`, route and take link in the project's production record; ElevenLabs output is the user's generated audio under their ElevenLabs plan terms (commercial use depends on their plan — mention it in the delivery notice).
