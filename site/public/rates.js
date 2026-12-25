// What a savings offer pays. The same rules as watch/offers.py, which the tests compare with this file.
(function (root) {
  function pays(o, balance, months, tasks, fresh) {
    const per = balance / 100 / 12;
    if (o.needs === 'tasks') {
      const top = Math.min(balance, o.cap);
      return ((top * (tasks ? o.banner : o.base) + (balance - top) * o.base) / 1200) * months;
    }
    if (o.needs === 'new' && !fresh) return per * o.after * months;
    if (!o.term) return per * o.banner * months;
    if (months < o.term) return per * o.early * months;
    const full = o.once ? o.term : Math.floor(months / o.term) * o.term;
    let earned = per * (o.banner * full + o.after * (months - full));
    if (o.back && fresh && balance >= o.back_min) earned += Math.min(balance * o.back, o.back_max);
    return earned;
  }
  const api = { pays };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.Rates = api;
})(typeof self === 'object' ? self : this);
