# IA no es amor — lo que la IA no puede hacer (y lo que te ayuda a hacer)

[![IA no es amor](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-ia-n-amor/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

Seis comerciales emotivos hechos con IA (Agnes + Kling) sobre el límite de la IA, y el kit abierto para que hagas los tuyos.

**Guía (PT · EN · ES):** https://linnoff88-dev.github.io/arckhe-ia-n-amor/guia/es/ · Contenido abierto y gratuito de [ARCKHÉ AI](https://linnoff88-dev.github.io/arckhe-ia-n-amor/arckhe-ia-n-amor).

## Qué es

Un kit gratis con **6 comerciales de 30 a 36 segundos hechos con IA** y todo lo que los hizo: los guiones, los prompts y los programas.
Tres comerciales muestran lo que la IA nunca va a saber (el olor de la cocina de la abuela, el grito del padre en la tribuna, seis años de espera por un abrazo).
Tres muestran lo que ella ayudó a alguien a tener el valor o la capacidad de hacer (la carta al padre, la pastelería, la primera nota).
La guía explica también por qué la "IA villana" se volvió publicidad fácil y cómo usar ese contraste en tu proyecto sin mentir.

- **Roadmap (entender):** la [guía](https://linnoff88-dev.github.io/arckhe-ia-n-amor/guia/es/), con las 4 partes.
- **Playbook (construir desde cero):** [PLAYBOOK.md](PLAYBOOK.md).
- **Kit (usar):** la carpeta `kit/` de este repositorio.

## La idea

Un comercial de fin de año de una marca de chocolate abrió con una pregunta escrita en un chat de IA y cerró con:
"el amor no es inteligente, ni artificial". La IA se volvió la villana fácil de la publicidad emotiva (ver [FONTES.md](FONTES.md)).
Este proyecto toma los dos extremos:

| Serie | Enfoque | Comerciales |
|---|---|---|
| **A — "La IA no sabe"** | IA villana: sabe el dato, no sabe el sentimiento | la receta de la abuela · la tribuna · el desembarque |
| **B — "La IA no es amor, pero puede ser el puente"** | la IA hace lo que no tenías el valor o la capacidad de hacer | la carta al padre · la pastelería de Doña Cida · la primera nota de Don Antônio |

## El kit

```
kit/
├── motor/
│   ├── comercial.py   # orquesta todo a partir de un spec JSON
│   ├── agnes.py       # imagen (anclas y cuadros) + clip de objeto/detalle — Agnes AI
│   ├── kling.py       # clip de rostro/emoción — Kling con TU suscripción (CLI oficial)
│   ├── voz.py         # narración con voz clonada local + verificación por transcripción
│   └── graficos.py    # pantalla fría del chat y cartela final (texto exacto, en código)
├── comerciais/        # los 6 guiones en JSON (a1…a3, b1…b3) — copia uno para hacer el tuyo
└── prompts/           # guion, imagen y movimiento, IA villana en tu proyecto, valor y capacidad
```

Requisitos previos: Python 3 + Pillow, ffmpeg (con libass), `AGNES_API_KEY` en un `.env`, la CLI `kling`
(`npm i -g @klingai/cli-global` + `kling login`), un TTS local con tu voz (usamos
[inemavox](https://github.com/linnoff88-dev/inemavox) con Chatterbox). La banda sonora se genera en código (`trilha.py`); para usar tu propia música con licencia, guárdala en `obra/<id>/musica.wav`.

## Instalación técnica

Los requisitos previos (versiones probadas), el costo medido, el árbol de archivos y cada paso con su verificación están en el [PLAYBOOK.md](PLAYBOOK.md). Resumen:

- Python 3 con `numpy`, `scipy`, `Pillow`; `ffmpeg`; fuentes Montserrat ExtraBold y DejaVu Sans.
- Agnes: `AGNES_API_KEY=<SUA_CHAVE>` en un `.env` en la raíz (fuera del git).
- Kling: CLI oficial `kling` con la sesión iniciada en tu suscripción (`kling login`).
- Voz: [inemavox](https://github.com/linnoff88-dev/inemavox) (Chatterbox + Whisper) con un wav de tu voz en `VOZ_REF`, o tus grabaciones en `obra/<id>/voz/`.
- Prueba sin IA: `cd kit/motor && python3 trilha.py /tmp/m.wav --seg 30` (genera 30 s de pista musical).

## El proceso, de principio a fin

| # | Paso | Comando | Quién |
|---|---|---|---|
| 1 | Elegir el enfoque (A o B) y escribir el guion | `kit/prompts/01-roteiro-comercial.md` | 🧠 tú + IA |
| 2 | Guardar el guion como spec | copiar `kit/comerciais/a1-receita.json` | 🧠 |
| 3 | Generar anclas y cuadros, y verificar | `python3 kit/motor/comercial.py <spec> --ate imagens` | ⚙️ Agnes |
| 4 | Generar y verificar la narración | `… --ate voz` | ⚙️ voz local + Whisper |
| 5 | Animar las escenas (Kling para rostro, Agnes para detalle) | `… --ate clipes` | ⚙️ Kling + Agnes |
| 6 | Pantalla del chat, cartela y música | `… --ate musica` | ⚙️ |
| 7 | Montar (disolvencia, subtítulos, −14 LUFS) y sacar la hoja de contacto | `… --folha` | ⚙️ ffmpeg |
| 8 | Mirar la hoja y el video; rehacer solo la escena torcida (borra su archivo y ejecuta de nuevo) | — | 🧠 |
| 7b | **Kit barato (solo imágenes y voz, sin Kling):** se salta el paso 5; cada escena es una imagen fija con movimiento de cámara hecho en código | `… --modo imagens [--formato 916] --folha` → `saida/<id>[-916]-imagens.mp4` | ⚙️ ffmpeg |
| 9 | Publicar (YouTube, Telegram) | `yt-pubx` / tema en Telegram | ⚙️ |

Costo medido: Kling `v3_0_turbo` 720p = **8 créditos por segundo** (un clip de 5 s = 40). Agnes: gratis, cola lenta.

## Licencia
MIT. Los comerciales son originales; no se usa ninguna marca, personaje ni fragmento de comerciales de terceros.
