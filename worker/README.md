# estilo-rush-turn (Cloudflare Worker)

Entrega credenciais temporárias de TURN (Cloudflare Realtime) para o
Estilo Rush: Duel. A reserva só entra quando a conexão direta entre os
dois aparelhos é impossível (4G/CGNAT/rede fechada); quem conecta direto
não passa por aqui e não ganha delay.

- URL: `https://estilo-rush-turn.catequeseemcancao.workers.dev/ice-servers`
- `GET /health` — estado do interruptor, sem credencial.
- Credencial com TTL de 2h, busca em paralelo ao abrir a Sala P2P;
  se falhar, o jogo segue só com STUN.
- CORS e origem restritos a `https://ederdandan.github.io`;
  rate-limit por IP no Worker.
- **Interruptor:** variável `TURN_ENABLED=0` no Worker desliga a reserva
  na hora, sem nova versão do jogo.
- Segredos (`TURN_KEY_ID`, `TURN_KEY_SECRET`) vivem só nos secrets do
  Worker — nunca neste repo. A TURN key chama-se `estilo-rush-duel`
  (Cloudflare → Realtime → TURN).
- Custo: cota grátis de 1.000 GB/mês da Cloudflare Realtime, depois
  US$ 0,05/GB. Uma partida via reserva usa menos de 0,5 MB.
- Teste da rota: abrir o jogo com `?relay=1` força a reserva.
