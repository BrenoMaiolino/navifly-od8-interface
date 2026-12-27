# Compatibilidade: quais multimídias funcionam

O que importa é o **modelo e a versão do rádio**, não o carro. Levantamento de dezembro de 2026, feito com anúncios, manuais e projetos públicos.

| Multimídia | Situação |
|---|---|
| NaviFly OD8 com `PC2307-6.2-WM-20250711-0950` | **Testada** (um aparelho) |
| OD8 e OD3 da NaviFly, MEKEDE ou AUTOSHARK, sem fio | Talvez, só com a mesma versão na tela "Version" |
| OD2 e OD7, com CarPlay por fio | Não se sabe; o programa pode ser outro |
| OD1, sem CarPlay | Não se sabe |
| NaviFly OD4 | Não; o manual descreve Android |
| RA-303 e JST-WIRED 5605C (1280×480) | Não com este projeto: mesmo chip, outro programa |
| Rimoody MW5002, 8369HD, VENBES 7", JOY-W022, HZ-B500 | Não com este projeto: mesmo chip, outra tela ou outro programa |

O programa `montar_versao.py` confere a sua cópia e recusa qualquer outra versão. **Não remova essa conferência:** gravar o sistema de um rádio em outro pode deixá-lo com a tela errada, sem toque ou sem ligar.

Fontes: [OD8](https://manuals.plus/ae/1005010232483908), [modelos MEKEDE](https://manuals.plus/ae/1005007572754810), [AUTOSHARK](https://manuals.plus/ae/1005007964785056), [OD4](https://manuals.plus/ae/1005007347425319), [RA-303](https://github.com/liviafontenele/f133-carplay-screen-mods), [Rimoody](https://github.com/DerRolo/rimoody-f133-carplay-android-auto-radio-mod), [VENBES](https://github.com/VegaTF/venbes-carplay), [8369HD](https://github.com/maioance/8369hd-headunit-mod), [JOY-W022](https://github.com/DavidClawson/headunit-toolkit).
