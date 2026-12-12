# Canal — comerciais-ia-emocao (só acrescentar; nunca reescrever)

Conhecimento do projeto que a compactação perde: fatos descobertos, aprendizados, glossário, armadilhas, onde estão as coisas.
Não é estado da tarefa (isso vai em state/plan/progress). Preencha cedo — o hook avisa na faixa 1 (~50% do contexto).

Formato: `- AAAA-MM-DD HH:MM · fato|aprendizado|glossário|armadilha · texto`

- 2026-12-04 01:20 · armadilha · Agnes vídeo keyframe recusa aspect_ratio (HTTP 400) desde 12/2026.
- 2026-12-04 01:20 · armadilha · chatterbox lê "A IA" como "aí": usar "A inteligência artificial" no início, "ela" no meio.
- 2026-12-04 01:20 · fato · Kling v3 turbo 720p = 8 créditos/s; 6 comerciais = 760 créditos (saldo 1564.8).
- 2026-12-04 01:20 · fato · quadros tirados de saida/*.mp4 trazem legenda gravada: para o guia usar obra/<id>/img/*.png.
- 2026-12-04 · fato · Lote C (amor jovem: c1-primeiro-amor, c2-nao-correspondido, c3-ciume; Kling nas cenas de rosto) e D (adrenalina: d1-cume, d2-salto, d3-onda; só Agnes) — specs em kit/comerciais, imagens conferidas em obra/<id>/img (5 refeitas). Clipes ainda NÃO gerados; Kling 1564.8 intacto.
- 2026-12-04 · armadilha · mp4 saía yuv444p (ass converte cor) → "vídeo não compatível"; corrigido com format=yuv420p + -pix_fmt. Envio ao v3: script envia-v3-arquivo.sh manda mp4 como documento; usar cópia com sendVideo (scratchpad envia-v3-video.sh) ou supports_streaming.
- 2026-12-04 · fato · Original de referência: https://youtu.be/o9geG9JZAto?t=47 (não há link do Facebook registrado).
- 2026-12-04 · fato · kit/motor/prompts.py gera fichas kit/prompts/comerciais/<id>.md a partir dos specs (rodar de novo após mudar falas).
- 2026-12-04 · armadilha · comercial.py pula arquivos que existem (voz/*.wav, chat.mp4, cartela.mp4, musica.wav): ao refazer, mover para obra/<id>/v1/.
- 2026-12-04 · fato · ElevenLabs: ELEVENLABS_API_KEY/VOICE_ID em ~/projetos/openpcbotv2/.env; autorizado SÓ para narração. Música continua em código.
- 2026-12-04 · armadilha · Conferência de voz reprova "pra"→"para" do transcritor: acrescentar equivalência.
- 2026-12-04 · aprendizado · Nível da música: não mexer em musica_vol para salto interno; trilha.nivelar() controla. Variantes michele/amanda não têm spec: rodar só comercial.musica + comercial.montar com D=obra/a1-receita-<voz>.
- 2026-12-04 05h · decisão Nei · voz = Michele (ElevenLabs FIEA0c5UHH9JnvWaQrXS, eleven_v3 "[emotional] [softly]"); Amanda (oi8rgjIfLgJRsQ6rbZh3) guardada p/ teste; Ana reprovada. Memória em ~/.claude/projects/-home-nmaldaner-projetos-ia-n-amor/memory/.
- 2026-12-04 05h · decisão Nei · música varia por cena mas "ainda um pouco alta" → musica_vol 1.3; CTA com voz ("Em dois mil e vinte e sete, aprenda inteligência artificial sem perder o amor. ARCKHÉ."); todos em 16:9 E 9:16 com imagens próprias; "pode fazer todas e publicar nos canais"; "publique tudo no portal também".
- 2026-12-04 · fato · Outra sessão (bot v3, Sonnet) mexe neste repo em paralelo: commit 45087d0 criou trilha.nivelar(). Conferir git log antes de editar.
- 2026-12-04 · fato · Variantes de teste do A1: specs em obra/teste-specs/a1-receita-{michele,amanda}.json (obra/ fora do git).
- 2026-12-04 · plano · 9:16 = pasta obra/<id>/v916 (voz e anc por symlink), imagens Agnes 736x1312 recompostas a partir do quadro 16:9, clipes 9:16 todos na Agnes (Kling estouraria o teto de 1.500 créditos). Saída saida/<id>-916.mp4.
