/* HASS GROUP Hassbot: the chat on hassgroup.com.
   Live site: sends the chat to the Hassbot server named in data-endpoint (see _build/hassbot/README.md).
   Private Claude preview: no server, so it asks Claude through the viewer's own account. */
(function () {
  'use strict';
  var panel = document.getElementById('hassbot-panel');
  if (!panel) return;
  var launch = document.querySelector('.hassbot-launch');
  var log = panel.querySelector('.hassbot-log');
  var form = panel.querySelector('.hassbot-form');
  var input = form.querySelector('input');
  var send = form.querySelector('button');
  var endpoint = panel.getAttribute('data-endpoint') || '';

  var PHONE = '(805) 888-0133';
  var HELLO = 'Hi, I\u2019m Hassbot AIQ, the HASS GROUP AI. Ask me about homes, prices and neighborhoods in Ventura and Santa Barbara counties, or how we sell a home.';
  var CALL = ' Call or text Andy at ' + PHONE + '.';
  var KEY = 'hg-hassbot';
  var MAX_TURNS = 12;
  var MAX_LEN = 500;
  var turns = [];
  var busy = false;
  var samplePromise = null;
  var wide = !window.matchMedia || window.matchMedia('(min-width: 700px)').matches;

  function save() {
    try {
      sessionStorage.setItem(KEY, JSON.stringify({ open: !panel.hidden, turns: turns.slice(-MAX_TURNS) }));
    } catch (e) {}
  }
  function load() {
    try {
      var s = JSON.parse(sessionStorage.getItem(KEY) || 'null');
      if (!s || !Array.isArray(s.turns)) return null;
      var ok = s.turns.filter(function (t) {
        return t && (t.role === 'user' || t.role === 'assistant') && typeof t.content === 'string' && t.content;
      });
      while (ok.length && ok[ok.length - 1].role === 'user') ok.pop(); // a question that never got its answer
      turns = ok;
      return s;
    } catch (e) { return null; }
  }

  function add(kind, text) {
    var d = document.createElement('div');
    d.className = 'hassbot-msg hassbot-msg--' + kind;
    d.textContent = text;
    log.appendChild(d);
    log.scrollTop = log.scrollHeight;
    return d;
  }
  function render() {
    log.textContent = '';
    add('bot', HELLO);
    turns.forEach(function (t) { add(t.role === 'user' ? 'me' : 'bot', t.content); });
  }
  function open(focus) {
    panel.hidden = false;
    if (launch) launch.setAttribute('aria-expanded', 'true');
    if (!log.firstChild) render();
    if (focus !== false) input.focus();
    save();
    previewCheck();
  }
  // Private preview only: find out early whether Claude can answer on this page.
  var checked = false;
  function previewCheck() {
    if (endpoint || checked) return;
    checked = true;
    if (!window.claude || typeof window.claude.use !== 'function') return;
    samplePromise = samplePromise || window.claude.use('sample');
    samplePromise.then(function (sample) {
      if (!sample) add('note', 'Preview note: Hassbot cannot connect on this page of the preview.');
    });
  }
  function close() {
    panel.hidden = true;
    if (launch) { launch.setAttribute('aria-expanded', 'false'); launch.focus(); }
    save();
  }

  function viaServer(msgs) {
    return fetch(endpoint, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ messages: msgs })
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) {
        if (!r.ok || !j.reply) { throw { code: j.error || 'failed' }; }
        return String(j.reply);
      });
    });
  }

  function viaPreview(msgs, bubble) {
    if (!window.claude || typeof window.claude.use !== 'function' || !window.HASSBOT_PROMPT) {
      return Promise.reject({ code: 'offline' });
    }
    samplePromise = samplePromise || window.claude.use('sample');
    var wait = new Promise(function (resolve) { setTimeout(function () { resolve(null); }, 25000); });
    return Promise.race([samplePromise, wait]).then(function (sample) {
      if (!sample) { throw { code: 'offline' }; }
      return sample([{ role: 'user', content: window.HASSBOT_PROMPT }].concat(msgs), {
        cache: false,
        onText: function (u) { bubble.textContent = u.text; log.scrollTop = log.scrollHeight; }
      });
    }).then(function (res) { return res.text; });
  }

  function problem(e) {
    var code = e && e.code;
    if (code === 'busy' || code === 'rate_limited') return 'Hassbot is busy right now. Try again in a minute.' + CALL;
    if (code === 'refused') return 'I can\u2019t help with that one.' + CALL;
    if (code === 'not_granted') return 'Hassbot needs your OK to answer in this preview.';
    if (code === 'offline' || code === 'not_configured' || code === 'sampling_disabled' || code === 'not_declared') {
      return 'Hassbot is not available right now.' + CALL;
    }
    return 'That did not go through. Try again.' + CALL;
  }

  function ask(text) {
    text = (text || '').trim().slice(0, MAX_LEN);
    if (!text || busy) return;
    busy = true;
    send.disabled = true;
    add('me', text);
    turns.push({ role: 'user', content: text });
    var bubble = add('bot', 'Thinking\u2026');
    var msgs = turns.slice(-MAX_TURNS);
    while (msgs.length && msgs[0].role !== 'user') msgs.shift();
    var job = endpoint ? viaServer(msgs) : viaPreview(msgs, bubble);
    job.then(function (reply) {
      bubble.textContent = reply;
      turns.push({ role: 'assistant', content: reply });
    }).catch(function (e) {
      turns.pop();
      if (bubble.parentNode) bubble.parentNode.removeChild(bubble);
      add('note', problem(e));
    }).then(function () {
      busy = false;
      send.disabled = false;
      log.scrollTop = log.scrollHeight;
      // The Send button is switched off while Hassbot answers, which drops keyboard focus. Put it back in the box.
      if (!panel.hidden && wide && (document.activeElement === document.body || !document.activeElement)) input.focus();
      save();
    });
  }

  if (launch) launch.addEventListener('click', function () { open(); });
  panel.querySelector('.hassbot-close').addEventListener('click', close);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !panel.hidden) close(); });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var t = input.value;
    input.value = '';
    ask(t);
  });

  // Anything on a page can open the chat or ask a question.
  Array.prototype.forEach.call(document.querySelectorAll('[data-hassbot-open]'), function (el) {
    el.addEventListener('click', function () { open(); });
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-hassbot-q]'), function (el) {
    el.addEventListener('click', function () { open(); ask(el.getAttribute('data-hassbot-q') || el.textContent); });
  });
  Array.prototype.forEach.call(document.querySelectorAll('form[data-hassbot-ask]'), function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var box = f.querySelector('input');
      var t = box ? box.value : '';
      if (box) box.value = '';
      open();
      ask(t);
    });
  });

  // Carry the chat from page to page. On a phone it stays closed until tapped.
  var saved = load();
  if (saved && saved.open && wide && turns.length) open(false);
})();
