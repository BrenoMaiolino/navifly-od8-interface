---
name: navifly-od8
description: Personaliza e instala por microSD a interface da multimídia NaviFly OD8 (6,86", 1280×480, CarPlay e Android Auto, Allwinner F133, Melis 4.0, APP PC2307-6.2-WM-20250711-0950) - temas, ícones, cores, papel de parede, relógio, barra de volume, barra de arrastar, rádio e nomes. Use quando a pessoa pedir para mudar o visual, o firmware, o tema ou a skin dessa multimídia, fazer backup dela, preparar o cartão SD, voltar ao sistema de fábrica ou entender por que uma instalação falhou. Also use for "NaviFly OD8 theme/skin/firmware/custom UI".
---

# NaviFly OD8: personalizar e instalar

Você ajuda a pessoa a trocar **só o visual** da multimídia. Os programas, a inicialização e os ajustes salvos ficam iguais aos de fábrica. Fale na língua da pessoa, em frases simples: ela costuma ser dona de carro, não programadora.

Este arquivo fica em `.claude/skills/navifly-od8/` do repositório `navifly-od8-interface`. Os comandos abaixo partem da pasta principal do repositório.

## Regras que não mudam

1. **Só esta versão de rádio.** A tela **Ajustes → Version** precisa mostrar `PC2307-6.2-WM-20250711-0950`. Os programas conferem a cópia e recusam outra. Nunca remova essa conferência nem adapte para outro rádio sem a cópia dele e um estudo novo.
2. **Sem cópia do original, nada é gravado.** O `nordump.bin` precisa estar guardado em dois lugares.
3. **Nenhum dado da pessoa sai do computador.** O `nordump.bin` leva a chave do CarPlay e os ajustes dela. Não publique, não envie e não ponha no Git. O mesmo vale para `novo.bin`, `fabrica.bin` e arquivos `.vft`. Antes de publicar qualquer coisa, procure também nome, telefone, e-mail, Pix, nome do computador e o autor dos commits, inclusive no histórico.
4. **Antes de apagar ou gravar um cartão**, mostre o nome, o tamanho e o que há nele, e espere o sim. Nunca escolha o disco por suposição.
5. **Nenhum botão muda de lugar nem de função.** Só desenhos, cores, textos e fundos.
6. **Não prometa.** Passar na comparação e na simulação não prova que funciona no rádio. Diga o que já rodou em um aparelho e o que não rodou.
7. **Avise do risco** antes da primeira gravação: um erro pode deixar o rádio sem ligar, e aí é preciso abrir o aparelho e regravar o chip.

## O que já rodou em um rádio de verdade (um aparelho)

| Rodou | Ainda não |
|---|---|
| Versão laranja do Clio Campus | Os outros temas e as outras marcas |
| Ícones novos, volume "Degraus", barra de arrastar preta com controle grosso | Os outros modelos de barra |
| Números de 1 a 6 e nomes nos botões do rádio | Régua e logos no rádio |
| Carro visto de cima no Balanço, nome na tela Versão | Menus novos (Aplicativos, Vidro, Colunas...) |
| Relógio de 12 números com frase embaixo, no tamanho grande | Os outros relógios |
| Cópia do original, instalação e volta ao de fábrica pelo cartão | Troca de letra; ícone de voltar do CarPlay, que não mudou |

O relógio grande funcionou, mas ficou grande demais no carro. Sugira o **Normal**.

## Caminho completo

### 1. Conferir o rádio e copiar o original
Siga os passos 1 e 2 do [MANUAL.md](../../../MANUAL.md). O resultado é um `nordump.bin` de 16.777.216 bytes. Copie para a pasta do projeto, que já o ignora no Git.

### 2. Montar o visual
```bash
python -m pip install -r requirements.txt
python personalizador/servidor.py nordump.bin
```
Abra http://localhost:3091. A pessoa escolhe e vê as 43 telas mudarem. **Salvar** cria o modelo em `personalizador/modelos/` e os arquivos do cartão em `saida/<nome>/`.

Para um tema pronto, sem abrir a página:
```bash
python montar_versao.py --lista
python montar_versao.py nordump.bin volkswagen --tema neon
```

Só siga se aparecer **"Compatível com o original"** (ou "sem erros" no comando). Se houver falha, leia a mensagem, corrija a causa e monte de novo. Não contorne a conferência.

### 3. Testar a gravação, só na primeira vez
Copie `1_TESTAR/nordump.scr` para o cartão. São 5 minutos no carro. O `teste.log` precisa ter `result=ok`.

### 4. Instalar
1. Confirme que o `nordump.bin` está guardado. Apague do cartão `nordump.bin` e `copia2.bin`, que não cabem junto.
2. Copie `novo.bin`, `fabrica.bin` e `nordump.scr` de `2_INSTALAR`.
3. Apague `usado.txt`, `resultado.log` e `volta.log`, se existirem.
4. Leia os três arquivos de volta e compare com os de origem. Ejete.
5. No carro: chave desligada, cartão na entrada **TF**, chave ligada sem partida, **10 minutos**, chave desligada, **tirar o cartão com o rádio desligado** e só então ligar.

A última parte é a que mais dá errado: se o rádio ligar outra vez com o cartão, ele volta ao de fábrica.

### 5. Conferir
CarPlay, Android Auto, rádio, som, Bluetooth, USB, câmera de ré, volume, barra de arrastar e descanso de tela. Peça uma foto ou um vídeo.

## Quando algo falha

Leia o cartão **antes** de mexer nele e guarde os registros:

| Arquivo | O que diz |
|---|---|
| `resultado.log` | A instalação: `result`, `etapa`, `error`, e o código do sistema antes (`atual`) e depois (`depois`) |
| `volta.log` | A última volta ao de fábrica |
| `usado.txt` | O cartão já instalou: da próxima vez ele volta ao de fábrica |

- **Menu antigo e existe `volta.log`:** o rádio foi ligado de novo com o cartão. Se `atual` já era o de fábrica, ele rodou três vezes ou mais. Não conclua que o visual tem defeito.
- **`result=ok` em `resultado.log` e a tela travou:** a gravação deu certo e o problema está em uma peça nova. Pergunte se travou ao ligar ou ao abrir uma tela. Volte ao último modelo que funcionou e acrescente **uma mudança por vez**.
- **`este nao e o radio certo`:** outra versão. Pare.
- **Nada no cartão:** o rádio não iniciou por ele. Confira a entrada TF e tente o furinho RST uma vez.

Não aponte uma causa sem prova. Diga o que é fato, o que é suspeita e qual teste separa os dois.

## Mexer no código

Leia [referencias/formato.md](referencias/formato.md) antes. Depois de qualquer mudança:
1. Monte ao menos um modelo de cada tema afetado e confira "Compatível com o original".
2. Rode `python gerador/cartao.py nordump.bin novo.bin pasta` e confira que todas as linhas começam com `OK`.
3. Olhe as telas geradas. Texto cortado e cor sem contraste não aparecem na comparação.
4. Antes de publicar, procure por `*.bin`, `*.vft`, `*.log`, endereços e caminhos pessoais.
