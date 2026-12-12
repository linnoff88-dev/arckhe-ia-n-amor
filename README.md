# IA não é amor — o que a IA não pode fazer (e o que ela te ajuda a fazer)

[![IA não é amor](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-ia-n-amor/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

Seis comerciais emocionais feitos com IA (Agnes + Kling) sobre o limite da IA, e o kit aberto para você fazer os seus.

**Guia (PT · EN · ES):** https://linnoff88-dev.github.io/arckhe-ia-n-amor/guia/ · Conteúdo aberto e gratuito do [ARCKHÉ AI](https://linnoff88-dev.github.io/arckhe-ia-n-amor/arckhe-ia-n-amor).

## O que é

Um kit grátis com **6 comerciais de 30 a 36 segundos feitos com IA** e tudo o que os fez: os roteiros, os prompts e os programas.
Três comerciais mostram o que a IA nunca vai saber (o cheiro da cozinha da vó, o grito do pai na arquibancada, seis anos de espera por um abraço).
Três mostram o que ela ajudou alguém a ter coragem ou capacidade de fazer (a carta para o pai, a confeitaria, o primeiro bilhete).
O guia explica também por que a "IA vilã" virou publicidade fácil e como usar esse contraste no seu projeto sem mentir.

- **Roadmap (entender):** o [guia](https://linnoff88-dev.github.io/arckhe-ia-n-amor/guia/), com as 4 partes.
- **Playbook (construir do zero):** [PLAYBOOK.md](PLAYBOOK.md).
- **Kit (usar):** a pasta `kit/` deste repositório.

## A ideia

Um comercial de fim de ano de uma marca de chocolate abriu com uma pergunta digitada num chat de IA e fechou com:
"o amor não é inteligente, nem artificial". A IA virou a vilã fácil da publicidade emocional (ver [FONTES.md](FONTES.md)).
Este projeto pega as duas pontas:

| Série | Abordagem | Comerciais |
|---|---|---|
| **A — "A IA não sabe"** | IA vilã: ela sabe o dado, não sabe o sentimento | a receita da vó · a arquibancada · o desembarque |
| **B — "A IA não é amor, mas pode ser a ponte"** | a IA faz o que você não tinha coragem ou capacidade de fazer | a carta para o pai · a confeitaria da Dona Cida · o primeiro bilhete do Seu Antônio |

## O kit

```
kit/
├── motor/
│   ├── comercial.py   # orquestra tudo a partir de um spec JSON
│   ├── agnes.py       # imagem (âncoras e quadros) + clipe de objeto/detalhe — Agnes AI
│   ├── kling.py       # clipe de rosto/emoção — Kling pela SUA assinatura (CLI oficial)
│   ├── voz.py         # narração com voz clonada local + conferência por transcrição
│   └── graficos.py    # tela fria do chat e cartela final (texto exato, em código)
├── comerciais/        # os 12 roteiros em JSON (a1…d3) — copie um para fazer o seu
└── prompts/           # roteiro, imagem e movimento, IA vilã no seu projeto, coragem e capacidade,
                       # e 05: o que a IA não consegue (estratégia + 6 prompts)
```

Pré-requisitos: Python 3 + Pillow, ffmpeg (com libass), `AGNES_API_KEY` num `.env`, a CLI `kling`
(`npm i -g @klingai/cli-global` + `kling login`), um TTS local com a sua voz (usamos o
[inemavox](https://github.com/linnoff88-dev/inemavox) com Chatterbox). A trilha é gerada em código (`trilha.py`); para usar uma música sua, com licença, salve-a em `obra/<id>/musica.wav`.

## Instalação técnica

Pré-requisitos (versões testadas), custo medido, a árvore de arquivos e cada passo com a sua conferência estão no [PLAYBOOK.md](PLAYBOOK.md). Resumo:

- Python 3 com `numpy`, `scipy`, `Pillow`; `ffmpeg`; fontes Montserrat ExtraBold e DejaVu Sans.
- Agnes: `AGNES_API_KEY=<SUA_CHAVE>` num `.env` na raiz (fora do git).
- Kling: CLI oficial `kling` logada na sua assinatura (`kling login`).
- Voz: [inemavox](https://github.com/linnoff88-dev/inemavox) (Chatterbox + Whisper) com um wav da sua voz em `VOZ_REF`, ou as suas gravações em `obra/<id>/voz/`.
- Teste sem IA: `cd kit/motor && python3 trilha.py /tmp/m.wav --seg 30` (gera 30 s de trilha).

## O processo, do início ao fim

| # | Passo | Comando | Quem |
|---|---|---|---|
| 1 | Escolher a abordagem (A ou B) e escrever o roteiro | `kit/prompts/01-roteiro-comercial.md` | 🧠 você + IA |
| 2 | Salvar o roteiro como spec | copiar `kit/comerciais/a1-receita.json` | 🧠 |
| 3 | Gerar âncoras e quadros, e conferir | `python3 kit/motor/comercial.py <spec> --ate imagens` | ⚙️ Agnes |
| 4 | Gerar e conferir a narração | `… --ate voz` | ⚙️ voz local + Whisper |
| 5 | Animar as cenas (Kling para rosto, Agnes para detalhe) | `… --ate clipes` | ⚙️ Kling + Agnes |
| 6 | Tela do chat, cartela e música | `… --ate musica` | ⚙️ |
| 7 | Montar (dissolve, legenda, −14 LUFS) e tirar a folha de contato | `… --folha` | ⚙️ ffmpeg |
| 8 | Olhar a folha e o vídeo; refazer só a cena torta (apague o arquivo dela e rode de novo) | — | 🧠 |
| 7b | **Kit barato (só imagens e voz, sem Kling):** pula o passo 5; cada cena vira imagem parada com movimento de câmera em código | `… --modo imagens [--formato 916] --folha` → `saida/<id>[-916]-imagens.mp4` | ⚙️ ffmpeg |
| 9 | Publicar (YouTube, Telegram) | `yt-pubx` / tópico no Telegram | ⚙️ |

Modo só imagens: custo de vídeo zero; o comercial de 39 s monta em ~25 s depois das imagens e da voz. Câmera por cena no spec: `"camera": "aproxima" | "afasta" | "lado" | "sobe"` (padrão: alterna).

Custo medido: Kling `v3_0_turbo` 720p = **8 créditos por segundo** (um clipe de 5 s = 40). Agnes: grátis, fila lenta.

## Licença
MIT. Os comerciais são originais; nenhuma marca, personagem ou trecho de comercial de terceiros é usado.
