# Goal — ia-n-amor: 6 comerciais emocionais sobre IA + projeto/kit/guia + publicação

Pedido do Nei (04/12/2026, citado):
> "quero um projeto do q a ia nao pode fazer como o video ja explica, tambem uma sessao a ia vilao se tornoou alvo da publciidade facil emocional, uma sessao como usar a ia vliao nos seus proejtos, tamebm outra sessao a ia faz o q vc nao tinha coragem ou capacidade de fazer. ou seja lem dos teus 5 pontos. vmaos criar 3 comerciais usando king e agnes para amostrar este lado emocionalk e mais 3 mostrando o lado q ela pode ajudar, sempre pegando a emocao temos duas abordagem a ia vilao e a ia nao é amor ou alguma maias q vc queriam, faca os kit s com prompts e motrores uteils apŕa as epssoas e publique os videos no arckhe.tds arckhe.ncia e no lives1,3,4,7,11,12 pode ser as duvias versoes em cada um."

Referência: comercial Sonho de Valsa (youtu.be/o9geG9JZAto) — só referência de estrutura; nada da marca entra.

## Critérios de pronto (nível 3+)

1. `ls ~/projetos/arckhe-ia-n-amor/saida/*.mp4 | wc -l` → 6 (a1,a2,a3,b1,b2,b3), cada um 30–60 s (`ffprobe`), 1920x1080, áudio −14 LUFS ±1.
2. Folha de contato de cada comercial conferida (Read) e defeitos relatados em `progress.md`.
3. Cada fala da narração conferida por transcrição (≥ 85% igual ao texto).
4. Kling: créditos gastos ≤ 1.500 (`kling account` antes/depois em `decisions.md`).
5. Repo `linnoff88-dev/ia-n-amor` no ar com README (processo do início ao fim), `PLAYBOOK.md`, `kit/` (motores + prompts + specs), `guia/index.html` + `guia/en/` + `guia/es/` com as seções: o que a IA não pode fazer · IA vilã como publicidade fácil · como usar a IA vilã nos seus projetos · a IA faz o que você não tinha coragem/capacidade · 5 pontos da análise. `curl -sI https://linnoff88-dev.github.io/arckhe-ia-n-amor/guia/` → 200.
6. Nada da Lacta/Sonho de Valsa (vídeo, transcrição) no repo: `git ls-files | grep -i video/` → vazio.
7. Publicação (após o protótipo aprovado pelo Nei — regra "protótipo antes do lote"): YouTube lives1,3,4,7,11,12 e Telegram ARCKHÉ AI.TDS + ARCKHÉ AI.NCIA, com os links registrados em `progress.md`.

## Travas
- Kling: teste de custo de 1 clipe antes do lote; 720p, sem áudio nativo.
- Publicar só o que passou na conferência de quadros.
