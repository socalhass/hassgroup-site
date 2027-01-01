/* HASS GROUP site script: menu and contact forms. No trackers, no cookies. */
(function () {
  'use strict';

  // Mobile menu
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) {
        nav.classList.remove('open');
        toggle.setAttribute('aria-expanded', 'false');
        toggle.focus();
      }
    });
  }

  // Home page "what is my home worth" box: carry the address to the full form on the Sell page.
  var KEY = 'hg-address';
  Array.prototype.forEach.call(document.querySelectorAll('form[data-handoff]'), function (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var v = (form.address && form.address.value || '').trim();
      try { if (v) { sessionStorage.setItem(KEY, v); } } catch (err) {}
      window.location.href = form.getAttribute('data-handoff');
    });
  });
  var addr = document.getElementById('v-addr');
  if (addr) {
    try {
      var saved = sessionStorage.getItem(KEY);
      if (saved && !addr.value) { addr.value = saved; sessionStorage.removeItem(KEY); }
    } catch (err) {}
  }

  // Contact forms.
  // Each <form class="form" data-lead> may carry data-endpoint="https://...".
  // With an endpoint: the form posts there and shows a thank-you.
  // Without one: it opens the visitor's email app with the message filled in.
  var TO = 'hassgroupusa@gmail.com';
  var PHONE = '(805) 888-0133';

  function fieldLines(form) {
    var lines = [];
    Array.prototype.forEach.call(form.elements, function (el) {
      if (!el.name || el.name === 'website' || el.type === 'submit') return;
      var v = (el.value || '').trim();
      if (!v) return;
      var label = form.querySelector('label[for="' + el.id + '"]');
      var name = label ? label.firstChild.textContent.trim() : el.name;
      lines.push(name + ': ' + v);
    });
    return lines;
  }

  function status(form, text) {
    var box = form.querySelector('.form-status');
    if (!box) return;
    box.textContent = text;
    box.hidden = false;
    box.setAttribute('tabindex', '-1');
    box.focus();
  }

  Array.prototype.forEach.call(document.querySelectorAll('form[data-lead]'), function (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (form.website && form.website.value) return; // spam trap
      var endpoint = form.getAttribute('data-endpoint');
      var subject = form.getAttribute('data-subject') || 'Website message';
      var lines = fieldLines(form);
      lines.push('Sent from: ' + location.pathname);

      if (endpoint) {
        var btn = form.querySelector('button[type="submit"]');
        if (btn) { btn.disabled = true; }
        var data = new FormData(form);
        data.append('subject', subject);
        data.append('page', location.pathname);
        fetch(endpoint, { method: 'POST', body: data, mode: 'no-cors' })
          .then(function () {
            form.reset();
            status(form, 'Thank you. Andy has your message and will get back to you.');
          })
          .catch(function () {
            status(form, 'That did not go through. Please call or text ' + PHONE + '.');
          })
          .then(function () { if (btn) { btn.disabled = false; } });
        return;
      }

      var href = 'mailto:' + TO + '?subject=' + encodeURIComponent(subject) +
                 '&body=' + encodeURIComponent(lines.join('\n'));
      status(form, 'Your email app is opening with your message ready to send. If nothing opens, call or text ' + PHONE + '.');
      window.location.href = href;
    });
  });
})();
