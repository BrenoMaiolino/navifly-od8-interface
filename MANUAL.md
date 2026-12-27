# Manual de instalação da interface na NaviFly OD8

Leia tudo uma vez antes de começar. Reserve cerca de uma hora, com três idas ao carro.

## O que você precisa

- Rádio com a versão `PC2307-6.2-WM-20250711-0950` (**Ajustes → Version**).
- Um microSD que possa ser **apagado por completo** e um leitor USB.
- Computador com Windows, macOS ou Linux e [Python 3.9 ou mais novo](https://www.python.org/downloads/).
- [balenaEtcher](https://etcher.balena.io), para preparar o cartão.
- Bateria do carro em bom estado.

**Regras para todas as idas ao carro**

- Desconecte o celular.
- Desligue a chave antes de pôr ou tirar o cartão.
- Ligue a chave **sem dar partida**.
- A tela fica preta e não avisa quando termina. Conte o tempo no relógio.
- Não desligue antes do tempo.

## 1. Prepare o cartão que copia o sistema

1. Baixe o arquivo [`nor_dumper.img.xz`](https://github.com/Gamadril/d1s-melis-tools/blob/main/nor_dumper/nor_dumper.img.xz) do projeto do Gamadril.
2. Abra o balenaEtcher, escolha esse arquivo e o seu microSD. **Confira o nome e o tamanho do disco**, porque tudo nele será apagado.
3. Ao terminar, o cartão aparece com o nome `NORDUMP`. Se o computador pedir para formatar ou inicializar, recuse.

## 2. Copie o sistema original (no carro, 3 minutos)

1. Chave desligada, cartão na entrada **TF**.
2. Ligue a chave e espere 3 minutos.
3. Desligue a chave, tire o cartão e ligue de novo. O rádio deve voltar igual a antes.

No computador, o cartão deve ter `nordump.bin` (16 MB) e `nordump.log` com `result=ok`.

**Guarde o `nordump.bin` em dois lugares.** Ele é a sua volta ao original. Não publique nem envie para ninguém, porque ele leva os seus ajustes e a chave do CarPlay.

Se o menu normal apareceu com o cartão dentro, o rádio não iniciou pelo cartão. Pare aqui: este método não serve para ele.

## 3. Monte a versão no computador

Baixe este projeto (**Code → Download ZIP**), descompacte e copie o `nordump.bin` para dentro da pasta. Abra o terminal nessa pasta:

```bash
python -m pip install -r requirements.txt
python montar_versao.py --lista
python montar_versao.py nordump.bin volkswagen
```

Para usar um dos 19 temas, acrescente `--tema`, por exemplo:

```bash
python montar_versao.py nordump.bin fiat --tema neon
```

No macOS e no Linux, use `python3` no lugar de `python`.

O programa confere se o rádio é compatível, monta a versão, compara tudo com o original e simula a gravação. Se algo não bater, ele para e não cria os arquivos.

**Prefere escolher tudo em uma página?** Rode `python personalizador/servidor.py nordump.bin`, abra http://localhost:3091, monte do seu jeito e toque em **Salvar**. Os arquivos saem em `saida/`, com o nome que você der. Para fechar, volte ao terminal e aperte **Ctrl + C**.

No fim, há duas pastas em `saida/volkswagen`: `1_TESTAR` e `2_INSTALAR`. Com tema, o nome da pasta leva os dois, como `saida/fiat_neon`.

## 4. Teste a gravação (no carro, 5 minutos)

O teste faz uma segunda cópia e grava em um pedaço vazio da memória. **Ele não instala a interface.**

1. Copie `1_TESTAR/nordump.scr` para o cartão, no lugar do que está lá. Confirme que o `nordump.bin` já está guardado.
2. Ejete o cartão com segurança, coloque no rádio, ligue a chave e espere **5 minutos**.
3. Desligue a chave, tire o cartão e ligue de novo. O rádio deve voltar igual.
4. No computador, abra `teste.log`. Ele precisa dizer `result=ok`.

**Se não disser `result=ok`, não instale.** O rádio continua com o sistema original.

## 5. Instale (no carro, 10 minutos)

1. Apague do cartão `nordump.bin` e `copia2.bin`, que não cabem junto com a instalação. Tenha certeza de que o `nordump.bin` está guardado.
2. Copie para o cartão os três arquivos de `2_INSTALAR`: `fabrica.bin`, `novo.bin` e `nordump.scr`.
3. Ejete com segurança, coloque no rádio, ligue a chave e espere **10 minutos**.
4. Desligue a chave e **tire o cartão com o rádio desligado, antes de ligar de novo**. É o passo que mais dá errado.
5. Ligue. O menu novo deve aparecer.

> [!IMPORTANT]
> O cartão instala **só na primeira vez**. Se o rádio for ligado com ele de novo, o sistema de fábrica volta.

Confira CarPlay, Android Auto, rádio, som, Bluetooth, USB, câmera de ré e botões do volante. O papel de parede é escolhido em **Ajustes → Papel de parede**.

## Voltar ao sistema de fábrica

Coloque o mesmo cartão, ligue a chave, espere **10 minutos**, desligue e tire o cartão. Funciona também se a energia caiu no meio da instalação, desde que o rádio inicie pelo cartão. Guarde esse cartão.

## Trocar de versão depois

1. Monte a outra versão a partir do **mesmo `nordump.bin` original**.
2. No cartão, troque os três arquivos pelos da nova pasta `2_INSTALAR`.
3. Apague `usado.txt`, `resultado.log` e `volta.log` do cartão.
4. Repita o passo 5.

## Se algo der errado

| O que aconteceu | O que fazer |
|---|---|
| Menu antigo depois de instalar | Leia `resultado.log` no cartão. O campo `error` diz o motivo |
| Tela preta ou travada sem o cartão | Coloque o cartão da instalação e espere 10 minutos |
| Voltou ao de fábrica sozinho | Se existe `volta.log`, o rádio foi ligado de novo com o cartão dentro. Apague `usado.txt` e repita o passo 5 |
| "Este rádio tem outra versão de sistema" | Não é compatível. Não force |
| Nem o cartão recupera | É preciso abrir o rádio e regravar o chip de memória com o `nordump.bin`, em uma assistência de eletrônica |

## Ficou com dúvida?

Abra uma [issue](../../issues) com uma foto da tela **Ajustes → Version**. Não envie o `nordump.bin`.
