# PLAYBOOK — da pasta vazia ao seu comercial emocional feito com IA

> Roadmap (entender): [o guia](https://linnoff88-dev.github.io/arckhe-ia-n-amor/guia/) · Playbook (construir): este arquivo · Kit (usar): a pasta `kit/`.

## 1. O que você vai construir

Um programa que transforma **um roteiro em JSON** num **comercial de 30 a 40 segundos**, em 1920×1080 e no volume padrão da internet (−14 LUFS). O comercial abre numa tela fria de chat, segue com cinco cenas narradas e fecha numa frase final com o logo.
Roda no seu computador, quando você manda. Cada etapa pode ser refeita sozinha: apague o arquivo torto e rode de novo.

```
roteiro.json
   │
   ├─ ancoras  ── Agnes ──► rosto-modelo de cada personagem        obra/<id>/anc/*.png
   ├─ imagens  ── Agnes ──► 1º quadro de cada cena (com o rosto)   obra/<id>/img/*.png
   ├─ voz      ── voz local + Whisper ──► falas conferidas         obra/<id>/voz/*.wav
   ├─ clipes   ── Kling (rosto) | Agnes (objeto) ──► movimento     obra/<id>/clip/*.mp4
   ├─ graficos ── código ──► tela do chat + cartela final          obra/<id>/chat.mp4, final.mp4
   ├─ musica   ── código ──► trilha de piano                       obra/<id>/musica.wav
   └─ montar   ── ffmpeg ──► dissolve, legenda, −14 LUFS           saida/<id>.mp4
```

Termos usados aqui:
- **Agnes**: serviço de IA que gera imagens e vídeos curtos. Hoje não cobra por chamada; precisa de uma chave de API (uma senha de acesso para programas).
- **Kling**: gerador de vídeo por assinatura. Segura melhor o rosto e o gesto. Usado pela CLI oficial `kling` (um programa de linha de comando).
- **Âncora (rosto-modelo)**: a primeira imagem de cada personagem. Todas as cenas usam essa imagem como referência, para a avó continuar sendo a mesma avó.
- **LUFS**: medida de volume. −14 LUFS é o volume em que YouTube e redes tocam sem abaixar o seu vídeo.

## 2. Antes de começar

| Você precisa de | Versão testada | Para quê |
|---|---|---|
| Linux (ou macOS) | Ubuntu 24.04 | onde tudo roda |
| Python 3 com `numpy`, `scipy`, `Pillow` | 3.12 · numpy 2.4 · scipy 1.18 · Pillow 10.2 | trilha e gráficos |
| `ffmpeg` / `ffprobe` | 6.1 | montagem |
| Fonte Montserrat ExtraBold em `~/.local/share/fonts/Montserrat-ExtraBold.ttf` e DejaVu Sans | — | frase final e legenda |
| Chave da Agnes | — | imagens e clipes de objeto |
| CLI `kling` logada na sua conta | 0.2.1 | clipes com rosto |
| Uma voz para narrar: o [inemavox](https://github.com/linnoff88-dev/inemavox) (Chatterbox + Whisper) com um wav de 10–20 s da sua voz | — | narração conferida |
| Claude Code ou Codex | — | escrever o roteiro com você |

**Custo medido em 04/12/2026:** Kling `kling-video-v3_0_turbo` em 720p = **8 créditos por segundo** (clipe de 5 s = 40). Os 6 comerciais do repo gastaram **760 créditos** em 17 clipes. A Agnes não cobrou nada (11 âncoras, 30 cenas, 11 clipes). Voz e montagem rodam no seu computador.

## 3. A árvore final

```
ia-n-amor/
├── kit/
│   ├── motor/
│   │   ├── comercial.py   # orquestra as 7 etapas a partir do roteiro JSON
│   │   ├── agnes.py       # imagem e clipe de objeto pela Agnes (com retomada do job)
│   │   ├── kling.py       # clipe de rosto pelo Kling; guarda o pedido antes de esperar
│   │   ├── voz.py         # fala com voz clonada + conferência por transcrição (≥ 85%)
│   │   ├── graficos.py    # tela fria do chat (digita, apaga) e cartela final
│   │   └── trilha.py      # trilha de piano + pad gerada em código, sem direitos de terceiros
│   ├── comerciais/        # 6 roteiros prontos (a1…a3, b1…b3)
│   └── prompts/           # 01 roteiro · 02 imagem e movimento · 03 IA vilã no seu projeto · 04 coragem
├── .env                   # AGNES_API_KEY=<SUA_CHAVE>  (fora do git)
├── obra/<id>/             # tudo o que cada comercial gera (fora do git)
└── saida/<id>.mp4         # o comercial pronto (fora do git)
```

## 4. Passos

### Passo 1 — Baixar o kit e conferir as dependências
🧠 você · ⚙️ terminal

```bash
git clone https://github.com/linnoff88-dev/arckhe-ia-n-amor.git ~/projetos/ia-n-amor
cd ~/projetos/ia-n-amor
python3 -c "import numpy, scipy, PIL; print('python ok')"
ffmpeg -version | head -1
ls ~/.local/share/fonts/Montserrat-ExtraBold.ttf /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
```
Conferência: `python ok`, a versão do ffmpeg e os dois arquivos de fonte listados.
Falta fonte? Baixe a Montserrat no Google Fonts e copie o `Montserrat-ExtraBold.ttf` para `~/.local/share/fonts/`.

### Passo 2 — Ligar a Agnes e o Kling
🧠 você

```bash
echo 'AGNES_API_KEY=<SUA_CHAVE>' > .env       # o .gitignore já deixa o .env fora do git
kling login                                    # abre o navegador na sua conta
kling account                                  # mostra o saldo de créditos
```
Conferência: `kling account` mostra o seu saldo. O `.env` não aparece em `git status`.

### Passo 3 — Testar as peças que rodam sem nenhuma IA
⚙️ script

```bash
cd kit/motor
python3 graficos.py chat /tmp/chat.mp4 '[["pausa",0.5],["digita","Qual a receita do bolo da minha vó?"],["pausa",1]]'
python3 graficos.py cartela /tmp/final.mp4 "A IA não é amor." "Quem ama é você." --seg 4.5
python3 trilha.py /tmp/musica.wav --seg 30 --clima saudade
for f in /tmp/chat.mp4 /tmp/final.mp4 /tmp/musica.wav; do ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"; done
```
Conferência: três durações aparecem (a do chat acompanha a digitação; a cartela ≈ 4,5; a trilha = 30,0).
Abra `/tmp/chat.mp4` e confira: fundo escuro, a pergunta sendo digitada letra a letra.

### Passo 4 — Escrever o roteiro com a sua IA
🧠 você · 🤖 Claude Code/Codex

Cole no Claude Code ou no Codex, aberto na pasta do kit:

```
Leia kit/prompts/01-roteiro-comercial.md e o exemplo kit/comerciais/a1-receita.json.
Quero um comercial sobre: <a sua história>. Abordagem: <"a IA não sabe" ou "a IA não é amor, mas pode ser a ponte">.
Escreva comigo, uma parte de cada vez: a pergunta digitada no chat, 5 cenas (cada uma com img e mov em inglês e
uma fala curta em português) e a frase final. Regras: números por extenso; no começo da frase escreva
"A inteligência artificial", nunca "A IA" (a voz lê "aí"); cena com rosto e gesto = motor "kling", cena de
objeto ou mão = motor "agnes"; personagem com rosto vai em "personagens" e nas "refs" da cena (no máximo 2).
Salve em kit/comerciais/<id>.json só depois do meu ok.
```
Conferência: `python3 -c "import json;s=json.load(open('kit/comerciais/<id>.json'));print(s['id'],len(s['cenas']))"` → `<id> 5`.

### Passo 5 — Gerar os rostos e as cenas, e olhar a folha
⚙️ Agnes · 🧠 você

```bash
python3 kit/motor/comercial.py kit/comerciais/<id>.json --ate imagens
ls obra/<id>/anc obra/<id>/img
```
Conferência: um png por personagem em `anc/` e um por cena em `img/` (c1…c5).
Abra as imagens. Pessoa trocou de rosto ou de roupa? Apague só aquele `img/cN.png` e rode o mesmo comando de novo.
Se ainda trocar, ponha as duas âncoras em `refs` (o limite é 2; com 3 a imagem piora).

### Passo 6 — Narrar e conferir a voz
⚙️ voz local + Whisper

```bash
export INEMAVOX=~/projetos/inemavox      # onde está o inemavox
cp ~/minha-voz.wav voz-ref.wav            # 10–20 s da sua voz, limpa (ou: export VOZ_REF=/caminho/da/voz.wav)
python3 kit/motor/comercial.py kit/comerciais/<id>.json --ate voz
```
Conferência: cada fala imprime `voz cN.wav (NN%): <o que o Whisper ouviu>` com NN ≥ 85. Se uma fala falhar três vezes, o programa para e diz qual: reescreva a frase no JSON (número por extenso, "ela" em vez de "a IA") e rode de novo.
Sem voz clonada? Grave você mesmo cada fala no celular, converta para wav e salve como `obra/<id>/voz/<cena>.wav` (`chat.wav`, `c1.wav`… `final.wav`): o programa usa o arquivo que já existe.

### Passo 7 — Dar movimento às cenas
⚙️ Kling + Agnes · 🧠 você (antes, confira o custo)

Custo: some os segundos das cenas `kling` (cada uma dura a fala + ~2 s) e multiplique por 8. Cinco cenas Kling de 6 s ≈ 240 créditos.

```bash
kling account                                       # saldo antes
python3 kit/motor/comercial.py kit/comerciais/<id>.json --ate clipes
kling account                                       # saldo depois
```
Conferência: `ls obra/<id>/clip/*.mp4` lista c1…c5. Cada clipe Kling tem ao lado um `.kling.json` com o pedido: se a conexão cair, rodar de novo **retoma o mesmo pedido, sem pagar outra vez**. Clipe da Agnes guarda o `.job` com o mesmo fim.

### Passo 8 — Gráficos, trilha e montagem
⚙️ ffmpeg

```bash
python3 kit/motor/comercial.py kit/comerciais/<id>.json --folha
ffmpeg -i saida/<id>.mp4 -af ebur128 -f null - 2>&1 | grep -A1 "Integrated" | tail -1
```
Conferência: `saida/<id>.mp4` existe, a medida mostra `I: -14.x LUFS` (entre −15 e −13), e `obra/<id>/folha.jpg` mostra 16 quadros do filme.
Quer uma música sua (com licença)? Salve como `obra/<id>/musica.wav` antes deste passo; a trilha gerada não é criada por cima.
Logo próprio na cartela: `export LOGO=/caminho/logo.png` (sem LOGO, a cartela sai só com o texto).

### Passo 9 — Olhar como espectador e refazer só o que está torto
🧠 você

Assista do começo ao fim, com som. Para refazer uma parte, apague o arquivo dela e rode o passo 8 de novo:

| Problema | Apague | Rode |
|---|---|---|
| cena com outra pessoa | `obra/<id>/img/cN.png` e `clip/cN.mp4` (+ `.kling.json`) | `--folha` |
| fala errada | `obra/<id>/voz/cN.wav` | `--folha` |
| chat cortado | `obra/<id>/chat.mp4` | `--folha` |
| montagem | `saida/<id>.mp4` | `--folha` |

Conferência: o vídeo novo tem a cena corrigida e continua em −14 LUFS.

## 5. Agendamento e monitoramento

Não há agendamento: cada comercial roda quando você manda. Para deixar rodando e sair:

```bash
nohup python3 kit/motor/comercial.py kit/comerciais/<id>.json --folha > obra/<id>.log 2>&1 &
tail -f obra/<id>.log          # acompanhar
pkill -f "comercial.py kit/comerciais/<id>.json"   # parar
```
O log mostra cada imagem, fala e clipe. A fila da Agnes chega a 25 minutos por clipe: o programa espera até 45 minutos por clipe e, passou disso, avisa para rodar de novo, que retoma o pedido.

## 6. Quando der errado (erros reais deste projeto)

| Sintoma | Causa | Correção |
|---|---|---|
| Agnes vídeo: HTTP 400 "keyframe mode cannot set aspect_ratio" | a API mudou em 12/2026 | o `agnes.py` já não manda `aspect_ratio`; a proporção segue a imagem |
| A voz diz "aí não sabe" | a voz lê "A IA" emendado | começo de frase: "A inteligência artificial"; meio: "ela" |
| Conferência reprova fala certa ("avó", "20") | o Whisper escreve diferente | o `voz.py` já normaliza (vó/avó, número por extenso) |
| Tela do chat corta a pergunta | o segmento durava só a fala | o `comercial.py` usa a maior duração entre fala e digitação |
| Kling: "too many requests" sem id | limite de pedidos | não cobra; apague o `.kling.json` sem id e rode de novo |
| Agnes imagem: HTTP 400 com prompt em português | filtro da API | escreva `img` e `mov` em inglês |
| Pessoa muda de rosto entre cenas | cena sem referência | ponha a âncora (até 2) em `refs` e refaça só a cena |

## 7. Próximos passos

- **Vertical (9:16) para Reels:** gere as cenas com `size='736x1312'` em `agnes.imagem` e troque 1920×1080 por 1080×1920 no `comercial.py` (escala, corte e `PlayResX/Y` da legenda) e em `W, H` do `graficos.py`.
- **Outra língua:** traduza as `fala` e a `final`, troque o `VOZ_REF` e o `--lang` em `voz.py`.
- **Seu negócio:** antes do roteiro, rode `kit/prompts/03-ia-vila-no-seu-projeto.md` (o teste da honestidade) ou `04-coragem-e-capacidade.md`.
