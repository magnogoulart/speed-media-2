# Speed Media 2 (2.1)

Velocidade de 1x a 3x e alguns ajustes do YouTube, sem pesar no navegador.

## Por que é leve
- Não tem processo em segundo plano (service worker). O popup só é carregado quando você clica no ícone.
- Só atua em youtube.com, music.youtube.com e m.youtube.com.
- Não usa timers permanentes nem observa a página inteira. Ele reage só a eventos que o navegador e o YouTube já disparam: mídia, navegação interna, visibilidade da aba e teclado.
- Os ajustes de layout são CSS ligado ou desligado por uma classe no `<html>`.
- Permissão única: `storage`. Sem acesso à rede.

## Funções
- Velocidade de 0,25x a 4x: botões de 0,5x a 4x e ajuste fino de 0,05 em 0,05. O áudio mantém o tom.
- Velocidade por canal: num vídeo do canal, "Lembrar Nx para este canal". A lista fica na aba Canais.
- Velocidade separada para o YouTube Music (aba YouTube do popup).
- Atalhos: Alt+. e Alt+, mudam de velocidade; com Shift, de 0,1 em 0,1; Alt+0 alterna entre 1x e a última; segurar Alt+B dobra a velocidade enquanto segura (máx. 4x); Alt+P abre a janela flutuante; Alt+L repete o vídeo.
- Ao abrir um vídeo:
  - Normal.
  - Modo teatro.
  - Janela inteira: o player ocupa a aba toda e o topo do YouTube (logo, busca e menu) continua visível. Com F11, vira tela cheia de verdade.
  - Tela cheia no 1º clique no vídeo: o navegador não deixa nenhuma extensão entrar em tela cheia sozinha, então o primeiro clique sobre o vídeo abre em tela cheia em vez de pausar. Quando o vídeo termina, a tela cheia fecha sozinha.
- Ocultar Shorts: tira as prateleiras de Shorts, o atalho no menu lateral, a aba Shorts dos canais e os Shorts nas buscas e sugestões. Links de Shorts abrem no player normal, com controle de velocidade.
- Ocultar chat ao vivo.
- Sem distrações: ocultar as recomendações da página inicial, os vídeos recomendados ao lado e os comentários.
- Ocultar cartões e telas finais que cobrem o fim do vídeo.
- Não tocar em aba aberta em segundo plano: o vídeo espera você abrir a aba. Depois que você viu a aba uma vez, nada é bloqueado, então playlists e filas do YouTube Music continuam normalmente.
- Responder "Você ainda está assistindo?" automaticamente no YouTube e no YouTube Music.

## Observações
- A extensão tem prioridade sobre a velocidade: se você trocar pelo menu do YouTube, ela volta para a velocidade do popup.
- O YouTube muda o código da página com frequência. Se alguma opção de layout parar de funcionar, o ajuste fica no `yt.css`.

## Instalar
- Chrome: `chrome://extensions` > Modo do desenvolvedor > Carregar sem compactação > pasta com o `manifest.json`.
- Edge: `edge://extensions` > Modo de desenvolvedor > Carregar sem pacote.
- Firefox: zip `-firefox`, carregado em `about:debugging` (temporário) ou assinado como não listado em addons.mozilla.org/developers (permanente).
