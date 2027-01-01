// Donors per disease in the NIH NeuroBioBank's public inventory (neurobiobank.nih.gov/subjects), each donor once per disease.
//   node brain_studies/fetch_nih_donors.js      rewrites "donors" and "pulled" in nih_donors.json; the diagnosis labels there are the query
const {chromium} = require('playwright'), fs = require('fs'), F = __dirname + '/nih_donors.json', J = JSON.parse(fs.readFileSync(F));
(async () => {
  const b = await chromium.launch({proxy: process.env.HTTPS_PROXY ? {server: process.env.HTTPS_PROXY} : undefined}), p = await b.newPage(); let post;
  p.on('request', r => { if (r.method() === 'POST' && r.url().endsWith('/subjects/')) post = {h: r.headers(), d: r.postData()}; });
  await p.goto('https://neurobiobank.nih.gov/subjects', {timeout: 60000}); for (let i = 0; i < 40 && !post; i++) await p.waitForTimeout(500);
  const pr = new URLSearchParams(post.d), base = pr.get('search_object');
  const ask = async rules => { const so = JSON.parse(base); so.query = {condition: 'AND', rules}; pr.set('search_object', JSON.stringify(so));
    return p.evaluate(async ([d, h]) => (await (await fetch('/subjects/', {method: 'POST', headers: h, body: d})).json()).total_hits,
      [pr.toString(), {'content-type': post.h['content-type'], 'x-csrftoken': post.h['x-csrftoken'] || '', 'x-requested-with': 'XMLHttpRequest'}]); };
  J.total = await ask([]);
  for (const q of Object.values(J.diseases)) { q.donors = await ask([{condition: 'OR', rules: q.labels.map(v => ({id: q.field, field: q.field, type: 'string', input: 'select', operator: 'equal', value: v}))}]); await p.waitForTimeout(700); }
  J.pulled = new Date().toISOString().slice(0, 10); fs.writeFileSync(F, JSON.stringify(J, null, 1)); await b.close();
  console.log(J.total, Object.entries(J.diseases).map(([k, v]) => k + ' ' + v.donors).join(', '));
})();
