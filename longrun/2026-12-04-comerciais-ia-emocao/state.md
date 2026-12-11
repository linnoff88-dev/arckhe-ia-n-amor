# Estado — atualizado 2026-12-04 01:20

## Funciona
- 6 comerciais em saida/*.mp4 (30–36 s, 1920x1080, −14.6 a −14.9 LUFS), folhas em obra/<id>/folha.jpg conferidas.
- Kit: kit/motor/{agnes,kling,voz,graficos,trilha,comercial}.py, kit/comerciais/*.json (6), kit/prompts/01–04, README PT, FONTES.md, FALHAS.md.
- Guia: assets prontos em guia/assets (banners PT/EN/ES, grade, quem-*, partes, thumbs, hero = cena do aeroporto). Capa em capa/capa.png (arte genérica de robô; trocar se o Nei reprovar).
- Corpo do guia PT em obra/guia-corpo.html; CSS/JS da referência em obra/guia-css.txt / guia-js.txt.

## Falta
- Revisor independente do guia (em andamento); depois registrar nota. Publicação dos vídeos aguarda o OK do Nei.
- Publicar (YouTube lives1,3,4,7,11,12 + Telegram ARCKHÉ AI.TDS/ARCKHÉ AI.NCIA) SÓ depois do OK do Nei ao piloto (pergunta pendente).

## Como retomar (comandos exatos)
```
cd ~/projetos/ia-n-amor
python3 kit/motor/comercial.py kit/comerciais/a1-receita.json --ate montar
```

## 04/12 04h — ponto atual
- Último: música nivelada e A1 Michele/Amanda reenviados ao v3. Esperando o Nei: OK do piloto, voz (Michele x Amanda) e CTA. Depois: os outros 11 e publicação.

## 04/12 13h — publicado
- 24 vídeos conferidos (folha, yuv420p, −14 LUFS) e no v3 (msgs 2314–2339). Fichas de prompt 9e054c4.
- YouTube: lives1, lives3, lives4, lives7 completos; lives12 8/24 (limite diário); lives11 0/24 (OAuth vencido). Retomar: `obra/yt-publica3.sh` (pula o que já está em obra/logs/yt-links.txt).
- Telegram ARCKHÉ AI.TDS t.me/c/2174331656/5762 · ARCKHÉ AI.NCIA t.me/c/2414677686/1220.
- Guia com os 12 + links (4a9d656/5967010); portal aecfcf0. Revisor 7,5: miniaturas C1/C2/D1/D2 com personagem diferente do vídeo (sugestão pendente ao Nei).
