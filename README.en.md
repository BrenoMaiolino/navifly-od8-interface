# NaviFly OD8 custom UI: 19 themes for the 6.86" 1 DIN CarPlay / Android Auto head unit

[Português](README.md) · **English**

Replace the stock look of the **NaviFly OD8** head unit (6.86", 1280×480, Allwinner F133, Melis 4.0) with one of **19 themes** or a version with your car brand and color. It installs from a microSD card, without opening the unit. CarPlay, Android Auto, radio, Bluetooth and audio keep the original programs.

![NaviFly OD8 interface before and after](imagens/antes_e_depois.jpg)

> [!WARNING]
> **Flashing a head unit can leave it unable to boot.** Installation has been tested on **one unit only**, with the `clio_laranja` version and one orange design made in the customizer. The other themes, brands and options passed the checks on the computer but have not run on a real unit yet. Use at your own risk, with no warranty, and only after saving a copy of your original system.

> [!IMPORTANT]
> **The interface is in Brazilian Portuguese only.** The other languages are removed.

## Will it work on my unit?

Open **Settings → Version**. It only works if the APP line is exactly:

```
APP: PC2307-6.2-WM-20250711-0950
```

The tool checks your own dump and refuses any other version. Similar units (OD3, MEKEDE, AUTOSHARK) may work only if they show the same version. See [COMPATIBILIDADE.md](COMPATIBILIDADE.md) (Portuguese).

## Customizer

![Screens made in the customizer](imagens/personalizador.jpg)

A local page that rebuilds all 43 screens on top of your own dump: theme, colors, wallpaper, icons, menu names, radio screen, 18 volume bars, pull-down panel, 9 standby clocks, balance screen and font. The page itself is in Portuguese.

```bash
python -m pip install -r requirements.txt
python personalizador/servidor.py nordump.bin      # then open http://localhost:3091
```

Saving creates the card files in `saida/`, already checked and simulated. Changing the font has not been confirmed on a real unit; start with `original`.

## Use it with Claude

The repo includes a [Claude Code](https://claude.com/claude-code) [skill](.claude/skills/navifly-od8/SKILL.md). Open the folder in Claude Code and ask it to customize your NaviFly OD8. It checks compatibility, helps you dump the original, builds the look, prepares the card and reads the logs if something fails.

## Ready-made themes

![19 themes for the NaviFly OD8 head unit](imagens/temas.jpg)

Any theme can be combined with any brand:

```bash
python -m pip install -r requirements.txt
python montar_versao.py --lista                       # list versions and themes
python montar_versao.py nordump.bin fiat --tema neon
python montar_versao.py nordump.bin volkswagen --nome "Golf" --cor 200,30,40
```

## How it works

1. Boot the unit from a microSD card and dump its flash, using [Gamadril's nor_dumper](https://github.com/Gamadril/d1s-melis-tools).
2. Build the new interface on top of **your own** dump. The tool compares the result with the original and simulates the card.
3. Run a write test on an empty flash block, in the car.
4. Install. Using the same card again restores the factory system. That restore worked on the tested unit.

The boot area and your saved settings are never written. Full steps are in [MANUAL.md](MANUAL.md) (Portuguese; a browser translator works well).

There is no ready-made firmware to download: a full dump contains the manufacturer's software and the owner's CarPlay key. **Never publish or send yours.**

## Questions and support

Open an [issue](../../issues) with a photo of the Version screen. **Do not attach your dump.**

## License

Code under [MIT](LICENSE). Logos and trademarks belong to their owners and are not covered by it. Fonts are under the SIL Open Font License. The GTA V theme is original, unofficial artwork. Not affiliated with NaviFly, Apple, Google, Rockstar Games, Porsche or any other car maker.
