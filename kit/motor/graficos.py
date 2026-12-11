"""Telas desenhadas em código (texto exato, custo zero): a tela fria do chat e a cartela final.

Nunca peça texto ao gerador de imagem/vídeo: ele erra letra. Texto de tela sai daqui.
Uso:
  python3 graficos.py chat   saida.mp4 '[["digita","Será que ele gosta de mim?"],["pausa",1.2]]'
  python3 graficos.py cartela saida.mp4 "A IA não é amor." "Quem ama é você." [--logo logo.png] [--seg 4.5]
"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 30
F_TXT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
F_TIT = str(Path.home() / '.local/share/fonts/Montserrat-ExtraBold.ttf')


def fonte(caminho, tam):
    try:
        return ImageFont.truetype(caminho, tam)
    except OSError:
        return ImageFont.load_default()


def _gravar(frames_gen, dest):
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                          '-crf', '16', str(dest)], stdin=subprocess.PIPE)
    for im in frames_gen:
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()
    return dest


def _fundo_frio():
    """Fundo grafite frio com vinheta (a 'máquina'): contraste com as cenas humanas, quentes e vivas."""
    base = Image.new('RGB', (W, H), (12, 13, 18))
    v = Image.new('L', (W, H), 0)
    ImageDraw.Draw(v).ellipse((-300, -400, W + 300, H + 400), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(260))
    claro = Image.new('RGB', (W, H), (26, 29, 38))
    return Image.composite(claro, base, v)


def chat(dest, roteiro, cauda=0.8, manchete=None):
    """manchete: chamada em faixa amarela no topo (entra com um 'tranco' nos primeiros quadros).
    roteiro: [["digita", texto], ["pausa", s], ["apaga", n_chars]] — cursor piscando."""
    fundo = _fundo_frio()
    vertical = H > W
    bx0 = 60 if vertical else 360
    bx1 = W - bx0
    by0 = int(H * (0.46 if vertical else 0.435))
    by1 = by0 + 90
    maior = max((v for a, v in roteiro if a == 'digita'), key=len, default='')
    tam = 38
    while tam > 22 and ImageDraw.Draw(Image.new('RGB', (1, 1))).textlength(maior, font=fonte(F_TXT, tam)) > (bx1 - bx0 - 190):
        tam -= 1
    f = fonte(F_TXT, tam)
    estados = []  # (texto, n_frames)
    txt = ''
    for acao, val in roteiro:
        if acao == 'digita':
            for ch in val:
                txt += ch
                estados.append((txt, 2 if ch != ' ' else 3))
        elif acao == 'apaga':
            for _ in range(int(val)):
                txt = txt[:-1]
                estados.append((txt, 1))
        elif acao == 'pausa':
            estados.append((txt, int(float(val) * FPS)))
    estados.append((txt, int(cauda * FPS)))


    F_BLACK = str(Path.home() / '.local/share/fonts/Montserrat-Black.ttf')
    tm = 104
    if manchete:
        while tm > 40 and ImageDraw.Draw(Image.new('RGB', (1, 1))).textlength(manchete, font=fonte(F_BLACK, tm)) > W - 160:
            tm -= 2
    fm = fonte(F_BLACK, tm)

    def quadro(t, i):
        im = fundo.copy()
        d = ImageDraw.Draw(im)
        if manchete:
            esc = 1.0 if i >= 6 else 1.18 - 0.03 * i  # entra grande e assenta em 0,2 s
            tw = d.textlength(manchete, font=fm) * esc
            fx = fonte(F_BLACK, int(tm * esc))
            cy = int(H * (0.36 if vertical else 0.28))
            d.rectangle((W / 2 - tw / 2 - 40, cy - tm * 0.75 * esc, W / 2 + tw / 2 + 40, cy + tm * 0.75 * esc), fill=(250, 204, 21))
            d.text((W // 2, cy), manchete, font=fx, fill=(12, 12, 16), anchor='mm')
        d.rounded_rectangle((bx0, by0, bx1, by1), radius=45, fill=(20, 22, 29), outline=(150, 154, 166), width=2)
        d.text((bx0 + 34, by0 + 18), '+', font=fonte(F_TXT, 44), fill=(170, 172, 182))
        vazio = not t
        d.text((bx0 + 95, (by0 + by1) // 2), t or 'Pergunte alguma coisa', font=f,
               fill=(110, 112, 122) if vazio else (232, 233, 238), anchor='lm')
        if (i // 15) % 2 == 0:  # cursor
            x = bx0 + 95 + (d.textlength(t, font=f) if t else 0) + 4
            d.rectangle((x, by0 + 24, x + 3, by1 - 24), fill=(232, 233, 238))
        cx, cy = bx1 - 50, (by0 + by1) // 2  # botão de voz (ondas)
        d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=(60, 63, 72))
        for k, hgt in enumerate((10, 22, 30, 22, 10)):
            xx = cx - 14 + k * 7
            d.line((xx, cy - hgt // 2, xx, cy + hgt // 2), fill=(230, 230, 235), width=3)
        return im

    def gen():
        i = 0
        for t, n in estados:
            for _ in range(n):
                yield quadro(t, i)
                i += 1
    return _gravar(gen(), dest)


def cartela(dest, linha1, linha2='', logo=None, seg=4.5):
    """Frase final em branco sobre preto (linha2 em amarelo ARCKHÉ AI) e o logo embaixo, com fade."""
    f1, f2 = fonte(F_TIT, 74), fonte(F_TIT, 74)
    base = Image.new('RGB', (W, H), (1, 0, 8))  # mesmo preto do fundo do logo ARCKHÉ AI
    d = ImageDraw.Draw(base)

    def quebra(txt, f):
        if d.textlength(txt, font=f) <= W - 140:
            return [txt]
        ps = txt.split()
        melhor = min(range(1, len(ps)), key=lambda i: abs(d.textlength(' '.join(ps[:i]), font=f) - d.textlength(txt, font=f) / 2))
        return [' '.join(ps[:melhor]), ' '.join(ps[melhor:])]
    blocos = [(l, (236, 236, 240)) for l in quebra(linha1, f1)] + [(l, (250, 204, 21)) for l in (quebra(linha2, f2) if linha2 else [])]
    y = int(H * 0.42) - (len(blocos) - 1) * 55
    for l, cor in blocos:
        d.text((W // 2, y), l, font=f1, fill=cor, anchor='mm')
        y += 110
    if logo and Path(logo).exists():
        lg = Image.open(logo).convert('RGBA')
        lg.thumbnail((520, 200))
        base.paste(lg, ((W - lg.width) // 2, int(H * 0.70)), lg)
    n = int(seg * FPS)
    preto = Image.new('RGB', (W, H), (0, 0, 0))

    def gen():
        for i in range(n):
            a = min(1, i / (0.7 * FPS), (n - i) / (0.5 * FPS))
            yield Image.blend(preto, base, max(0, a))
    return _gravar(gen(), dest)


if __name__ == '__main__':
    modo, saida = sys.argv[1], sys.argv[2]
    if modo == 'chat':
        chat(saida, json.loads(sys.argv[3]))
    else:
        args = sys.argv[3:]
        logo = args[args.index('--logo') + 1] if '--logo' in args else None
        seg = float(args[args.index('--seg') + 1]) if '--seg' in args else 4.5
        txt = [a for i, a in enumerate(args) if not a.startswith('--') and (i == 0 or not args[i - 1].startswith('--'))]
        cartela(saida, txt[0], txt[1] if len(txt) > 1 else '', logo, seg)
