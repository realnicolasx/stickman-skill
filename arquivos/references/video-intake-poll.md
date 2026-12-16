# Video intake poll (enquete de produção)

Whenever the user asks to make/produce a video ("faz um vídeo", "vamos produzir", "make a video", `/directing-stickman-videos` with no full brief), run this poll **before** any rendering or paid generation. Skip only the questions the user already answered in their message (e.g. "B9 9:16 sobre café" skips steps 1–2). Ask in the user's language.

Use the host's multiple-choice question tool (in Claude Code: `AskUserQuestion`). On hosts without one, show the same options as a short numbered list and wait for the answer.

**Nothing is spent before step 4 is answered:** no speech generation, no voice previews, no transcription. Listing voices and `estimate_only` price checks are free and allowed.

## Step 1 — style, format and duration (one poll, three questions)

**Question 1 · Estilo** (single choice)

| Option | Description to show |
| --- | --- |
| B9 · Quadro branco (Recommended) | Desenho ao vivo em fundo creme, traço preto com cores que explicam (azul, vermelho, amarelo, verde). Ideal para explicar ideias, dinheiro, ciência, curiosidades. |
| B3 · TV Retrô | Tela CRT antiga, clima de mistério/suspense, silhuetas brancas com toques de vermelho. Ideal para mistérios, casos estranhos, psicologia. |
| B7 · Pixel art | Cenas em pixel art estilo videogame, personagem pequeno vivendo a história. Ideal para histórias, lições de vida, jornada/superação. |

**Question 2 · Formato** (single choice)

| Option | Description to show |
| --- | --- |
| 9:16 vertical | Shorts, Reels, TikTok. |
| 16:9 horizontal | YouTube tradicional. |

If the user already said where it will be posted, preselect accordingly (TikTok/Reels/Shorts → 9:16) and skip the question.

**Question 3 · Duração** (single choice; the tool's "Other" is the custom field: tell the user in the question text to type any time there, e.g. "40 s" or "1 min 20")

| Option | Description to show |
| --- | --- |
| 30 s | Curto e direto, ideal para Shorts/Reels/TikTok. |
| 45 s (Recommended for 9:16) | Tempo bom para história com virada no final. |
| 60 s (Recommended for 16:9) | Mais espaço para explicar e mostrar exemplos. |
| 90 s | Explicação mais completa. |

Mark "(Recommended)" only on the option that matches the chosen format. Accept any custom time the user types (seconds or minutes); if it is outside 15 s–5 min, confirm once before writing. This duration is the **target length of the whole video**, since the video ends when the narration ends.

## Step 2 — viral topic ideas (second poll)

Generate **4 fresh topic ideas** tailored to the chosen style, format and the user's language/country (Brazilian topics for PT-BR users). Each option:

- `label`: a short, hooky working title (≤ 5–6 words).
- `description`: the hook in one line + why it can go viral (curiosity gap, surprising number, relatable pain, "ninguém te conta isso"…), fitting the chosen duration (do not suggest a different length).

Match the style:

- **B9** — explainers that benefit from drawing step by step: money/personal finance, how-something-works, psychology/habits, science curiosities, "por que X acontece".
- **B3** — mysteries, unexplained events, creepy-but-true facts, psychology experiments, internet legends (no real private individuals; keep true crime respectful and factual).
- **B7** — short stories with a lesson, a character's journey, "e se…" scenarios, motivation through a mini-plot, historical anecdotes.

Rules: no repeated ideas within the conversation; no medical/financial promises, defamation or real private people; avoid topics that require copyrighted characters. The user can always type their own topic via "Other".

## Step 3 — script approval (third poll)

Write the full narration script for the chosen topic **before** choosing or generating any voice. Show it in the chat message right before the poll, numbered by line, exactly as it will be spoken (numbers as the caption form, e.g. "1%"; note the spoken form only if it is unusual). Size the script to the chosen duration: about **2.7 spoken words per second in PT-BR** (≈ 160 words per minute; ≈ 2.5 words/s in English), minus ~0.5 s for the end tail. Show the target, the word count, the estimated spoken duration and the character count. Keep the estimate within ±10% of the target; after the real take exists, report its actual length and do not regenerate the voice only to hit the target exactly (if it is more than 15% off, offer to adjust the script, with the extra credit cost).

Ask one question · **Roteiro**:

| Option | Meaning |
| --- | --- |
| Aprovar roteiro (Recommended) | Go on to the voice poll with this exact text. |
| Mais curto | Tighten to the lower end of the duration and show it again. |
| Mais impactante | Stronger hook/payoff, same length; show it again. |

"Other" lets the user type their own edits. Repeat this step until approved; never generate speech for an unapproved script.

## Step 4 — voice + credit cost (fourth poll)

1. Search voices with `creative_list_voices` (free) in the narration language, filtered for the style's character (B7 warm storyteller, B3 calm/serious/deep, B9 clear/friendly/educational). Do **not** generate samples or read the script with any voice: the user listens to each voice's own `preview_url` on ElevenLabs if they want. No preview costs credits.
2. Price the approved script with `creative_generate_speech` using `estimate_only: true` (same text, model and `generations_count: 1`). This is free. Report the credit cost in the question text, e.g. "≈ 250 créditos ElevenLabs (texto de 524 caracteres, eleven_multilingual_v2)". If the estimate call is unavailable, estimate from the character count and say it is an estimate.
3. Offer **Brian + 5 other voices**. Because the question tool shows at most 4 options per question, ask **two questions in the same poll**:
   - **Voz masculina:** option 1 always `Brian – Conversational & Educational` (voice_id `CEEotQ77rJAbl6nANYsK`, Brazilian male, saved in the user's ElevenLabs account; the user's preferred voice, "(Recommended)" unless the topic clearly needs another character) + 2 other male voices + `Prefiro uma voz feminina`.
   - **Voz feminina:** 3 female voices + `Prefiro uma voz masculina`.
   Each voice `description`: one line on timbre/feel + why it fits this video. Put the credit estimate in the first question's text. The user picks one real voice in one question and the "prefiro…" option in the other; if both questions name a voice, use the one from the first question and say so. Voices come only from `creative_list_voices`; on hosts without a question tool, show the same 6 voices as a numbered list.
   If the narration language is not Portuguese, keep Brian only if he speaks it with `eleven_multilingual_v2`, and say so in his description.
4. Only after the answer: generate the speech once (`generations_count: 1`) with the chosen voice and approved script, and follow [ElevenLabs narration](elevenlabs-narration.md).

## After the poll

Confirm in one line (style · format · duration · topic · voice · credits) and continue the selected style's normal workflow.

## Production defaults that come from this user (apply to every B style)

- **No intermediate images.** Do not send stills, contact sheets or previews to the user while producing, and keep self-inspection images to the minimum (one small final contact sheet at most, only when a real problem is suspected). Check layout numerically (caption widths, reach/IK errors, frame scans) instead. Deliver only the final MP4.
- **The video ends when the narration ends.** No reflective/typewriter end screen, title card or outro: cut about 0.5 s after the last spoken word, with a short audio fade (≈0.4 s) on music/effects. This overrides the B7 "reflective ending" default and any other style's end card unless the user asks for one.
