/* ESTILO RUSH: Duel — credenciais temporárias de TURN (reserva P2P).
 *
 * A chave secreta da Cloudflare Realtime vive só nos secrets deste Worker
 * (TURN_KEY_ID / TURN_KEY_SECRET). O jogo recebe apenas credenciais ICE
 * temporárias (TTL curto), e só as usa se a conexão direta falhar.
 *
 * Interruptor: variável TURN_ENABLED = "0" desliga a reserva na hora
 * (o jogo volta a jogar só com STUN, sem precisar de nova versão).
 */

const TTL_SECONDS = 7200; /* 2h: cobre uma sessão longa sem virar credencial eterna */
const RATE_LIMIT = 30; /* pedidos por IP por minuto (por isolate; teto de abuso, não de uso normal) */
const RATE_WINDOW_MS = 60_000;

const hits = new Map(); /* ip -> [timestamps] */
let rtcCookie = null; /* cookie opcional da Cloudflare p/ acelerar a geração */

function allowedOrigins(env) {
  return (env.ALLOWED_ORIGINS || 'https://ederdandan.github.io')
    .split(',').map((s) => s.trim()).filter(Boolean);
}

function corsHeaders(env, request) {
  const origin = request.headers.get('Origin');
  const headers = {
    'Access-Control-Allow-Methods': 'GET, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Max-Age': '86400',
    'Vary': 'Origin',
  };
  if (origin && allowedOrigins(env).includes(origin)) {
    headers['Access-Control-Allow-Origin'] = origin;
  }
  return headers;
}

function json(env, request, status, body) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      ...corsHeaders(env, request),
    },
  });
}

function rateLimited(ip) {
  const now = Date.now();
  const list = (hits.get(ip) || []).filter((t) => now - t < RATE_WINDOW_MS);
  list.push(now);
  hits.set(ip, list);
  if (hits.size > 5000) { /* não deixa o Map crescer sem fim */
    for (const [k, v] of hits) if (!v.length || now - v[v.length - 1] > RATE_WINDOW_MS) hits.delete(k);
  }
  return list.length > RATE_LIMIT;
}

async function customIdentifier(ip) {
  /* hash curto do IP: permite enxergar abuso no analytics sem guardar o IP */
  try {
    const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('estilo-rush:' + ip));
    const hex = [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, '0')).join('');
    return 'er-' + hex.slice(0, 24);
  } catch (e) {
    return 'estilo-rush-duel';
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get('Origin');

    if (request.method === 'OPTIONS') {
      if (origin && !allowedOrigins(env).includes(origin)) return new Response(null, { status: 403 });
      return new Response(null, { status: 204, headers: corsHeaders(env, request) });
    }
    if (url.pathname === '/health') {
      return json(env, request, 200, { ok: true, enabled: env.TURN_ENABLED !== '0' });
    }
    if (url.pathname !== '/ice-servers' && url.pathname !== '/') {
      return json(env, request, 404, { error: 'not_found' });
    }
    if (request.method !== 'GET') {
      return json(env, request, 405, { error: 'method_not_allowed' });
    }
    if (origin && !allowedOrigins(env).includes(origin)) {
      return json(env, request, 403, { error: 'origin_not_allowed' });
    }
    if (env.TURN_ENABLED === '0') {
      return json(env, request, 503, { error: 'turn_disabled' });
    }
    if (!env.TURN_KEY_ID || !env.TURN_KEY_SECRET) {
      return json(env, request, 503, { error: 'turn_not_configured' });
    }

    const ip = request.headers.get('CF-Connecting-IP') || 'unknown';
    if (rateLimited(ip)) {
      return json(env, request, 429, { error: 'rate_limited' });
    }

    let res;
    try {
      const headers = {
        'Authorization': 'Bearer ' + env.TURN_KEY_SECRET,
        'Content-Type': 'application/json',
      };
      if (rtcCookie) headers['Cookie'] = rtcCookie;
      res = await fetch(
        'https://rtc.live.cloudflare.com/v1/turn/keys/' + env.TURN_KEY_ID + '/credentials/generate-ice-servers',
        {
          method: 'POST',
          headers,
          body: JSON.stringify({ ttl: TTL_SECONDS, customIdentifier: await customIdentifier(ip) }),
          signal: AbortSignal.timeout(4000),
        },
      );
      const setCookie = res.headers.get('Set-Cookie');
      if (setCookie) rtcCookie = setCookie.split(';')[0];
    } catch (e) {
      return json(env, request, 502, { error: 'turn_upstream_unreachable' });
    }
    if (!res.ok) {
      return json(env, request, 502, { error: 'turn_upstream_error', status: res.status });
    }

    let data;
    try { data = await res.json(); } catch (e) {
      return json(env, request, 502, { error: 'turn_upstream_bad_json' });
    }
    const raw = data && data.iceServers;
    const iceServers = Array.isArray(raw) ? raw : (raw ? [raw] : null);
    if (!iceServers || !iceServers.length) {
      return json(env, request, 502, { error: 'turn_upstream_empty' });
    }
    return json(env, request, 200, {
      iceServers,
      ttl: TTL_SECONDS,
      expiresAt: Date.now() + TTL_SECONDS * 1000,
    });
  },
};
