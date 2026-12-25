(() => {
  document.documentElement.classList.add('js');
  const $ = (q, el = document) => el.querySelector(q);
  const $$ = (q, el = document) => [...el.querySelectorAll(q)];
  const make = (tag, text, cls) => { const n = document.createElement(tag); if (text != null) n.textContent = text; if (cls) n.className = cls; return n; };
  const load = (src) => new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = no; document.head.append(s); });
  const data = $('#data') ? JSON.parse($('#data').textContent) : null;

  const menu = $('.menu'), nav = $('#nav');
  menu.addEventListener('click', () => menu.setAttribute('aria-expanded', String(nav.classList.toggle('open'))));

  // Home: find what changed.
  const lines = $$('.line');
  if (lines.length) {
    const total = lines.filter((l) => l.dataset.changed === '1').length;
    let found = 0;
    const mark = (l) => {
      if (l.classList.contains('found')) return;
      l.classList.add('found');
      l.setAttribute('aria-pressed', 'true');
      const before = make('del', l.dataset.was);
      before.style.marginRight = '.9em';
      $('b', l).prepend(before);
      found++;
      $('#score').textContent = found < total ? `Found ${found} of ${total}` : `All ${total} found`;
      if (found === total) { $('#payoff').hidden = false; $('#show').hidden = true; }
    };
    lines.forEach((l) => l.addEventListener('click', () => {
      if (l.dataset.changed === '1') return mark(l);
      l.classList.remove('same');
      void l.offsetWidth;
      l.classList.add('same');
      $('#score').textContent = `That one is the same. Found ${found} of ${total}`;
      setTimeout(() => l.classList.remove('same'), 1400);
    }));
    $('#show').addEventListener('click', () => lines.filter((l) => l.dataset.changed === '1').forEach((l, i) => setTimeout(() => mark(l), i * 260)));
  }

  // Changes: filters that live in the address, so a view can be shared.
  const form = $('#filters');
  if (form) {
    const items = $$('#log > li').map((el) => ({ el, text: el.textContent.toLowerCase() }));
    const fields = ['who', 'kind', 'side', 'impact', 'q'];
    const apply = (write) => {
      const v = Object.fromEntries(fields.map((f) => [f, form.elements[f].value.trim()]));
      let n = 0;
      items.forEach(({ el, text }) => {
        const ok = (!v.who || el.dataset.who === v.who) && (!v.kind || el.dataset.kind === v.kind) && (!v.side || el.dataset.side === v.side) && (!v.impact || +el.dataset.impact >= +v.impact) && v.q.toLowerCase().split(/\s+/).every((w) => text.includes(w));
        el.hidden = !ok;
        n += ok;
      });
      $('#count').textContent = `${n} ${n === 1 ? 'change' : 'changes'}`;
      $('#none').hidden = n > 0;
      if (write) {
        const q = new URLSearchParams(Object.entries(v).filter(([, x]) => x));
        history.replaceState(null, '', location.pathname + (q.size ? `?${q}` : ''));
      }
    };
    const start = new URLSearchParams(location.search);
    fields.forEach((f) => { if (start.has(f)) form.elements[f].value = start.get(f); });
    form.addEventListener('input', () => apply(true));
    form.addEventListener('submit', (e) => e.preventDefault());
    $('#clear').addEventListener('click', () => { form.reset(); apply(true); });
    apply(false);
  }

  // Changes: compare two texts.
  if ($('#compare')) {
    const a = $('#a'), b = $('#b'), out = $('#result');
    const example = [
      'Reward programme. Members earn 2 points for every RM1 spent at partner shops. Points expire after 24 months. A member can redeem from 500 points. The offer ends on 31 December 2026. Free delivery on orders above RM40.',
      'Reward programme. Members earn 1 point for every RM1 spent at selected partner shops. Points expire after 12 months. A member can redeem from 500 points. The offer ends on 31 March 2027. Free delivery on orders above RM60.',
    ];
    const run = async () => {
      if (!window.Diff) await load('/diff.js');
      out.hidden = false;
      out.replaceChildren();
      if (!a.value.trim() || !b.value.trim()) return out.append(make('p', 'Paste a text on both sides, or use the example.'));
      const parts = Diff.compare(a.value, b.value);
      if (!parts) return out.append(make('p', 'These texts are too long to compare here. Try one section at a time, up to about 4,000 words.'));
      const nums = Diff.numbers(parts), changed = parts.some((p) => p.kind !== 'same');
      if (!changed) return out.append(make('p', 'The two texts are the same, word for word.', 'big'));
      out.append(make('h3', nums.length ? `${nums.length} ${nums.length === 1 ? 'change' : 'changes'} with a number or a date` : 'No number changed, only words'));
      if (nums.length) {
        const ul = make('ul');
        nums.forEach((n) => { const li = make('li'); li.append(make('span', `… ${n.before}`)); if (n.was) li.append(make('del', n.was)); if (n.now) li.append(make('ins', n.now)); ul.append(li); });
        out.append(ul);
      }
      const p = make('p', null, 'text-out');
      parts.forEach((x) => p.append(x.kind === 'same' ? document.createTextNode(x.words.join(' ')) : make(x.kind === 'old' ? 'del' : 'ins', x.words.join(' ')), ' '));
      out.append(p);
    };
    $('#run').addEventListener('click', run);
    $('#sample').addEventListener('click', () => { [a.value, b.value] = example; run(); });
  }

  // Campaigns: what a banner pays.
  const rates = $('#rates');
  if (rates) load('/rates.js').then(() => {
    const list = $('#rate-list'), rm = (v) => `RM${Math.round(v).toLocaleString('en')}`;
    const nodes = data.offers.map((o) => {
      const li = make('li'), wrap = make('div', null, 'bar-wrap'), bar = make('div', null, 'bar-line'), sum = make('strong');
      wrap.append(bar);
      li.append(make('b', o.name), wrap, sum, make('small', `Banner ${o.banner.toFixed(2)}%. ${o.rule}`));
      return { o, li, bar, sum };
    });
    const loudest = data.offers.reduce((x, y) => (y.banner > x.banner ? y : x));
    const draw = () => {
      const money = +$('#money').value, months = +rates.elements.months.value;
      $('#money-out').textContent = rm(money);
      nodes.forEach((n) => { n.v = Rates.pays(n.o, money, months, $('#tasks').checked, $('#fresh').checked); });
      const order = [...nodes].sort((x, y) => y.v - x.v), top = order[0].v || 1;
      order.forEach((n) => { n.bar.style.width = `${(100 * n.v) / top}%`; n.sum.textContent = rm(n.v); n.li.classList.toggle('top-banner', n.o === loudest); list.append(n.li); });
      const mine = nodes.find((n) => n.o === loudest), place = order.filter((n) => Math.round(n.v) > Math.round(mine.v)).length + 1;
      $('#rate-line').textContent = place === 1 ? `Here the ${loudest.banner}% banner wins: ${rm(mine.v)} in ${months} months.` : `${order[0].o.name} pays the most, ${rm(top)}. The ${loudest.banner}% banner comes in place ${place} with ${rm(mine.v)}.`;
    };
    rates.addEventListener('input', draw);
    rates.addEventListener('submit', (e) => e.preventDefault());
    draw();
  });

  // Partners: one filter.
  const sells = $('#sells');
  if (sells) sells.addEventListener('input', () => $$('.profiles > li').forEach((li) => { li.hidden = sells.elements.sells.value && li.dataset.sells !== sells.elements.sells.value; }));

  // Library: search and kinds.
  const find = $('#find');
  if (find) {
    const items = $$('#notes > li').map((el) => ({ el, title: $('h3', el).textContent.toLowerCase(), text: el.textContent.toLowerCase(), place: 0 }));
    const box = $('#notes');
    items.forEach((x, i) => { x.place = i; });
    const apply = () => {
      const q = $('#q').value.toLowerCase().split(/\s+/).filter((w) => w.length > 1 && !['how', 'to', 'the', 'an', 'is', 'of'].includes(w)), tag = find.elements.tag.value;
      const score = (x) => (tag && x.el.dataset.tag !== tag ? 0 : q.length ? (q.every((w) => x.text.includes(w)) ? 1 + 4 * q.filter((w) => x.title.includes(w)).length : 0) : 1);
      let n = 0;
      items.map((x) => ({ x, s: score(x) })).sort((a, b) => b.s - a.s || a.x.place - b.x.place).forEach(({ x, s }) => { x.el.hidden = !s; n += s > 0; box.append(x.el); });
      $('#count').textContent = `${n} ${n === 1 ? 'note' : 'notes'}`;
      $('#none').hidden = n > 0;
    };
    find.addEventListener('input', apply);
    find.addEventListener('submit', (e) => e.preventDefault());
  }
})();
