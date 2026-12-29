# ESTILO RUSH: Duel — simulador em validação

Simulador interativo (arquivo único) do **Estilo Rush: Duel**, duelo de agilidade visual com moldes de roupa: encontre no tecido o trecho que o molde reproduz da carta-objetivo — peça, lugar e giro certos — e bata a campainha antes do oponente.

Jogo em validação, publicado no GitHub Pages para o Eder testar no aparelho: https://ederdandan.github.io/tailor-master-duel/

## Como abrir e testar

Abra a URL acima (ou `estilo-rush-simulador.html`) no navegador do celular ou do PC (arquivo local funciona; o núcleo não depende de CDN). Para a Sala P2P é preciso internet: quem cria a sala compartilha o código de 4 caracteres ou o convite, os dois apertam "Estou pronto" e o anfitrião inicia.

Modos: Vs. Bot (3 níveis), Contrarrelógio (10 rodadas), Sala P2P e Desafio do dia. Tem tutorial jogável em "Como jogar", perfil local opcional, loja de coleções/molduras com moedas do jogo e progressão de nível (giro e, no nível máximo, recorte entre as casas).

## Observações

- Versão atual: **Simulador v2.3** (visível no rodapé do lobby) — v2.2 corrigiu justiça/largada após teste de carga com 30 duplas; v2.3 adiciona **reserva TURN (Cloudflare)** para redes onde a conexão direta é impossível (4G/CGNAT): credencial temporária buscada em paralelo ao abrir a Sala P2P, direto continua direto sem delay, sala mostra "direto" ou "via reserva" com o ping, e `?relay=1` força a reserva para testar. Detalhes em `worker/README.md`.
- PWA: `index.html` abre o jogo direto e `sw.js` guarda o shell (HTML network-first, cache só para offline).
- Dados (perfil, moedas, estatísticas) ficam salvos só no navegador do aparelho.
