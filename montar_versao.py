#!/usr/bin/env python3
"""Monta uma versao da interface em cima da copia do SEU radio e prepara os arquivos do cartao.

    python montar_versao.py --lista
    python montar_versao.py nordump.bin volkswagen
    python montar_versao.py nordump.bin fiat --tema neon
    python montar_versao.py nordump.bin clio_azul --nome "Clio 1.0" --cor 24,118,240
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(AQUI, 'gerador')
INI, FIM = 0x1A0000, 0xF90000
# unica versao de radio testada: NaviFly OD8, APP PC2307-6.2-WM-20250711-0950
INICIO = 'cd94b11e8e6185e938ccb6facb32c340e785b54fa40c0a64269c10130472de03'
TELAS = '3daa9245a258c61906d00c0b94bfc7e05119fd21944d7102ab197931633de446'
# nome de cada tema, lido de gerador/temas.py sem precisar do Pillow
TEMAS = dict(re.findall(r"^'(\w+)':dict\(nome='([^']+)'", open(os.path.join(G, 'temas.py'), encoding='utf-8').read(), re.M))
H = lambda b: hashlib.sha256(b).hexdigest()


def roda(nome, *a, env=None, mostra=False):
    # -X utf8 evita erro de acento no Windows
    r = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(G, nome), *a], env=env, capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        sys.exit(f'PAROU em {nome}. Nada foi gravado no radio.\n{(r.stderr or r.stdout)[-1500:]}')
    if mostra:
        print(r.stdout)
    return r.stdout


def main():
    V = json.load(open(os.path.join(G, 'versoes.json'), encoding='utf-8'))
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('copia', nargs='?', help='copia do seu radio (nordump.bin)')
    p.add_argument('versao', nargs='?', choices=list(V), metavar='versao', help='nome da versao (veja --lista)')
    p.add_argument('--lista', action='store_true', help='mostra as versoes')
    p.add_argument('--nome', help='texto do cartao do meio, ate 11 letras')
    p.add_argument('--cor', help='cor principal em r,g,b (0 a 255)')
    p.add_argument('--tema', choices=list(TEMAS), metavar='tema', help='troca o formato dos botoes, fundo, radio e relogio (veja --lista)')
    p.add_argument('--saida', default='saida', help='pasta de saida (padrao: saida)')
    p.add_argument('--detalhes', action='store_true', help='mostra a comparacao e a simulacao completas')
    a = p.parse_args()
    if a.lista or not (a.copia and a.versao):
        print('Versoes:'); [print(f'  {k:15} {v["nome"]:12} cor {v["cor"]}') for k, v in V.items()]
        print('\nTemas (use com --tema; cada um tem as proprias cores):'); [print(f'  {k:18} {v}') for k, v in TEMAS.items()]
        return
    if a.tema and a.cor: sys.exit('Use --tema ou --cor, nao os dois: cada tema ja tem as suas cores.')
    v = V[a.versao]; nome = a.nome or v['nome']; cor = a.cor or v['cor']
    if not 1 <= len(nome) <= 11: sys.exit('O nome precisa ter de 1 a 11 letras.')
    try:
        c = [int(x) for x in cor.split(',')]; assert len(c) == 3 and all(0 <= x <= 255 for x in c)
    except (ValueError, AssertionError):
        sys.exit('A cor precisa ser r,g,b, por exemplo 24,118,240.')
    cor = ','.join(map(str, c))
    if a.tema:
        cor = re.search(r"^'%s':dict\(nome='[^']+',lar=\(([\d,]+)\)" % a.tema, open(os.path.join(G, 'temas.py'), encoding='utf-8').read(), re.M).group(1)
    d = open(a.copia, 'rb').read()
    if len(d) != 1 << 24: sys.exit(f'A copia tem {len(d)} bytes e deveria ter 16777216. Refaca a copia.')
    if H(d[:INI]) != INICIO: sys.exit('Este radio tem outra versao de sistema. NAO e compativel: nao instale.')
    if H(d[INI:FIM]) != TELAS: sys.exit('A interface desta copia nao e a de fabrica (ja foi modificada?) ou a copia veio com erro. Use a copia original.')
    print('Copia conferida: versao compativel e interface de fabrica.')
    out = os.path.abspath(os.path.join(a.saida, a.versao + ('_' + a.tema if a.tema else ''))); logos = os.path.join(G, 'logos')
    with tempfile.TemporaryDirectory() as t:
        icone = os.path.join(logos, v['marca'] + '_icone.png'); novo = os.path.join(t, 'novo.bin'); orig = os.path.join(t, 'original.bin')
        open(orig, 'wb').write(d)
        env = dict(os.environ, COR=cor, NOMEC=nome, PAREDES=t, LISTA='grafite,preto,cor,losango', ICONE=icone)
        env.pop('MARCA', None); env.pop('TEMA', None)
        if v['marca'] != 'renault': env['MARCA'] = os.path.join(logos, v['marca'] + '.png')
        if a.tema: env.update(TEMA=a.tema, LISTA='tema,grafite,preto,cor')
        shutil.copy(os.path.join(G, 'fundos', 'grafite.jpg'), t)
        roda('fundo_logo.py', icone, t, env=env)
        roda('fundo_cor.py', os.path.join(G, 'fundos', 'laranja.jpg'), os.path.join(t, 'cor.jpg'), cor)
        roda('montar.py', G, 'x', 'x', orig, t, novo, env=env)
        r = roda('comparar.py', G, orig, novo, env=env, mostra=a.detalhes)
        if 'RESULTADO: SEM ERROS' not in r: sys.exit('A comparacao com o original achou diferencas. Nao instale.\n' + r[-1500:])
        print('Comparacao com o original: sem erros. Programas, botoes e ajustes salvos iguais.')
        r = roda('cartao.py', orig, novo, out, mostra=a.detalhes)
        print(f'Simulacao do cartao: {sum(l.startswith("OK") for l in r.splitlines())} testes certos.')
    print(f'\nPronto: {out}\n  1_TESTAR    arquivos do teste\n  2_INSTALAR  arquivos da instalacao\nAgora siga o MANUAL.md, a partir do passo 4.')


if __name__ == '__main__':
    main()
