#!/usr/bin/env python3
"""Leitura independente dos documentos de poses V03. Usa só a biblioteca padrão do Python."""
import argparse, hashlib, json, math, struct, zlib
from pathlib import Path

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

class Dados:
    def __init__(self, data):
        self.data, self.i = data, 0
    def read(self, n):
        b = self.data[self.i:self.i+n]
        check(len(b) == n and n >= 0, 'estrutura truncada')
        self.i += n
        return b
    def take(self, fmt):
        return struct.unpack('<'+fmt, self.read(struct.calcsize('<'+fmt)))
    def text(self):
        return self.read(self.take('H')[0]).decode('utf8')
    def end(self):
        check(self.i == len(self.data), 'bytes não lidos')
    def rest(self):
        return self.read(len(self.data)-self.i)

def read_ase(name):
    src = name.read_bytes()
    rd = Dados(src)
    size, magic, n, w, h, depth, flags, speed = rd.take('I5HIH')
    check(size == len(src) and magic == 0xA5E0 and flags & 1 and depth in [8,32], str(name))
    index, count, rx, ry, xg, yg, gw, gh = rd.take('8xB3xHBBhhHH')
    rd.read(84)
    names, tags, frames, durations, pal = [], [], [], [], []
    pivot = None
    for _ in range(n):
        size, magic, n1, duration, n2 = rd.take('IHHH2xI')
        check(magic == 0xF1FA, 'quadro')
        fr = Dados(rd.read(size - 16))
        durations.append(duration)
        cels = {}
        for _ in range(n2 or n1):
            size, kind = fr.take('IH')
            src = Dados(fr.read(size-6))
            if kind == 0x2004:
                opts, typ, level, blend, alpha = src.take('HHH4xHB3x')
                check(opts & 1 and typ == level == blend == 0 and alpha == 255, 'camada')
                names.append(src.text())
            elif kind == 0x2019:
                num, first, last = src.take('III8x')
                check(num == count and first == 0 and last+1 == num, 'paleta')
                for _ in range(num):
                    fl = src.take('H')[0]
                    pal.append(src.read(4))
                    if fl & 1:
                        src.text()
            elif kind == 0x2005:
                idx, x, y, alpha, typ, order = src.take('HhhBHh5x')
                check(idx not in cels and idx < len(names) and typ in (0,2) and alpha == 255 and order == 0, 'cel')
                cw, ch = src.take('HH')
                check(0 <= x < x+cw <= w and 0 <= y < y+ch <= h, 'retângulo do cel')
                data = src.rest()
                if typ == 2:
                    decoder = zlib.decompressobj()
                    data = decoder.decompress(data) + decoder.flush()
                    check(decoder.eof and not decoder.unused_data, 'deflate incompleto')
                check(len(data) == cw*ch*(depth//8), 'comprimento do cel')
                if depth == 8:
                    data = b''.join(pal[v] if v != index else bytes(4) for v in data)
                cels[idx] = ([x,y,cw,ch], data)
            elif kind == 0x2018:
                for _ in range(src.take('H8x')[0]):
                    first, last, direct, repeat = src.take('HHBH10x')
                    check(0 <= first <= last < n and direct == repeat == 0, 'etiqueta')
                    tags.append([first+1,last+1,src.text()])
            elif kind == 0x2022:
                keys, opts = src.take('II4x')
                label = src.text()
                start, x, y, sw, sh = src.take('IiiII')
                check(keys == 1 and opts == 2 and (start,x,y,sw,sh) == (0,0,0,w,h) and label, 'fatia')
                pivot = list(src.take('ii'))
            elif kind == 0x2007:
                check(src.take('H')[0] == 1, 'perfil')
                src.rest()
            else:
                check(depth == 8, 'chunk inesperado '+hex(kind))
                src.rest()
            src.end()
        fr.end()
        check(sorted(cels) == list(range(len(names))), 'cel ausente')
        frames.append([cels[i] for i in range(len(names))])
    rd.end()
    return dict(tela=[w,h],bpp=depth,camadas=names,grupos=tags,pivo=pivot,quadros=frames,
                paleta=pal,grade=[xg,yg,gw,gh],ratio=[rx,ry],duracoes=durations)

def read_png(path, wh):
    # Perfil determinístico da entrega. Valida o PNG e decodifica as linhas RGBA.
    data = Dados(path.read_bytes())
    check(data.read(8) == b'\x89PNG\r\n\x1a\n', 'assinatura PNG')
    payload = bytearray()
    while True:
        length = int.from_bytes(data.read(4), 'big')
        name, body = data.read(4), data.read(length)
        check(int.from_bytes(data.read(4),'big') == zlib.crc32(name+body), 'CRC PNG')
        if name == b'IHDR':
            w,h,bits,color,codec,filt,interlace = struct.unpack('>2I5B',body)
            check([w,h] == wh and (bits,color,codec,filt,interlace) == (8,6,0,0,0), 'formato PNG')
        elif name == b'IDAT':
            payload.extend(body)
        elif name == b'IEND':
            break
    data.end()
    raw = zlib.decompress(payload)
    stride = 1+4*w
    check(len(raw) == stride*h and not any(raw[::stride]), 'linhas PNG')
    return b''.join(raw[i+1:i+stride] for i in range(0,len(raw),stride))

def matrix(m, wh, pal):
    w,h = wh
    check(len(m['rows_rle']) == h, 'altura RLE')
    out = bytearray()
    for row in m['rows_rle']:
        check(sum(size for color,size in row) == w, 'largura RLE')
        for color,size in row:
            check(0 <= color < len(pal) and size >= 1, 'par RLE')
            out.extend(pal[color]*size)
    check(sha(out) == m['sha256_rgba'], 'hash da matriz')
    return bytes(out)

def pixels(cel):
    (x,y,w,h), raw = cel
    for j in range(h):
        for i in range(w):
            k = (j*w+i)*4
            alpha = raw[k+3]
            check(alpha in [0,255], 'alfa fracionário')
            if alpha:
                yield (x+i,y+j), raw[k:k+4]
            else:
                check(raw[k:k+4] == bytes(4), 'cor oculta no fundo')

def rgba(cels, wh):
    w,h = wh
    out = bytearray(w*h*4)
    for cell in cels:
        for (x,y), value in pixels(cell):
            j = (y*w+x)*4
            out[j:j+4] = value
    return bytes(out)

def verify(folder, source=None, reference=None, dump=None):
    doc = json.loads((folder/'matrizes.json').read_text(encoding='utf8'))
    rig = json.loads((folder/'anatomia.json').read_text(encoding='utf8'))
    pal = [bytes.fromhex(c[1:]) for c in doc['paleta']]
    wh = doc['tela']
    check(wh == [176,184] and doc['pivo'] == [64,132] and len(pal) == 69, 'geometria do conjunto')
    ref = matrix(doc['referencia'],[64,96],pal[:59])
    check(sha(ref) == '6db86f743723219becb50c491bc29ca9b07700361589b7705dba31da8b0b240b','referência aprovada')
    if source:
        orig = read_ase(source)
        check(orig['bpp'] == 8 and orig['tela'] == [64,96] and len(orig['quadros']) == 1, 'original')
        check(orig['paleta'] == pal[:59] and rgba(orig['quadros'][0],[64,96]) == ref, 'base do original')
    if reference:
        check(reference.read_bytes() == ref, 'pixels brutos de referência')
    head, boots = {}, {}
    for (x,y),value in pixels(([0,0,64,96],ref)):
        if y < 30 or y == 30 and x >= 27 or y == 31 and 30 <= x <= 40 or y == 32 and 33 <= x <= 38:
            head[x,y] = value
        if (y >= 77 and x <= 31 or x == 32 and (77 <= y <= 81 or y >= 84)
            or 73 <= y <= 83 and x >= 33 or y == 84 and x >= 39):
            boots[x+32,y+42] = value
    check(len(head) == 543 and len(boots) == 268, 'máscaras da referência')
    def ase(path,n):
        a = read_ase(path)
        check(a['tela']==wh and a['bpp']==32 and a['ratio']==[1,1] and a['grade']==[32,36,64,64],'tela')
        check(a['pivo']==doc['pivo'] and a['camadas']==doc['camadas'] and a['paleta']==pal,'estrutura')
        check(a['grupos']==(doc['grupos'] if n > 1 else []),'ordem das etiquetas')
        check(len(a['quadros'])==n and len(set(a['duracoes']))==1, 'quantidade de poses')
        return a['quadros']
    n = len(doc['poses'])
    check(n == 22 and len(doc['camadas'])==11, 'total')
    master=ase(folder/'Enxada_sudeste_V03.aseprite',n)
    seen=set()
    max_arm=0
    verify_contact=[]
    for pos,(pid,m) in enumerate(doc['poses'].items()):
        cels=master[pos]
        single=ase(folder/'aseprite'/(pid+'.aseprite'),1)[0]
        check(cels==single and len(m['cels'])==len(cels),pid+' diferenças no individual')
        for (rect,data),entry in zip(cels,m['cels']):
            check(entry['retangulo']==rect and matrix(entry,rect[-2:],pal)==data,pid+' camada')
        merged=rgba(cels,wh)
        png=read_png(folder/'png'/(pid+'.png'),wh)
        check(matrix(m,wh,pal)==png==merged,pid+' composição')
        check(sha(png) not in seen,pid+' repetida')
        seen.add(sha(png))
        bx,by=m['origem_cabeca']
        expected={(x+bx,y+by):v for (x,y),v in head.items()}
        check(dict(pixels(cels[6]))==expected and dict(pixels(cels[0]))==boots,pid+' identidade')
        for (x,y),v in expected.items():
            k=4*(y*wh[0]+x)
            check(merged[k:k+4]==v,pid+' cabeça encoberta')
        p=rig['poses'][pid]
        def length(a,b,l):
            check(abs(math.dist(a['espaco'],b['espaco'])-l)<.00001,pid+' comprimentos')
        for key,idx,tag in [('direita',10,'pega_da_base'),('esquerda',9,'pega_guia')]:
            s=p[key]
            for a,b,l in [('ombro','cotovelo',13),('cotovelo','punho',11),('punho','palma',3),('quadril','joelho',13),('joelho','tornozelo',13)]:
                length(s[a],s[b],l)
            max_arm=max(max_arm, math.dist(s['ombro']['tela'],s['palma']['tela']))
            if key=='esquerda' or pos>=2:
                length(s['palma'],p['ferramenta'][tag],0)
                xy=tuple(s['palma']['tela'])
                check(xy in dict(pixels(cels[7])) and xy in dict(pixels(cels[idx])),pid+' pega')
        tool=p['ferramenta']
        length(tool['base'],tool['olho'],66)
        length(tool['pega_da_base'],tool['pega_guia'],16)
        length(tool['canto_a'],tool['canto_b'],18)
        for k in ['canto_a','canto_b','fio']:
            check(tool[k]['espaco'][2]>=0,pid+' penetração')
            check((tool[k]['espaco'][2]==0)==(pos in [0,15,16,17,18]),pid+' solo')
        if pos == 15:
            for k in ['canto_a','canto_b']:
                x,y=tool[k]['tela']
                check(96<=x<160 and 164<=y<228,'alvo')
        if 15<=pos<=18:
            verify_contact.append(math.hypot(*tool['fio']['espaco'][:2]))
        if dump:
            dump.mkdir(exist_ok=True,parents=True)
            (dump/(pid+'.rgba')).write_bytes(merged)
    check(all(x>y for x,y in zip(verify_contact,verify_contact[1:])), 'sentido da tração')
    print('OK • 22 poses únicas, 22 PNGs, 23 documentos Aseprite RGBA, 7 etiquetas, 11 camadas.')
    print('OK • 242 cels do mestre e 242 individuais comparados aos respectivos dados RLE.')
    print('OK • 543 pixels da cabeça e 268 das botas por pose. Pivô (64, 132) e escala originais.')
    print('OK • Braços, pernas, pegas, cabo, gume, contato e tração. Divergências de pixels: 0.')

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description='Confere as poses entregues sem modificar os arquivos.')
    parser.add_argument('--pasta',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--original',type=Path)
    parser.add_argument('--referencia-rgba',type=Path)
    parser.add_argument('--decodificar-em',type=Path)
    args=parser.parse_args()
    verify(args.pasta,args.original,args.referencia_rgba,args.decodificar_em)
