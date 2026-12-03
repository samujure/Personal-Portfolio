/* The shelf's "recommend one" form. Recommendations stay in the visitor's own browser for now:
   nothing is sent anywhere until there is a backend that lets Vamsi approve them first. */
(() => {
  const KEY = 'vamsi-recs';
  const form = document.getElementById('rec');
  const pile = document.getElementById('pile');
  if (!form || !pile) return;

  let recs = [];
  try { recs = JSON.parse(localStorage.getItem(KEY) || '[]') || []; } catch (e) { recs = []; }

  const show = () => {
    pile.textContent = '';
    recs.slice().reverse().forEach(r => {
      const li = document.createElement('li');
      const b = document.createElement('b');
      b.textContent = r.title;
      li.append(b, document.createTextNode((r.why ? '. ' + r.why : '') + ' (from ' + (r.who || 'someone with taste') + ')'));
      pile.append(li);
    });
  };

  form.addEventListener('submit', e => {
    e.preventDefault();
    const v = id => document.getElementById(id).value.trim();
    const title = v('rec-title');
    if (!title) return;
    recs.push({ title, why: v('rec-why'), who: v('rec-who') });
    recs = recs.slice(-10);
    try { localStorage.setItem(KEY, JSON.stringify(recs)); } catch (err) { /* private mode: keep it in memory */ }
    form.reset();
    show();
  });

  show();
})();
