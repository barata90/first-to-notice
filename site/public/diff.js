// Compare two texts word by word, and pull out the numbers and dates that changed.
(function (root) {
  const words = (s) => s.match(/\S+/g) || [];
  const plain = (w) => w.replace(/^[("'“‘]+|[)"'”’.,;:!?]+$/g, '');
  const isNumber = (w) => /\d/.test(w);

  /** Longest common subsequence, after the equal start and end are cut off. */
  function compare(oldText, newText) {
    const a = words(oldText), b = words(newText);
    let s = 0;
    while (s < a.length && s < b.length && a[s] === b[s]) s++;
    let e = 0;
    while (e < a.length - s && e < b.length - s && a[a.length - 1 - e] === b[b.length - 1 - e]) e++;
    const x = a.slice(s, a.length - e), y = b.slice(s, b.length - e);
    const n = x.length, m = y.length;
    if (n * m > 16e6) return null;
    const w = m + 1, t = new Uint16Array((n + 1) * w);
    for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) t[i * w + j] = x[i] === y[j] ? t[(i + 1) * w + j + 1] + 1 : Math.max(t[(i + 1) * w + j], t[i * w + j + 1]);
    const out = [];
    const push = (kind, word) => { const last = out[out.length - 1]; if (last && last.kind === kind) last.words.push(word); else out.push({ kind, words: [word] }); };
    a.slice(0, s).forEach((v) => push('same', v));
    let i = 0, j = 0;
    while (i < n || j < m) {
      if (i < n && j < m && x[i] === y[j]) { push('same', x[i]); i++; j++; }
      else if (i < n && (j >= m || t[(i + 1) * w + j] >= t[i * w + j + 1])) push('old', x[i++]);
      else push('new', y[j++]);
    }
    a.slice(a.length - e).forEach((v) => push('same', v));
    return tidy(out);
  }

  /** Put the old words before the new ones, and close gaps of one short word between two changes. */
  function tidy(parts) {
    const out = [];
    let gone = [], came = [];
    const flush = () => { if (gone.length) out.push({ kind: 'old', words: gone }); if (came.length) out.push({ kind: 'new', words: came }); gone = []; came = []; };
    parts.forEach((p, k) => {
      if (p.kind === 'old') gone.push(...p.words);
      else if (p.kind === 'new') came.push(...p.words);
      else if (p.words.length === 1 && !isNumber(p.words[0]) && k && k < parts.length - 1 && (gone.length || came.length) && gone.length && came.length) { gone.push(p.words[0]); came.push(p.words[0]); }
      else { flush(); out.push(p); }
    });
    flush();
    return out;
  }

  /** Pairs of old and new text around each change that holds a number, with a few words before it. */
  function numbers(parts) {
    const list = [];
    parts.forEach((p, i) => {
      if (p.kind === 'same') return;
      if (p.kind === 'new' && i && parts[i - 1].kind === 'old') return;
      const next = p.kind === 'old' && parts[i + 1] && parts[i + 1].kind === 'new' ? parts[i + 1] : null;
      const was = p.kind === 'old' ? p.words : [], now = p.kind === 'new' ? p.words : next ? next.words : [];
      if (![...was, ...now].some(isNumber)) return;
      const before = parts[i - 1] ? parts[i - 1].words.slice(-4).join(' ') : '';
      list.push({ before, was: was.map(plain).join(' '), now: now.map(plain).join(' ') });
    });
    return list;
  }
  const api = { compare, numbers };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.Diff = api;
})(typeof self === 'object' ? self : this);
