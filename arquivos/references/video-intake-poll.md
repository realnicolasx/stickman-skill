# Video intake poll (enquete de produção)

Whenever the user asks to make/produce a video ("faz um vídeo", "vamos produzir", "make a video", `/directing-stickman-videos` with no full brief), start with this poll **before** any script, research or rendering. Skip only the questions the user already answered in their message (e.g. "B9 9:16 sobre café" skips everything). Ask in the user's language.

Use the host's multiple-choice question tool (in Claude Code: `AskUserQuestion`). On hosts without one, show the same options as a short numbered list and wait for the answer.

## Step 1 — style and format (one poll, two questions)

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

## Step 2 — viral topic ideas (second poll, after step 1)

Generate **4 fresh topic ideas** tailored to the chosen style, format and the user's language/country (Brazilian topics for PT-BR users). Each option:

- `label`: a short, hooky working title (≤ 5–6 words).
- `description`: the hook in one line + why it can go viral (curiosity gap, surprising number, relatable pain, "ninguém te conta isso"…), and the suggested duration (Shorts 30–60 s; 16:9 60–120 s unless the user asked otherwise).

Match the style:

- **B9** — explainers that benefit from drawing step by step: money/personal finance, how-something-works, psychology/habits, science curiosities, "por que X acontece".
- **B3** — mysteries, unexplained events, creepy-but-true facts, psychology experiments, internet legends (no real private individuals; keep true crime respectful and factual).
- **B7** — short stories with a lesson, a character's journey, "e se…" scenarios, motivation through a mini-plot, historical anecdotes.

Rules: no repeated ideas within the conversation; no medical/financial promises, defamation or real private people; avoid topics that require copyrighted characters. The user can always type their own topic via "Other".

## After the poll

Confirm in one line (style · format · topic · duration · narrator language) and continue the selected style's normal workflow. Narration uses [ElevenLabs](elevenlabs-narration.md) by default: choose a fitting voice and say which one. Do not run a third poll for the voice unless the user asks.
