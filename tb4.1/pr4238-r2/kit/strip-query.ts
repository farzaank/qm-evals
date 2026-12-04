// Forwards to $UPSTREAM with the query string dropped (QM's sandbox model gateway refuses query params) and the API key
// (Bun's 300-second fetch timeout and the server idle timeout are off, as in Garry's metering proxy: long reasoning calls exceed them)
// read from $TOKEN_FILE on every request, so the key can be refreshed without restarting anything.
import { readFileSync } from 'fs';
const up = process.env.UPSTREAM!.replace(/\/$/, '');
const tf = process.env.TOKEN_FILE!;
Bun.serve({ hostname: '127.0.0.1', port: 8798, idleTimeout: 0, async fetch(req) {
  const u = new URL(req.url);
  const h = new Headers(req.headers); h.delete('host'); h.delete('content-length'); h.delete('authorization');
  h.set('x-api-key', readFileSync(tf, 'utf8').trim());
  try {
    const r = await fetch(up + u.pathname, { method: req.method, headers: h, body: req.method === 'GET' ? undefined : await req.arrayBuffer(), decompress: false, timeout: false } as any);
    const rh = new Headers(r.headers); rh.delete('content-length'); rh.delete('content-encoding'); rh.delete('transfer-encoding');
    return new Response(r.body, { status: r.status, headers: rh });
  } catch (e) {
    console.error(new Date().toISOString(), 'upstream error', String(e).slice(0, 200));
    return new Response(JSON.stringify({ type: 'error', error: { type: 'api_error', message: 'relay: upstream unreachable' } }), { status: 502, headers: { 'content-type': 'application/json' } });
  }
}});
console.log('strip-query relay on 127.0.0.1:8798');
