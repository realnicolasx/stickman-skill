# stickman-skill

Customizações da skill [`directing-stickman-videos`](https://github.com/doorlessai/stickman-video-director) (licença MIT):

1. **Enquete de produção:** todo vídeo novo começa com enquete: estilo (B9 · B3 · B7) + formato (9:16 · 16:9) + duração (30/45/60/90 s ou tempo personalizado) → 4 ideias de temas virais → roteiro completo para aprovar → voz ElevenLabs (Brian sempre como opção + 5 outras, sem prévias pagas) com a estimativa de créditos. Nada é gerado antes da escolha da voz.
   - Sem imagens intermediárias durante a produção (economiza créditos); só o MP4 final é entregue.
   - O vídeo termina quando a narração termina: sem tela final/máquina de escrever (inclusive no B7).
2. **Narração ElevenLabs** como padrão (`scripts/elevenlabs-narrate.mjs`): pelo conector ElevenLabs (voz + transcrição Scribe) ou por chave de API.
3. **B9:** fundo creme `#FBF6E9`, preto dominante e cores com significado (azul = processo, vermelho = problema, amarelo = ideia/destaque, verde = solução); alfabeto com acentos, números 0–9 e `% $ + =`.

![Prévia do B9](b9-preview-creme-cores.png)

## Instalar

```sh
git clone --depth 1 https://github.com/realnicolasx/stickman-skill.git /tmp/stickman-skill
bash /tmp/stickman-skill/install.sh
```

O `install.sh` baixa a versão original da skill fixada no commit `026753a`, aplica os arquivos de `arquivos/` por cima e instala as dependências de Node. `alteracoes.patch` mostra a diferença exata.
