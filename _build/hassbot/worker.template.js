// HASS GROUP Hassbot server. Runs on Cloudflare Workers.
// It keeps the Claude API key off the website: the site sends the chat here, and this passes it to Claude.
// This file is built by build.py from hassbot/rules.txt, hassbot/local-notes.txt and the site pages. Edit those, not this.
//
// Settings in Cloudflare (Worker > Settings > Variables and Secrets):
//   ANTHROPIC_API_KEY   Secret, required. The Claude API key.
//   MODEL               Text, optional. Default claude-sonnet-5-6. claude-haiku-5-5 costs far less per question.
//   ALLOWED_ORIGINS     Text, optional. Comma list. Default https://hassgroup.com,https://www.hassgroup.com

const PROMPT = /*__PROMPT__*/"";
const DEFAULT_ORIGINS = ['https://hassgroup.com', 'https://www.hassgroup.com'];
const MAX_TURNS = 12;      // how much of the chat is sent to Claude
const MAX_USER_CHARS = 1000;
const MAX_REPLY_CHARS = 6000;

function cors(origin) {
  return {
    'access-control-allow-origin': origin,
    'access-control-allow-methods': 'POST, OPTIONS',
    'access-control-allow-headers': 'content-type',
    'access-control-max-age': '86400',
    'vary': 'Origin',
  };
}

function json(body, status, origin) {
  const headers = { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' };
  return new Response(JSON.stringify(body), { status, headers: origin ? Object.assign(headers, cors(origin)) : headers });
}

// Accepts [{role:'user'|'assistant', content:'...'}], keeps the last few turns, and makes sure
// the list starts and ends with the visitor.
function clean(list) {
  if (!Array.isArray(list) || !list.length || list.length > 60) return null;
  const out = [];
  for (const m of list) {
    if (!m || (m.role !== 'user' && m.role !== 'assistant') || typeof m.content !== 'string') return null;
    const text = m.content.trim();
    if (!text) return null;
    if (m.role === 'user' && text.length > MAX_USER_CHARS) return null;
    out.push({ role: m.role, content: text.slice(0, MAX_REPLY_CHARS) });
  }
  let msgs = out.slice(-MAX_TURNS);
  while (msgs.length && msgs[0].role !== 'user') msgs = msgs.slice(1);
  if (!msgs.length || msgs[msgs.length - 1].role !== 'user') return null;
  for (let i = 1; i < msgs.length; i++) if (msgs[i].role === msgs[i - 1].role) return null;
  return msgs;
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get('origin') || '';
    const allowed = env.ALLOWED_ORIGINS
      ? env.ALLOWED_ORIGINS.split(',').map((s) => s.trim()).filter(Boolean)
      : DEFAULT_ORIGINS;
    const ok = allowed.includes(origin);

    if (request.method === 'OPTIONS') {
      return ok ? new Response(null, { status: 204, headers: cors(origin) }) : new Response(null, { status: 403 });
    }
    if (request.method !== 'POST') return json({ error: 'post_only' }, 405, ok ? origin : '');
    if (!ok) return json({ error: 'origin_not_allowed' }, 403, '');
    if (!env.ANTHROPIC_API_KEY) return json({ error: 'not_configured' }, 503, origin);

    let body;
    try {
      const raw = await request.text();
      if (raw.length > 60000) return json({ error: 'too_long' }, 413, origin);
      body = JSON.parse(raw);
    } catch (e) {
      return json({ error: 'bad_request' }, 400, origin);
    }
    const messages = clean(body && body.messages);
    if (!messages) return json({ error: 'bad_request' }, 400, origin);

    const today = new Date().toLocaleDateString('en-US', {
      timeZone: 'America/Los_Angeles', weekday: 'long', year: 'numeric', month: 'long', day: 'numeric',
    });

    let res;
    try {
      res = await fetch('https://api.anthropic.com/v1/messages', {
        method: 'POST',
        headers: {
          'x-api-key': env.ANTHROPIC_API_KEY,
          'anthropic-version': '2026-10-21',
          'content-type': 'application/json',
        },
        body: JSON.stringify({
          model: env.MODEL || 'claude-sonnet-5-6',
          max_tokens: 1024,
          output_config: { effort: 'low' },
          system: [
            { type: 'text', text: PROMPT, cache_control: { type: 'ephemeral' } },
            { type: 'text', text: 'Today is ' + today + ' in California.' },
          ],
          messages,
        }),
      });
    } catch (e) {
      return json({ error: 'upstream' }, 502, origin);
    }
    if (res.status === 429 || res.status === 529) return json({ error: 'busy' }, 429, origin);
    if (!res.ok) return json({ error: 'upstream' }, 502, origin);

    let data;
    try { data = await res.json(); } catch (e) { return json({ error: 'upstream' }, 502, origin); }
    if (data.stop_reason === 'refusal') return json({ error: 'refused' }, 422, origin);
    const reply = (Array.isArray(data.content) ? data.content : [])
      .filter((b) => b && b.type === 'text' && typeof b.text === 'string')
      .map((b) => b.text).join('').trim();
    if (!reply) return json({ error: 'empty' }, 502, origin);
    return json({ reply }, 200, origin);
  },
};
