# DimScreen Multi

Escurecedor de tela para Windows, tipo o **DimScreen** original, mas com suporte
de verdade a **vários monitores** — cada tela com seu próprio nível.

Sem dependências: só Python 3 (stdlib + ctypes/win32). Não precisa de pip.

## Como usar

Duplo clique em **`DimScreen Multi.vbs`** (roda sem console).
Se der algum erro, use `iniciar-debug.bat` para ver a mensagem.

O ícone aparece na bandeja do sistema.

## Atalhos globais

| Atalho | Ação |
|---|---|
| `Ctrl+Alt+↓` | escurece o monitor **onde o mouse está** (+10%) |
| `Ctrl+Alt+↑` | clareia o monitor onde o mouse está (−10%) |
| `Ctrl+Alt+Shift+↓` | escurece **todos** os monitores |
| `Ctrl+Alt+Shift+↑` | clareia todos os monitores |
| `Ctrl+Alt+D` | liga/desliga tudo (guarda o último nível) |
| `Ctrl+Alt+0` | zera tudo |

Clique **esquerdo** no ícone da bandeja também liga/desliga tudo.
Clique **direito** abre o menu com um submenu por monitor.

## Menu da bandeja

- Um submenu por monitor, com o nome real lido do EDID (ex.: `Odyssey G5`),
  resolução e o nível atual — 0% a 90% de 10 em 10.
- **Todos os monitores** — aplica o mesmo nível em tudo.
- **Zerar tudo**.
- **Manter sempre no topo** — reforça o z-order a cada 2,5 s (desligue se
  atrapalhar alguma janela topmost sua).
- **Iniciar com o Windows** — grava em `HKCU\...\CurrentVersion\Run`.
- **Redetectar monitores** — normalmente é automático (`WM_DISPLAYCHANGE`),
  use se ligar/desligar uma tela e algo não atualizar.
- **Atalhos / sobre** — mostra os atalhos, os monitores detectados e avisa se
  algum atalho falhou por conflito com outro programa.

## Configuração

`%APPDATA%\DimScreenMulti\config.json`, criado no primeiro ajuste:

```json
{
  "step": 10,
  "max_level": 90,
  "keep_on_top": true,
  "hotkeys": {
    "cursor_more": "ctrl+alt+down",
    "cursor_less": "ctrl+alt+up",
    "all_more": "ctrl+alt+shift+down",
    "all_less": "ctrl+alt+shift+up",
    "toggle_all": "ctrl+alt+d",
    "reset_all": "ctrl+alt+0"
  },
  "levels": {
    "SAM7489_HX5L500023": 40
  }
}
```

- `step` — tamanho do passo (1 a 50). Use `5` para ajuste mais fino.
- `max_level` — escurecimento máximo (teto de 95, para a tela nunca sumir).
- `keep_on_top` — reforço periódico de z-order.
- `levels` — nível salvo por monitor. A chave vem do EDID
  (fabricante + número de série), então **não troca** se você mudar os cabos
  de porta ou reordenar as telas.

Edite o arquivo com o programa fechado; ele é lido no boot.

## Como funciona

Uma janela por monitor com
`WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOPMOST | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE`,
preta, com alpha = nível%. `WS_EX_TRANSPARENT` + `WM_NCHITTEST → HTTRANSPARENT`
deixam o clique passar direto; `WS_EX_NOACTIVATE` impede roubo de foco;
`WS_EX_TOOLWINDOW` tira do Alt+Tab e da barra de tarefas.

O processo é `PER_MONITOR_AWARE_V2`, então os retângulos batem com os pixels
físicos mesmo com monitores em escalas de DPI diferentes.

## Limitações

- É escurecimento por **software**: não mexe no backlight real, não economiza
  energia do monitor.
- Jogos em **fullscreen exclusivo** passam por cima do overlay (em
  *borderless/janela* funciona normal).
- A tela de bloqueio, o UAC e o Ctrl+Alt+Del ficam sem o efeito — são
  desktops separados do Windows, inacessíveis a um app comum.
