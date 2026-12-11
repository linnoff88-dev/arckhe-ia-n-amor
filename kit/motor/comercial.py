"""Comercial emocional de ponta a ponta a partir de um spec JSON (kit/comerciais/<id>.json).

Etapas (idempotentes — rodar de novo só refaz o que falta):
  ancoras  → Agnes gera o rosto-mãe de cada personagem (consistência entre cenas)
  imagens  → Agnes gera o 1º quadro de cada cena (com 1–2 âncoras de referência)
  voz      → narração local, conferida por transcrição (voz.py)
  clipes   → Kling (gente/emoção) ou Agnes (objeto/detalhe) animam cada quadro
  graficos → tela fria do chat + cartela final (texto exato, em código)
  musica   → trilha gerada em código (trilha.py): piano + pad, sem direitos de terceiros
  montar   → dissolves, narração, legenda, trilha baixa, −14 LUFS → saida/<id>.mp4
Uso:
  python3 comercial.py ../comerciais/a1-receita.json [--ate imagens] [--folha]
"""
import argparse, json, os, subprocess, sys, threading
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import agnes, kling, voz, graficos, trilha  # noqa: E402

RAIZ = AQUI.parent.parent  # raiz do projeto (obra/ e saida/ ficam aqui, fora do git)
X = 0.7                     # duração do dissolve entre segmentos (s)
ENTRA = 0.2                 # a voz da cena entra ainda na fusão: o som puxa a imagem seguinte
LOGO = os.environ.get('LOGO', str(Path.home() / 'projetos/arckhe-design/marca/logo-arckhe-club-horizontal-1200.png'))
ESTILO = ('Cinematic film still from an emotional Brazilian TV commercial, shot on 35mm anamorphic lens, '
          'shallow depth of field, photorealistic natural skin texture, natural cinematic light, vivid but natural '
          'color, no text, no letters, no logos, exactly one of each person, natural anatomy.')
MESMO = 'Same person as in the reference image: same face, same age, same hair, same skin tone, same clothes.'
ETAPAS = ['ancoras', 'imagens', 'voz', 'clipes', 'graficos', 'musica', 'montar']
W, H = 1920, 1080             # --formato 916 troca para 1080x1920


def sh(*a, **k):
    subprocess.run([str(x) for x in a], check=True, **k)


def ancoras(s, D):
    (D / 'anc').mkdir(parents=True, exist_ok=True)
    for nome, prompt in s.get('personagens', {}).items():
        dest = D / 'anc' / f'{nome}.png'
        if not dest.exists():
            agnes.imagem(dest, f'{prompt} Three-quarter view, medium close-up. {ESTILO}')


def imagens(s, D):
    (D / 'img').mkdir(parents=True, exist_ok=True)
    for c in s['cenas']:
        dest = D / 'img' / f"{c['id']}.png"
        if dest.exists():
            continue
        if c.get('reusar_img'):
            sh('cp', RAIZ / c['reusar_img'], dest)
            continue
        refs = [D / 'anc' / f'{r}.png' for r in c.get('refs', [])]
        texto = f"{c['img']} {MESMO if refs else ''} {ESTILO}"
        agnes.imagem(dest, texto, refs)


def falas(s):
    """Todas as falas em ordem: chat, cenas, final."""
    out = [('chat', s['chat']['fala'])]
    out += [(c['id'], c['fala']) for c in s['cenas']]
    out.append(('final', s['final'].get('fala', '')))
    if s['final'].get('cta_fala'):
        out.append(('cta', s['final']['cta_fala']))
    return [(k, t) for k, t in out if t]  # fala vazia = segmento sem voz


def gerar_voz(s, D):
    (D / 'voz').mkdir(parents=True, exist_ok=True)
    for k, txt in falas(s):
        voz.falar(D / 'voz' / f'{k}.wav', txt)


def alvo(D, k, minimo=4.2):
    """Duração do segmento = fala + respiro (a fala manda no tempo)."""
    w = D / 'voz' / f'{k}.wav'
    return max(minimo, voz.dur(w) + 1.1) if w.exists() else minimo


def clipes(s, D):
    (D / 'clip').mkdir(parents=True, exist_ok=True)
    trabalhos = []
    for c in s['cenas']:
        dest = D / 'clip' / f"{c['id']}.mp4"
        if dest.exists():
            continue
        if c.get('reusar_clip'):
            sh('cp', RAIZ / c['reusar_clip'], dest)
            continue
        seg = alvo(D, c['id']) + X + 0.3
        img = D / 'img' / f"{c['id']}.png"
        if c['motor'] == 'kling':
            trabalhos.append(threading.Thread(target=kling.clipe, args=(dest, img, c['mov'], seg)))
        else:
            trabalhos.append(threading.Thread(target=agnes.clipe, args=(dest, img, c['mov'], None, seg)))
    for t in trabalhos:  # Kling e Agnes em paralelo; a Agnes tem retry de 429 embutido
        t.start()
    for t in trabalhos:
        t.join()
    faltam = [c['id'] for c in s['cenas'] if not (D / 'clip' / f"{c['id']}.mp4").exists()]
    if faltam:
        sys.exit(f'clipes faltando: {faltam} — rode de novo para retomar')


def gerar_graficos(s, D):
    ch = D / 'chat.mp4'
    if not ch.exists():
        graficos.chat(ch, s['chat']['roteiro'], cauda=max(0.8, alvo(D, 'chat') - 2.5),
                      manchete=s['chat'].get('manchete'))
    ca = D / 'cartela.mp4'
    if not ca.exists():
        graficos.cartela(ca, s['final']['linha1'], s['final'].get('linha2', ''), LOGO, alvo(D, 'final', 4.5) + 0.8)
    cta = s['final'].get('cta')
    if cta and not (D / 'cta.mp4').exists():  # chamada limpa, sem voz, depois da cartela
        graficos.cartela(D / 'cta.mp4', cta, '', LOGO, alvo(D, 'cta', 3.8) + 0.6)


def musica(s, D):
    """Trilha gerada em código (trilha.py): sem direitos de terceiros. Para usar uma faixa sua,
    ponha o arquivo em obra/<id>/musica.wav antes de rodar."""
    m = D / 'musica.wav'
    if m.exists():
        return
    t = s.get('trilha', {})
    segs, _, inicios, total = tempos(s, D)
    fi = [k for k, _ in segs].index('final')
    # arco: a música muda a cada cena, acento em cada corte, pancada na cartela
    trilha.arco(m, inicios[1:fi], inicios[fi], total, t.get('clima', 'esperanca'), t.get('tom', 0),
                t.get('bpm', 66), t.get('semente', 1))


def _ass_tempo(t):
    h, r = divmod(t, 3600)
    m, s_ = divmod(r, 60)
    return f'{int(h)}:{int(m):02d}:{s_:05.2f}'


def tempos(s, D):
    """Segmentos, durações, inícios e total do comercial (a voz manda no tempo)."""
    segs = [('chat', D / 'chat.mp4')] + [(c['id'], D / 'clip' / f"{c['id']}.mp4") for c in s['cenas']] \
        + [('final', D / 'cartela.mp4')]
    durs = [max(alvo(D, 'chat') + 0.4, voz.dur(D / 'chat.mp4'))] + [alvo(D, c['id']) for c in s['cenas']] + [voz.dur(D / 'cartela.mp4')]
    if s['final'].get('cta') and (D / 'cta.mp4').exists():
        segs.append(('cta', D / 'cta.mp4'))
        durs.append(voz.dur(D / 'cta.mp4'))
    inicios, t = [], 0.0
    for d in durs:
        inicios.append(t)
        t += d - X
    return segs, durs, inicios, inicios[-1] + durs[-1]


def montar(s, D, saida):
    segs, durs, inicios, total = tempos(s, D)

    # vídeo: normaliza cada segmento para a duração alvo (câmera lenta ≤ 1,3x; senão congela o fim)
    filtros, rotulos = [], []
    for i, ((k, arq), d) in enumerate(zip(segs, durs)):
        real = voz.dur(arq)
        fator = min(1.3, d / real) if real < d else 1.0
        filtros.append(f'[{i}:v]setpts={fator:.4f}*PTS,fps=30,scale={W}:{H}:force_original_aspect_ratio=increase,'
                       f'crop={W}:{H},setsar=1,tpad=stop_mode=clone:stop_duration=3,trim=0:{d:.3f},'
                       f'setpts=PTS-STARTPTS,format=yuv420p[v{i}]')
        rotulos.append(f'v{i}')
    cur = rotulos[0]
    for i in range(1, len(segs)):
        off = inicios[i]
        filtros.append(f'[{cur}][{rotulos[i]}]xfade=transition=fade:duration={X}:offset={off:.3f}[x{i}]')
        cur = f'x{i}'

    # legenda (frase inteira, como no comercial de TV)
    ass = D / 'legenda.ass'
    linhas = ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {W}', f'PlayResY: {H}', '',
              '[V4+ Styles]',
              'Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, '
              'Outline, Shadow, Alignment, MarginL, MarginR, MarginV',
              ('Style: L,Montserrat ExtraBold,46,&H00FFFFFF,&H00101010,&H80000000,0,1,2.2,1.5,2,160,160,70' if W > H else
               'Style: L,Montserrat ExtraBold,58,&H00FFFFFF,&H00101010,&H80000000,0,1,2.6,1.5,2,80,80,420'), '',
              '[Events]', 'Format: Layer, Start, End, Style, Text']
    vozes = []
    for (k, _), ini, d in zip(segs, inicios, durs):
        w = D / 'voz' / f'{k}.wav'
        if not w.exists():  # segmento sem voz
            continue
        a = ini + (ENTRA if k != 'chat' else 1.0)
        vozes.append((w, a))
        txt = dict(falas(s))[k]
        if k not in ('final', 'cta'):  # a cartela já mostra a frase
            linhas.append(f'Dialogue: 0,{_ass_tempo(a)},{_ass_tempo(a + voz.dur(w) + 0.2)},L,{txt}')
    ass.write_text('\n'.join(linhas) + '\n')
    filtros.append(f"[{cur}]ass='{ass}',format=yuv420p[vout]")  # sem isto sai yuv444p e celular não toca

    # áudio: vozes nos tempos + trilha baixa com fade, tudo a −14 LUFS
    n = len(segs)
    entradas = [x for _, arq in segs for x in ('-i', arq)]
    for w, _ in vozes:
        entradas += ['-i', w]
    entradas += ['-stream_loop', '-1', '-i', D / 'musica.wav']
    am = []
    for j, (_, a) in enumerate(vozes):
        ms = int(a * 1000)
        am.append(f'[{n + j}:a]aresample=48000,adelay={ms}|{ms},apad[a{j}]')
    mi = n + len(vozes)
    vol = s.get('musica_vol', 1.3)  # Nei: 'ainda a música ficou um pouco alta'
    am.append(f'[{mi}:a]aresample=48000,atrim=0:{total:.3f},volume={vol},'
              f'afade=t=out:st={total - 2.5:.3f}:d=2.5[mus]')
    # a música abaixa sozinha quando a voz fala e cresce nos respiros (sidechain)
    am.append(''.join(f'[a{j}]' for j in range(len(vozes))) + f'amix=inputs={len(vozes)}:normalize=0,'
              f'atrim=0:{total:.3f},asplit=2[vz][vzc]')
    am.append('[mus][vzc]sidechaincompress=threshold=0.08:ratio=2:attack=60:release=500[musd]')
    am.append(f'[vz][musd]amix=inputs=2:normalize=0,atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[aout]')
    saida.parent.mkdir(parents=True, exist_ok=True)
    sh('ffmpeg', '-y', '-loglevel', 'error', *entradas, '-filter_complex', ';'.join(filtros + am),
       '-map', '[vout]', '-map', '[aout]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
       '-profile:v', 'high', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-t', f'{total:.3f}', saida)
    ajustar_volume(saida)
    print(f'✔ {saida} ({total:.1f}s)', flush=True)


# ---------------------------------------------------------------- 9:16 (Nei: "todos além de 16x9 9x16
# e as imagens ser apropriadas") — pasta obra/<id>/v916, voz e âncoras compartilhadas por symlink.
VERT = ('Vertical 9:16 portrait composition of the same scene as the reference image: same people, same place, '
        'same clothes, same light and colors, recomposed for a tall phone screen, subject centered, nothing cut off.')


def imagens_916(s, D, G):
    (G / 'img').mkdir(parents=True, exist_ok=True)
    for c in s['cenas']:
        dest = G / 'img' / f"{c['id']}.png"
        if not dest.exists():
            agnes.imagem(dest, f"{VERT} {c['img']} {ESTILO}", [D / 'img' / f"{c['id']}.png"], size='736x1312')


def clipes_916(s, G, motor='agnes'):
    """Vertical: Agnes (grátis) por padrão; --motor916 kling anima todas as cenas no Kling
    (Nei, 07/12/2026: "faça eles novamente usando o kling" / "quero 9x16"), em obra/<id>/v916k."""
    (G / 'clip').mkdir(parents=True, exist_ok=True)
    ts = []
    for c in s['cenas']:
        dest = G / 'clip' / f"{c['id']}.mp4"
        if not dest.exists():
            img, seg = G / 'img' / f"{c['id']}.png", alvo(G, c['id']) + X + 0.3
            ts.append(threading.Thread(target=kling.clipe, args=(dest, img, c['mov'], seg)) if motor == 'kling' else
                      threading.Thread(target=agnes.clipe, args=(dest, img, c['mov'], None, seg)))
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    faltam = [c['id'] for c in s['cenas'] if not (G / 'clip' / f"{c['id']}.mp4").exists()]
    if faltam:
        sys.exit(f'clipes 9:16 faltando: {faltam} — rode de novo para retomar')


CAMERAS = ['aproxima', 'lado', 'afasta', 'sobe']


def clipe_imagem(img, dest, seg, camera):
    """Modo barato: a imagem parada ganha um movimento de câmera em código (sem gerador de vídeo).
    Escala para 2x antes do zoompan para o movimento não tremer."""
    n = max(2, round(seg * 30))
    p = f'(on/{n})'
    e = f'({p}*{p}*(3-2*{p}))'  # começa e termina devagar
    cx, cy = 'iw/2-(iw/zoom/2)', 'ih/2-(ih/zoom/2)'
    z, x, y = {'aproxima': (f'1+0.14*{e}', cx, cy),
               'afasta': (f'1.14-0.14*{e}', cx, cy),
               'lado': ('1.14', f'(iw-iw/zoom)*{e}', cy),
               'sobe': ('1.14', cx, f'(ih-ih/zoom)*(1-{e})')}[camera]
    vf = (f'scale={2 * W}:{2 * H}:force_original_aspect_ratio=increase,crop={2 * W}:{2 * H},'
          f"zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={W}x{H}:fps=30,format=yuv420p")
    sh('ffmpeg', '-v', 'error', '-y', '-i', img, '-vf', vf, '-frames:v', n, '-c:v', 'libx264', '-crf', '18',
       '-preset', 'medium', dest)


def clipes_imagens(s, B):
    (B / 'clip').mkdir(parents=True, exist_ok=True)
    for i, c in enumerate(s['cenas']):
        dest = B / 'clip' / f"{c['id']}.mp4"
        if not dest.exists():
            cam = c.get('camera', CAMERAS[i % len(CAMERAS)])
            clipe_imagem(B / 'img' / f"{c['id']}.png", dest, alvo(B, c['id']) + X + 0.3, cam)


def lufs(arq):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', str(arq), '-af', 'ebur128', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return float(r.split('Summary:')[1].split('I:')[1].split('LUFS')[0])


def ajustar_volume(saida, alvo_lufs=-14.0):
    """O loudnorm de uma passada fica ~2 dB abaixo; corrige com ganho fixo (o vídeo é só copiado)."""
    dif = alvo_lufs - lufs(saida)
    if abs(dif) < 0.5:
        return
    tmp = saida.with_suffix('.tmp.mp4')
    sh('ffmpeg', '-y', '-loglevel', 'error', '-i', saida, '-c:v', 'copy', '-af',
       f'volume={dif:.2f}dB,alimiter=limit=0.89:level=false', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp)
    tmp.replace(saida)


def folha(arq, dest):
    sh('ffmpeg', '-v', 'error', '-y', '-i', arq, '-vf', 'fps=1/2.5,scale=480:-1,tile=4x4', '-frames:v', '1', dest)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('spec')
    ap.add_argument('--ate', choices=ETAPAS, default='montar')
    ap.add_argument('--folha', action='store_true')
    ap.add_argument('--formato', choices=['169', '916'], default='169')
    ap.add_argument('--modo', choices=['video', 'imagens'], default='video',
                    help='imagens = kit barato: só imagens + movimento de câmera em código + voz (sem Kling)')
    ap.add_argument('--motor916', choices=['agnes', 'kling'], default='agnes',
                    help='kling = clipes 9:16 no Kling (obra/<id>/v916k, saida/<id>-916-kling.mp4)')
    x = ap.parse_args()
    s = json.loads(Path(x.spec).read_text())
    D = RAIZ / 'obra' / s['id']
    D.mkdir(parents=True, exist_ok=True)
    if x.modo == 'imagens':
        vert = x.formato == '916'
        if vert:
            W, H = 1080, 1920
            graficos.W, graficos.H = W, H
        base = D / 'v916' if vert else D
        B = base / 'imagens'
        (base / 'img').mkdir(parents=True, exist_ok=True)
        B.mkdir(parents=True, exist_ok=True)
        if vert and not (base / 'voz').exists():
            (base / 'voz').symlink_to(D / 'voz')
        for sub in ('voz', 'img'):  # reaproveita voz e imagens; refaz só clipes, gráficos, música e montagem
            if not (B / sub).exists():
                (B / sub).symlink_to(base / sub)
        out = RAIZ / 'saida' / f"{s['id']}{'-916' if vert else ''}-imagens.mp4"
        etapas = {'ancoras': lambda: ancoras(s, D),
                  'imagens': lambda: (imagens(s, D), imagens_916(s, D, base) if vert else None),
                  'voz': lambda: gerar_voz(s, D), 'clipes': lambda: clipes_imagens(s, B),
                  'graficos': lambda: gerar_graficos(s, B), 'musica': lambda: musica(s, B),
                  'montar': lambda: montar(s, B, out)}
        for e in ETAPAS:
            print(f'— {e} (só imagens)', flush=True)
            etapas[e]()
            if e == x.ate:
                break
        if x.folha and out.exists():
            folha(out, B / 'folha.jpg')
            print(f'folha: {B / "folha.jpg"}')
        sys.exit(0)
    if x.formato == '916':
        W, H = 1080, 1920
        graficos.W, graficos.H = W, H
        k = x.motor916 == 'kling'
        G = D / ('v916k' if k else 'v916')
        G.mkdir(exist_ok=True)
        for sub in ('voz', 'anc'):
            if not (G / sub).exists():
                (G / sub).symlink_to(D / sub)
        if k and not (G / 'img').exists():  # mesmas imagens verticais da versão Agnes
            (D / 'v916' / 'img').mkdir(parents=True, exist_ok=True)
            (G / 'img').symlink_to(D / 'v916' / 'img')
        out916 = RAIZ / 'saida' / f"{s['id']}-916{'-kling' if k else ''}.mp4"
        etapas = {'ancoras': lambda: ancoras(s, D), 'imagens': lambda: (imagens(s, D), imagens_916(s, D, G)),
                  'voz': lambda: gerar_voz(s, D), 'clipes': lambda: clipes_916(s, G, x.motor916),
                  'graficos': lambda: gerar_graficos(s, G), 'musica': lambda: musica(s, G),
                  'montar': lambda: montar(s, G, out916)}
        for e in ETAPAS:
            print(f'— {e} (9:16)', flush=True)
            etapas[e]()
            if e == x.ate:
                break
        if x.folha and out916.exists():
            sh('ffmpeg', '-v', 'error', '-y', '-i', out916, '-vf',
               'fps=1/2.5,scale=270:-1,tile=8x2', '-frames:v', '1', G / 'folha.jpg')
            print(f'folha: {G / "folha.jpg"}')
        sys.exit(0)
    funcs = {'ancoras': ancoras, 'imagens': imagens, 'voz': gerar_voz, 'clipes': clipes,
             'graficos': gerar_graficos, 'musica': musica}
    for e in ETAPAS:
        print(f'— {e}', flush=True)
        if e == 'montar':
            montar(s, D, RAIZ / 'saida' / f"{s['id']}.mp4")
        else:
            funcs[e](s, D)
        if e == x.ate:
            break
    if x.folha and (RAIZ / 'saida' / f"{s['id']}.mp4").exists():
        folha(RAIZ / 'saida' / f"{s['id']}.mp4", D / 'folha.jpg')
        print(f'folha: {D / "folha.jpg"}')
