<p align="center"><img src="docs/images/icon.png" width="96" alt="Speed Media 2"></p>

<h1 align="center">Speed Media 2</h1>

<p align="center">Velocidade de 0,25x a 4x no YouTube e no YouTube Music, lembrada por canal, e alguns ajustes de layout. Leve, local e sem acesso à rede.</p>

<p align="center">

[![build](https://github.com/magnogoulart/speed-media-2/actions/workflows/build.yml/badge.svg)](https://github.com/magnogoulart/speed-media-2/actions/workflows/build.yml) ![version](https://img.shields.io/badge/version-2.1.2-blue) ![license](https://img.shields.io/badge/license-all%20rights%20reserved-lightgrey) ![data collection](https://img.shields.io/badge/data%20collection-none-brightgreen)

[Read in English](README.md)

</p>

## Instalar

| Navegador | Loja |
| --- | --- |
| Firefox | [addons.mozilla.org](https://addons.mozilla.org/firefox/addon/speed-media-2/) (em revisão) |
| Chrome | Chrome Web Store (em breve) |
| Edge | Edge Add-ons (em breve) |

![Speed Media 2](docs/images/screenshot.png)

## Funções

- Velocidade de 0,25x a 4x: botões de 0,5x a 4x e ajuste fino de 0,05 em 0,05. O áudio mantém o tom.
- Velocidade por canal: num vídeo, clique em "Lembrar Nx para este canal". Os canais salvos ficam na aba Canais.
- Velocidade separada para o YouTube Music.
- Transmissões ao vivo começam em 1x e nunca recebem a velocidade salva automaticamente.
- Abrir vídeos no modo normal, teatro, janela inteira (com o topo do YouTube) ou tela cheia no primeiro clique.
- Ocultar Shorts em todo lugar; links de Shorts abrem no player normal, com controle de velocidade.
- Opções sem distração: ocultar o feed inicial, os vídeos recomendados, os comentários, o chat ao vivo e as telas finais.
- Vídeos em abas abertas em segundo plano esperam você abrir a aba; playlists seguem normais.
- Responde sozinho ao "Você ainda está assistindo?".

## Atalhos

| Teclas | Ação |
| --- | --- |
| `Alt+. / Alt+,` | próxima / anterior velocidade |
| `Alt+Shift+. / Alt+Shift+,` | +0,1x / -0,1x |
| `Alt+0` | alterna entre 1x e a última velocidade |
| `hold Alt+B` | dobra a velocidade enquanto segura (máx. 4x) |
| `Alt+P` | janela flutuante (Chrome e Edge) |
| `Alt+L` | repetir o vídeo |

Os atalhos podem ser trocados em `chrome://extensions/shortcuts`, `edge://extensions/shortcuts` ou, no Firefox, `about:addons` > engrenagem > Gerenciar atalhos de extensões.

## Privacidade e permissões

Sem coleta de dados, sem servidor, sem análise de uso e sem requisições de rede feitas pela extensão. Ela atua só em youtube.com, music.youtube.com, m.youtube.com.

| Permissão | Para quê |
| --- | --- |
| `storage` | guarda suas configurações e os canais salvos no seu dispositivo |

Política completa: [PRIVACY.md](PRIVACY.md)

## Como funciona por dentro

- Nenhum script em segundo plano. O popup só carrega quando você clica no ícone.
- Script de conteúdo movido a eventos: reage a eventos de mídia (capturados no documento), à navegação interna do YouTube, à visibilidade da aba e ao teclado. Sem timers de verificação e sem observar a página inteira.
- A detecção de ao vivo observa só o atributo `class` do player (`ytp-live`), com a duração infinita como reserva.
- A velocidade em vigor é decidida pelo contexto: ao vivo > canal salvo > YouTube Music > padrão do YouTube.
- As opções de layout são CSS ligado e desligado por classes no `<html>`.
- O popup pergunta o contexto à aba ativa com `tabs.sendMessage`, então a extensão não precisa da permissão `tabs`.

## Compilar a partir do código

Requer Python 3.10+ e Pillow.

```
pip install pillow
python3 build.py
```

Saída em `dist/`: `speed-media-2.zip` (Chrome e Edge) e `speed-media-2-firefox.zip` (Firefox). Para testar sem empacotar, carregue a pasta `dist/speed-media-2` em `chrome://extensions` com o Modo do desenvolvedor ligado.

## Testes

76 verificações de ponta a ponta rodam no Chromium headless contra páginas simuladas, com Playwright.

```
pip install playwright pillow
python3 -m playwright install chromium
python3 build.py
sh tests/run_all.sh
```

Defina `CHROME_PATH` para usar outro Chromium. O Google Chrome oficial 137+ não carrega mais extensões sem pacote pela linha de comando; use o Chromium ou o Chrome for Testing.

| Teste | Cobre |
| --- | --- |
| `tests/vyt_test.py` | speed shortcuts, 4x ceiling, YouTube Music kept separate, other sites untouched |
| `tests/speed11_test.py` | Shorts, theater, full window, full screen on first click |
| `tests/speed12_test.py` | per-channel speed, shortcuts, boost, popup effects |
| `tests/live_test.py` | live streams start at 1x |

## Estrutura

```
src/            extension code (content script, popup, CSS)
fx/             small shared UI effects module (popup only)
build.py        builds dist/ for Chrome/Edge and Firefox
tests/          end-to-end tests with mocked YouTube pages
docs/           LEIA-ME.md shipped inside the package, store images
```

## Versões

Cada Release do GitHub com a tag `vX.Y.Z` (a mesma versão do manifest) recebe os pacotes das lojas anexados automaticamente pelo GitHub Actions. Veja o [CHANGELOG.md](CHANGELOG.md).

## Licença

Copyright (c) 2026 Magno Goulart. Todos os direitos reservados. O código é público para que qualquer pessoa confira o que a extensão faz; ele não pode ser copiado nem redistribuído. Veja o [LICENSE](LICENSE).

## Contato

speedmedia2@magnogl.com · [issues](https://github.com/magnogoulart/speed-media-2/issues)
