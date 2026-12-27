# NaviFly OD8: temas e interface nova para a multimídia 1 DIN com CarPlay e Android Auto

**Português** · [English](README.en.md)

Troque o visual da multimídia **NaviFly OD8** (tela de 6,86", 1280×480, MP5 1 DIN) por um dos **19 temas** ou por uma versão com a marca e a cor do seu carro, em português do Brasil. A instalação é por cartão microSD, sem abrir o aparelho. CarPlay, Android Auto, rádio, Bluetooth e som continuam com os programas originais.

![Antes e depois da interface da multimídia NaviFly OD8](imagens/antes_e_depois.jpg)

> [!WARNING]
> **Gravar o sistema de um rádio pode deixá-lo sem ligar.** A instalação foi testada em **um único aparelho**, com a versão `clio_laranja` e com um modelo laranja feito no personalizador. Os outros temas, marcas e opções passaram nos testes do computador, mas ainda não rodaram em um rádio. Use por sua conta e risco, sem garantia, e só depois de guardar a cópia do seu sistema original.

## O seu rádio serve?

Abra **Ajustes → Version** e compare. Só funciona se for exatamente:

```
APP: PC2307-6.2-WM-20250711-0950
```

No aparelho testado, a mesma tela mostra `OS: Melis4.0-20220107` e `MCU: AB5301_20250528_1101`. Se o APP for diferente, não instale. O programa confere a sua cópia e recusa outras versões. Veja [COMPATIBILIDADE.md](COMPATIBILIDADE.md).

## Personalizador: monte do seu jeito

![Telas montadas no personalizador](imagens/personalizador.jpg)

Uma página que roda no seu computador e mostra as 43 telas mudando, montadas em cima da cópia do seu rádio:

```bash
python -m pip install -r requirements.txt
python personalizador/servidor.py nordump.bin
```

Depois abra **http://localhost:3091**. Dá para mudar:

- **Tema**, cores, papel de parede e marca do carro
- **Ícones e nomes** dos botões do menu, com 6 formatos de menu
- **Rádio:** nomes nos botões, números nas estações e régua
- **Barra de volume:** 18 modelos
- **Barra de arrastar:** fundo, controles e botões
- **Relógio de descanso:** 9 modelos, com uma frase embaixo
- **Balanço do som** com o carro visto de cima e um nome na tela Versão
- **Letra:** 6 opções. Esta parte ainda não foi confirmada em um rádio; comece com a original

Ao salvar, os arquivos do cartão aparecem em `saida/`, já conferidos e simulados. O modelo `Exemplo laranja` vem pronto em **Salvos**. Ele é parecido com o que foi testado no rádio.

## Use com o Claude

O projeto traz uma [skill](.claude/skills/navifly-od8/SKILL.md) para o [Claude Code](https://claude.com/claude-code). Baixe o projeto, abra a pasta no Claude Code e peça, por exemplo:

> Quero personalizar a minha multimídia NaviFly OD8

Ele segue o mesmo caminho do manual: confere se o rádio serve, ajuda a copiar o original, monta o visual, prepara o cartão e lê os registros se algo falhar. Para usar a skill em qualquer pasta, copie `.claude/skills/navifly-od8` para `~/.claude/skills/`.

## 19 temas prontos

![Os 19 temas para a multimídia NaviFly OD8](imagens/temas.jpg)

| Tema | Nome no comando | Tema | Nome no comando |
|---|---|---|---|
| Porsche, inspirado no painel clássico do 911 | `porsche` | Carbono | `carbono` |
| Digital âmbar | `digital_ambar` | Couro | `couro` |
| Digital anos 90 | `digital90` | Trilha | `trilha` |
| Esportivo preto | `esportivo_preto` | Espaço | `espaco` |
| Esportivo grafite | `esportivo_grafite` | Quadrinhos | `quadrinhos` |
| Esportivo laranja | `esportivo_laranja` | Vidro | `vidro` |
| Esportivo | `esportivo` | Branco | `branco` |
| Neon | `neon` | Losango | `losango` |
| Retrô | `retro` | Minimalista | `minimalista` |
| Painel de carro | `painel` | | |

Cada tema muda os botões do menu, o fundo, o rádio, o equalizador, a barra de arrastar e o relógio.

![Telas de rádio e equalizador em três temas](imagens/telas_dos_temas.jpg)

## Marcas e cores

Qualquer tema pode ser usado com qualquer marca. Sem tema, a versão usa o visual escuro com a cor da marca.

![Versões por marca: Volkswagen, Fiat, Chevrolet, Ford, Toyota, Honda, Hyundai e Jeep](imagens/marcas.jpg)

| Versão | Nome no comando |
|---|---|
| Marcas | `volkswagen`, `fiat`, `chevrolet`, `ford`, `toyota`, `honda`, `hyundai`, `jeep` |
| Renault, com o nome Clio Campus | `clio_laranja`, `clio_amarelo`, `clio_vermelho`, `clio_azul`, `clio_verde`, `clio_roxo`, `clio_rosa` |

```bash
# marca com a cor dela
python montar_versao.py nordump.bin volkswagen

# marca com um tema
python montar_versao.py nordump.bin fiat --tema neon

# outro nome no cartão do meio (até 11 letras) e outra cor
python montar_versao.py nordump.bin volkswagen --nome "Gol G4" --cor 200,30,40
```

## Como instalar

Siga o **[MANUAL.md](MANUAL.md)**. Em resumo:

1. Copie o sistema original do seu rádio para um microSD.
2. No computador, monte a versão em cima da sua cópia.
3. Faça o teste de gravação no carro.
4. Instale. O mesmo cartão devolve o sistema de fábrica se for usado de novo.

## Perguntas frequentes

### Como atualizar o firmware da NaviFly OD8?

O menu do aparelho testado não tem botão de atualizar. Este projeto usa o microSD na entrada **TF**: o rádio inicia pelo cartão e grava a interface nova. Ele não atualiza os programas do rádio, só o visual.

### Onde baixar o firmware original da NaviFly OD8?

Não encontrei publicado, e ele não está aqui, porque pertence ao fabricante. O [MANUAL.md](MANUAL.md) mostra como copiar o que já está no seu aparelho.

### Dá para voltar ao sistema de fábrica?

Sim. O cartão de instalação leva a sua cópia original. Depois de instalar, usar o mesmo cartão de novo regrava o sistema de fábrica. Essa volta funcionou no aparelho testado.

### O CarPlay e o Android Auto continuam funcionando?

Os programas deles não são alterados. No aparelho testado, o CarPlay continuou funcionando depois da instalação. O Android Auto ainda não foi testado.

### Dá para instalar YouTube, Netflix ou outros aplicativos?

Não. O sistema é o Melis, e não o Android.

### Serve em outra multimídia MP5 com CarPlay?

Só se a tela "Version" mostrar o mesmo APP. Rádios parecidos por fora podem ter outro programa, e o arquivo errado pode deixar a tela sem imagem ou sem toque.

### Por que não há um arquivo pronto para baixar?

A cópia completa de um rádio leva o programa do fabricante, os ajustes e a chave do CarPlay do dono. Montar em cima da sua própria cópia também permite conferir se o rádio é compatível. **Nunca publique nem envie a sua cópia para ninguém.**

## O que muda e o que não muda

| Muda | Não muda |
|---|---|
| Ícones, cores, textos e papéis de parede | Programas do CarPlay, Android Auto, rádio, som e Bluetooth |
| Relógio do descanso de tela | Posição e função dos botões |
| Só português do Brasil; os outros idiomas saem | Inicialização do rádio |
| Só um tema de menu; os outros cinco saem | Ajustes salvos, pareamentos e imagem de abertura |

Duas opções ficam escondidas em Ajustes: "Idioma" e "Tema do menu". O cartão do meio, com o logo da marca, **continua abrindo o Android Auto**.

**Problema conhecido:** o ícone de voltar dentro do CarPlay deveria mostrar o logo da marca, mas no aparelho testado ele não mudou.

## Dúvidas

Abra uma [issue](../../issues), mande uma foto da tela **Ajustes → Version** e diga em que passo do manual você está. **Não envie o arquivo `nordump.bin`.**

## Créditos

- [Gamadril/d1s-melis-tools](https://github.com/Gamadril/d1s-melis-tools): programa que copia o sistema pelo cartão e documentação do formato.
- [liviafontenele/f133-carplay-screen-mods](https://github.com/liviafontenele/f133-carplay-screen-mods), [WSDOT1401/F133-headunit-rework](https://github.com/WSDOT1401/F133-headunit-rework) e [DavidClawson/headunit-toolkit](https://github.com/DavidClawson/headunit-toolkit): estudos de aparelhos com o mesmo chip.
- [Simple Icons](https://simpleicons.org): logos de oito marcas.
- Letras Inter, Montserrat, Sora, Manrope e Bebas Neue, sob a [SIL Open Font License](personalizador/motor/letras/OFL.txt).

## Licença e marcas

O código está sob a licença [MIT](LICENSE). Ela não cobre as letras, que têm licença própria, nem os logos: as marcas e os logotipos pertencem aos seus donos e aparecem só para identificar o carro ou o estilo do tema. O tema GTA V do personalizador é um desenho próprio, não oficial. Este projeto não tem ligação com NaviFly, Apple, Google, Rockstar Games, Porsche nem com as outras montadoras.
