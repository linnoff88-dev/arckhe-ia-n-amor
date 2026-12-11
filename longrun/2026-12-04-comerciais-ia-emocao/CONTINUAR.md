# CONTINUAR — ia-n-amor: conferir os 24 vídeos e publicar

Projeto: `~/projetos/ia-n-amor` (repo público linnoff88-dev/ia-n-amor, autor dos commits `linnoff88-dev <linnoff88-dev@gmail.com>`).
Antes de agir, leia nesta pasta: goal.md → state.md → plan.md → canal.md → últimas linhas de progress.md e decisions.md.

## Onde está
- Lote `obra/lote.sh` (status em `obra/logs/lote-status.txt`, um log por vídeo em `obra/logs/lote-<id>-<169|916>.log`).
- Prontos em 16:9 (conferidos pela folha): a1, a2, a3, b1, b2, b3, c1, c2, c3 → `saida/<id>.mp4`.
- O lote faz d1, d2, d3 em 16:9 e os 12 em 9:16 → `saida/<id>-916.mp4`. Folhas: `obra/<id>/folha.jpg` e `obra/<id>/v916/folha.jpg`.
- A cota grátis de vídeo da Agnes acabou em 04/12: o motor espera e manda 1 pedido a cada 5 min (`kit/motor/agnes.py`, `_vez`). É por isso que demora (~6 h).
- Se alguma linha "FALHOU" aparecer no status: rode `obra/lote.sh` de novo (ele pula o que já tem OK e o arquivo existe).

## Ordens do Nei (citadas, 04/12/2026)
- "a voz da michele" (ElevenLabs FIEA0c5UHH9JnvWaQrXS), "a música deve variar", "ainda a música ficou um pouco alta" (musica_vol 1.3), "podemos por voz no cta".
- "todos vídeos temos de fazer além de 16x9 9x16 e as imagens ser apropriadas".
- "pode fazer todas e publicar nos canais" — canais: YouTube lives1, lives3, lives4, lives7, lives11, lives12; Telegram ARCKHÉ AI.TDS e ARCKHÉ AI.NCIA; "pode ser as duas versões em cada um".
- "publique tudo no portal também".

## O que falta (nesta ordem)
1. Conferir cada vídeo novo: ler a folha (manchete "A IA É O VILÃO" no topo, chat abaixo, cenas sem defeito grosso, cartela, CTA "2027: aprenda IA sem perder o amor." + logo), `ffprobe` (yuv420p, 1080x1920 no 9:16) e LUFS ≈ −14. Vídeo com defeito: corrigir só aquele.
2. `python3 kit/motor/prompts.py ../comerciais/*.json --pasta ../prompts/comerciais` (dentro de `kit/motor`) para atualizar as fichas de prompt; commit + push.
3. Mandar no v3 os 12 em 16:9 e os 12 em 9:16 como VÍDEO (sendVideo, `supports_streaming`), não documento.
4. YouTube pelo yt-pubx (`~/projetos/yt-pubx/yt-pubx publicar <mp4> --canal livesN --contexto "..." --dry-run`, olhar a thumb, depois `--plano`). 16:9 como vídeo normal, 9:16 como Short. Seis canais × 24 arquivos = 144 envios: a cota do YouTube não deixa num dia só; quando der `quotaExceeded`, pare e continue no dia seguinte (ou use `--agendar`). Anote cada link em progress.md.
5. Telegram ARCKHÉ AI.TDS e ARCKHÉ AI.NCIA pela skill `postar-telegram` (um tópico por série ou um tópico com os 12; capa pelo Codex).
6. Guia (`guia/index.html`, `guia/en/`, `guia/es/`): trocar os cartões "Em breve no YouTube" pelos links reais e acrescentar as séries C (amor jovem) e D (adrenalina). Guia sem comandos.
7. Portal (arckhe) pela skill `atualiza-portal`.
8. Revisor independente (Agent general-purpose novo, modelo `~/.claude/runbooks/revisor-independente.md`), nota em `~/projetos/wifi/scripts/revisor-nota.py`.
9. Commit + push (linnoff88-dev). Atualizar state.md/progress.md. Gravar `CONTINUAR.resultado`.

## Travas
- Nunca apagar mensagem no Telegram sem aprovação individual do Nei para cada item.
- Nada de Kling novo (teto do projeto 1.500 créditos; saldo antes do lote C = 1564.8, registrar o saldo final em decisions.md).
- Nenhuma API nova; ElevenLabs só para narração. Nunca imprimir chaves. Nunca mexer no Vercel. Publicar = commit + push.
- Espanhol nunca vai pro lives1 (aqui não há versão ES).
- Outra sessão (bot v3) também mexe neste repo: `git log`/`git status` antes de editar.
