# Formato do sistema (NaviFly OD8, Melis 4.0, F133)

Tudo aqui foi observado em uma cópia da versão `PC2307-6.2-WM-20250711-0950`.

## Memória de 16 MB

| Faixa | O que é | Gravamos? |
|---|---|---|
| `0x000000`–`0x1A0000` | Inicialização e núcleo | **Nunca** |
| `0x1A0000`–`0xF90000` | Telas, textos, programas (MINFS) | Sim, a única área |
| `0xF90000`–fim | Ajustes salvos, chave do CarPlay, imagem de abertura | **Nunca** |

`od8.py` lê o MINFS. O montador mantém os programas e as configurações no mesmo endereço e só move ou troca arquivos de tela, texto, letra e papel de parede.

## Telas: `/apps/Data/*.data`

- Texto inicial `DATAV1.0` em UTF-16. Em `0x14` está a posição da tabela de imagens.
- Tabela: quantidade (u32) e, para cada imagem, posição e tamanho comprimido (u32, u32).
- Cada imagem: cabeçalho de 24 ou 32 bytes com tamanho do cabeçalho, largura, altura, formato, `3` e posição dos dados. Depois, zlib.
- Formatos: `1` = BGRA de 32 bits; `2` = RGB565 sem transparência; `3` = RGB565 mais um byte de transparência de 0 a 31. Cada linha é alinhada em 4 bytes.
- Os controles apontam para a imagem pelo número. Imagens novas podem entrar no fim da tabela, e um campo que já apontava para uma imagem pode apontar para a nova. `0xFFFFFFFF` = sem imagem.
- Mantenha tamanho e formato das imagens existentes. O espaço de alguns ícones do menu é menor que a imagem: o que passar é cortado.

## Letra: `/apps/Font30_8Bit.vft`

- Cabeçalho de 24 bytes que começa com `VIFT` em UTF-16, tabela de 65.536 caracteres (largura u16, tamanho comprimido u16, posição u32) comprimida, e um bloco zlib por caractere, com 30 pontos de altura e 8 bits por ponto.
- **Todos os blocos de fábrica começam com `78 DA`.** Blocos `78 01` são válidos, mas uma versão com eles não funcionou no rádio. A mesma versão com a letra original funcionou. Isso não prova a causa; por segurança, `marca_letra` usa sempre `78 DA` e o comparador recusa outra marca.
- O arquivo não pode ficar maior que o original.

## Textos: `/apps/Language/*.txt`

UTF-16, uma linha por texto, colunas separadas por tabulação. A coluna 16 é o português do Brasil. O montador deixa só o português e copia para as colunas de inglês e chinês. Largura sobrando é pouca: confira cortes na prévia.

## Papéis de parede

JPEG 1280×480, não progressivo, 4:2:0.

## Relógio de descanso

Quatro imagens de 227×227: mostrador, horas, minutos e segundos. O programa gira os ponteiros em volta do centro, então não existe relógio digital. A frase e o relógio grande usam uma imagem de fundo nova, de 1280×480, que gasta cerca de 1,2 MB enquanto a tela está aberta.

## Cartão

O rádio inicia pelo microSD (TF) antes da memória. `nordump.scr` é um roteiro do U-Boot com soma de verificação. `gerador/cartao.py` cria os roteiros e os simula, com queda de energia, arquivo estragado e rádio errado. O roteiro confere o rádio, confere os arquivos, marca `usado.txt`, grava, lê de volta e tenta até três vezes.
