// The stakeholder briefing as an editable PowerPoint, with native charts and speaker notes.
//   node reports/deck.js
const fs = require('fs');
const path = require('path');
const pptxgen = require('pptxgenjs');
const { applyTheme } = require(process.env.APPLY_THEME || '/mnt/skills/public/pptx/scripts/apply_theme.js');

const root = path.join(__dirname, '..');
const F = JSON.parse(fs.readFileSync(path.join(root, 'data/facts.json'), 'utf8'));
const O = JSON.parse(fs.readFileSync(path.join(root, 'data/offers.json'), 'utf8'));
const THEME = { name: 'First to Notice', headFontFace: 'Calibri', bodyFontFace: 'Calibri', colors: { dk1: '14264D', lt1: 'FFFFFF', dk2: '42527A', lt2: 'EEF6FA', accent1: '1D5FBF', accent2: 'A9D8EC', accent3: 'D7301F', accent4: '0E8F7E', accent5: 'C3D3E0', accent6: 'FDE5E1', hlink: '1D5FBF', folHlink: '42527A' } };
const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.author = 'Amrin Barata';
pres.title = 'What 57 changes say about Malaysian money apps';
const C = pres.SchemeColor;
const T = { ink: C.text1, soft: C.text2, paper: C.background1, pale: C.background2, blue: C.accent1, sky: C.accent2, red: C.accent3, teal: C.accent4, rest: C.accent5, blush: C.accent6 };

pres.defineSlideMaster({ title: 'Opening', background: { color: T.sky }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: 0.7, y: 0.75, w: 8.2, h: 2.1, fontSize: 44, bold: true, color: T.ink, align: 'left', valign: 'top', margin: 0 }, text: 'Title' } },
  { placeholder: { options: { name: 'body', type: 'body', x: 0.7, y: 2.95, w: 7.2, h: 0.9, fontSize: 18, color: T.ink, align: 'left', valign: 'top', margin: 0 }, text: 'Subtitle' } },
] });
pres.defineSlideMaster({ title: 'Finding', background: { color: T.paper }, slideNumber: { x: 12.1, y: 6.95, w: 0.55, h: 0.3, fontSize: 11, color: T.soft, align: 'right' }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: 0.7, y: 0.5, w: 11.9, h: 1.15, fontSize: 36, bold: true, color: T.ink, align: 'left', valign: 'top', margin: 0 }, text: 'Title' } },
  { placeholder: { options: { name: 'body', type: 'body', x: 0.7, y: 6.9, w: 11.2, h: 0.35, fontSize: 11, color: T.soft, align: 'left', valign: 'middle', margin: 0 }, text: 'Source' } },
] });

const add = (master, section, title, body, notes) => {
  const s = pres.addSlide({ masterName: master, sectionTitle: section });
  s.addText(title, { placeholder: 'title' });
  s.addText(body, { placeholder: 'body' });
  s.addNotes(notes);
  return s;
};
const say = (s, text, x, y, w, h, o = {}) => s.addText(text, { x, y, w, h, isTextBox: true, margin: 0, fontSize: 16, color: T.ink, valign: 'top', objectName: o.objectName || 'Text', ...o });
const panel = (s, head, text, x, y, w, h) => {
  s.addShape(pres.ShapeType.rect, { x, y, w, h, fill: { color: T.pale }, line: { type: 'none' }, objectName: `${head} panel` });
  say(s, [{ text: head, options: { bold: true, fontSize: 18, breakLine: true } }, { text, options: { fontSize: 16 } }], x + 0.25, y + 0.2, w - 0.5, h - 0.4, { objectName: head });
};
const axis = { catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt', legendFontFace: '+mn-lt', catAxisLabelFontSize: 14, dataLabelFontSize: 14, legendFontSize: 14, catAxisLabelColor: T.ink, valAxisLabelColor: T.soft, dataLabelColor: T.ink, legendColor: T.ink, valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, catAxisLineShow: false };

pres.addSection({ title: 'The point' });
const one = add('Opening', 'The point', 'What 57 changes say about Malaysian money apps', 'A 12-minute briefing for people who work with wallets, digital banks and loyalty partners. December 2026.',
  'One sentence to open: the numbers on the banners hardly move, but the terms behind them move all the time. I compared public pages of seven platforms over three years. Today: what moved, what it costs, and what to do in January.');
one.addShape(pres.ShapeType.rect, { x: 0.7, y: 4.15, w: 5.7, h: 2.45, fill: { color: T.paper }, line: { type: 'none' }, objectName: 'June page' });
one.addShape(pres.ShapeType.rect, { x: 6.9, y: 4.15, w: 5.7, h: 2.45, fill: { color: T.paper }, line: { type: 'none' }, objectName: 'August page' });
for (const [x, when, base, bonus, hot] of [[0.7, '13 June', '3.00%', '1.00%', false], [6.9, '10 August', '2.05%', '1.95%', true]]) {
  say(one, `Ryt Bank savings page, ${when}`, x + 0.3, 4.35, 5.1, 0.3, { fontSize: 14, color: T.soft, objectName: `Date ${when}` });
  say(one, 'Up to 4% a year', x + 0.3, 4.7, 5.1, 0.55, { fontSize: 28, bold: true, objectName: `Headline ${when}` });
  [['Basic rate, for everyone', base], ['Bonus, with monthly tasks', bonus]].forEach(([k, v], i) => {
    say(one, k, x + 0.3, 5.45 + i * 0.5, 3.4, 0.35, { objectName: `${k} ${when}` });
    if (hot) one.addShape(pres.ShapeType.roundRect, { x: x + 4.02, y: 5.4 + i * 0.5, w: 1.05, h: 0.42, rectRadius: 0.2, fill: { type: 'none' }, line: { color: T.red, width: 2 }, objectName: `Mark ${i + 1}` });
    say(one, v, x + 4.02, 5.44 + i * 0.5, 1.05, 0.35, { bold: true, align: 'center', objectName: `${v} ${when}` });
  });
}

pres.addSection({ title: 'Findings' });
const two = add('Finding', 'Findings', 'The 4% stayed. What people earn did not', 'Interest on RM30,000 for a year, Ryt Bank. Pages of 13 June and 10 August 2026. New rates from 18 June 2026.',
  `The banner said 4% before and after. A customer who skips the monthly tasks went from RM${F.ryt.lazy_before} to RM${F.ryt.lazy_after} a year. With the tasks it is RM${F.ryt.busy_before} to RM${F.ryt.busy_after}, because only the first RM20,000 gets the bonus. Of 16 changes of terms in the log, 10 favour the platform and 6 favour the customer. So: never quote a headline rate without its condition.`);
two.addChart(pres.charts.BAR, [{ name: 'Before', labels: ['Skips the tasks', 'Does the tasks'], values: [F.ryt.lazy_before, F.ryt.busy_before] }, { name: 'After', labels: ['Skips the tasks', 'Does the tasks'], values: [F.ryt.lazy_after, F.ryt.busy_after] }],
  { x: 0.6, y: 1.75, w: 7.2, h: 4.95, barDir: 'col', barGapWidthPct: 55, chartColors: [T.rest, T.blue], showValue: true, dataLabelFormatCode: '"RM"#,##0', showLegend: true, legendPos: 't', altText: 'Interest before and after the change', ...axis });
panel(two, 'A third less', `RM${F.ryt.lazy_before - F.ryt.lazy_after} a year is gone for someone who only parks money there.`, 8.3, 1.95, 4.3, 1.75);
panel(two, 'Not a single case', `${F.terms_side.platform} of the ${F.by_dim.Terms} changes of terms in the log favour the platform.`, 8.3, 4.0, 4.3, 1.75);

const real = O.year;
const three = add('Finding', 'Findings', 'Over a year, the 6% banner comes joint fifth', 'RM30,000 of new money for 12 months, all tasks done, simple interest. Offers read on 25 December 2026. Not financial advice.',
  'The 6% is real, but it lasts three months and is for new money only. Over a year it pays the same as a plain 3%. The fixed deposit at 4% wins because of 1% back, until 31 December. I assume 2% for Boost Bank after month three, because the page names no later rate. The Excel file has the same sum with your own balance.');
three.addChart(pres.charts.BAR, [{ name: 'Banner', labels: real.map((o) => o.name), values: real.map((o) => o.banner) }, { name: 'Real rate for the year', labels: real.map((o) => o.name), values: real.map((o) => o.real) }],
  { x: 0.6, y: 1.65, w: 8.1, h: 5.1, barDir: 'bar', barGapWidthPct: 45, catAxisOrientation: 'maxMin', chartColors: [T.rest, T.blue], showValue: true, dataLabelFormatCode: '0.0"%"', showLegend: true, legendPos: 't', altText: 'Banner and real rate of seven savings offers', ...axis });
panel(three, 'Say it in ringgit', 'RM1,500 against RM900 is easier to judge than 4% against 6%.', 9.0, 1.95, 3.6, 2.0);
panel(three, 'Date to watch', 'On 28 February both the 6% and the 3% of AEON Bank end.', 9.0, 4.25, 3.6, 1.75);

const halves = Object.keys(F.gx_goals).filter((h) => h >= '2024');
const sum = (h, goals) => goals.reduce((a, g) => a + (F.gx_goals[h][g] || 0), 0);
const all = (h) => Object.values(F.gx_goals[h]).reduce((a, b) => a + b, 0);
const four = add('Finding', 'Findings', 'GXBank paid people to save. Now it pays them to borrow', 'GXBank campaigns by the half-year in which they start. Read from 57 log entries and 137 campaigns.',
  'Each column is the number of new campaigns in a half-year. In the first half of 2024 none was about loans. In the last six months it was six of thirteen. The front page moved the same way in April 2025, and the loan is now sold inside a rival wallet too. For a partner this matters: ask which habit the campaign must create before you offer a reward.');
four.addChart(pres.charts.BAR, [['Borrowing', ['Borrow']], ['Saving', ['Save', 'Invest']]].map(([n, g]) => ({ name: n, labels: halves, values: halves.map((h) => sum(h, g)) })).concat([{ name: 'Everything else', labels: halves, values: halves.map((h) => all(h) - sum(h, ['Borrow', 'Save', 'Invest'])) }]),
  { x: 0.6, y: 1.75, w: 8.1, h: 4.95, barDir: 'col', barGrouping: 'stacked', barGapWidthPct: 45, chartColors: [T.blue, T.teal, T.rest], showLegend: true, legendPos: 't', altText: 'GXBank campaigns by goal', ...axis, valAxisHidden: false, valAxisLabelFontSize: 14, valAxisMajorUnit: 3, valAxisLineShow: false, valGridLine: { color: 'DBE6EF', size: 0.75 } });
panel(four, 'None of 6, then 6 of 13', 'Campaigns about loans, first half of 2024 against the last six months.', 9.0, 1.95, 3.6, 2.0);
panel(four, 'The first screen agreed', 'The front page began to open with credit in April 2025.', 9.0, 4.25, 3.6, 1.75);

const five = add('Finding', 'Findings', 'Rewards now pay for a first use, not for a sign-up', 'Referral and sign-up pages of Ryt Bank, Setel and AEON Bank, 2025 and 2026.',
  'Three platforms made the same move within a year. Ryt Bank asks for a RM10 transfer by its AI assistant. Setel asks for RM20 of fuel. AEON Bank cut the reward and then took the amount off the page. If we design a referral, the reward should buy the habit we want.');
const cell = (text, o = {}) => ({ text, options: { fontSize: 16, color: T.ink, valign: 'middle', margin: [0.08, 0.15, 0.08, 0], border: [{ type: 'none' }, { type: 'none' }, { type: 'solid', pt: 1, color: T.rest }, { type: 'none' }], ...o } });
five.addTable([
  ['Platform', 'Reward before', 'Reward after', 'What it buys'].map((x) => cell(x, { bold: true, color: T.soft, fontSize: 14 })),
  ['Ryt Bank', 'Up to RM99 when a friend joins', 'Up to RM50, after a transfer by the AI assistant', 'First use of the main feature'],
  ['Setel', 'RM8 when you sign up', 'RM5 after RM20 of fuel', 'First visit to the pump'],
  ['AEON Bank', '1,800 points, worth RM9', 'RM5 in cash, and later no amount on the page', 'Freedom to change it'],
].map((r, i) => (i ? r.map((x, j) => cell(x, { bold: j === 0, ...(j === 2 ? { fill: { color: T.blush }, margin: [0.08, 0.15, 0.08, 0.12] } : {}) })) : r)), { x: 0.7, y: 1.85, w: 11.9, colW: [1.9, 3.3, 3.9, 2.8], rowH: [0.4, 0.95, 0.95, 0.95], objectName: 'Referral table' });
panel(five, 'Use it this way', 'Write the habit first, then the reward. If the habit is not in the terms, the reward buys only a download.', 0.7, 5.35, 11.9, 1.2);

const V = F.vendor_now;
const six = add('Finding', 'Findings', 'Seven of eleven vendors say agent. Ask what it does', 'Front pages in Common Crawl, September 2023 and the latest copy. Ads: Google Ads Transparency Center, 90 days to 25 December 2026.',
  'These are the companies that sell loyalty, referral and notification tools. In September 2023 none said AI agent. Now seven of eleven do. So the word does not separate them. The three questions on the right do. Braze shows about 900 Google ads in 90 days, Antavo none. Talon.One climbed the most in website popularity, with 86 ads.');
six.addChart(pres.charts.BAR, [{ name: 'September 2023', labels: ['Say AI agent', 'Mention RCS', 'Mention WhatsApp'], values: [0, 0, 5] }, { name: 'Latest copy', labels: ['Say AI agent', 'Mention RCS', 'Mention WhatsApp'], values: [V.agent, V.rcs, V.whatsapp] }],
  { x: 0.6, y: 1.75, w: 6.4, h: 4.95, barDir: 'col', barGapWidthPct: 55, chartColors: [T.rest, T.blue], showValue: true, dataLabelFormatCode: '0', showLegend: true, legendPos: 't', altText: 'Front pages that use each word, out of 11', ...axis });
[['Which task does it finish alone?', 'Ask for a run without a person in the room.'], ['Who uses it in Southeast Asia?', 'Ask for a customer that you can call.'], ['What is in the price?', 'Agents are often charged by use.']].forEach(([h, p], i) => panel(six, h, p, 7.5, 1.85 + i * 1.62, 5.1, 1.35));

pres.addSection({ title: 'Next' });
const seven = add('Finding', 'Next', 'Three decisions for January', 'Dates come from the published terms of each offer.',
  'I would like a yes or a no on each of these today. First: rates only in ringgit, with the condition. Second: one owner for the calendar of end dates. Third: a fallback for a wallet that stops, because Boost was out for ten days. The tracker, the weekly digest and the dashboard are ready to use.');
[['Quote offers in ringgit, with the condition', 'Marketing. From the next post.', 'Start with the savings table of 25 December.'], ['Give the end-date calendar one owner', 'Partnerships. Before 5 January.', '20 offers end on 31 December. GXBank has extended 32 times and shortened twice.'], ['Prepare for a wallet that stops', 'Support and product. Before 9 January.', 'Boost was suspended on 15 December and began to return on 25 December.']].forEach(([h, w, p], i) => {
  const x = 0.7 + i * 4.07;
  seven.addShape(pres.ShapeType.rect, { x, y: 1.9, w: 3.76, h: 4.4, fill: { color: i === 0 ? T.sky : T.pale }, line: { type: 'none' }, objectName: `Decision ${i + 1}` });
  say(seven, h, x + 0.3, 2.15, 3.2, 1.35, { fontSize: 24, bold: true, objectName: `Decision ${i + 1} title` });
  say(seven, w, x + 0.3, 3.65, 3.2, 0.7, { bold: true, objectName: `Decision ${i + 1} owner` });
  say(seven, p, x + 0.3, 4.5, 3.2, 1.6, { objectName: `Decision ${i + 1} reason` });
});
const eight = add('Finding', 'Next', 'How the evidence was collected', 'Independent work from public pages. Not linked to the companies named here. Not financial advice.',
  'Keep this slide for questions. The main limits: the archive passes by about once a month, so a change can be older than the day it was seen, and the ad counts are for Google only.');
[[F.archived_pages.toLocaleString('en'), 'archived pages, from 36 crawls of the public web'], [String(F.release_notes), 'app release notes, the last 25 of eleven apps'], [String(F.campaigns), 'campaigns, with dates from the terms where possible']].forEach(([n, p], i) => {
  say(eight, n, 0.7 + i * 4.07, 1.8, 3.7, 0.95, { fontSize: 54, bold: true, objectName: `Number ${i + 1}` });
  say(eight, p, 0.7 + i * 4.07, 2.8, 3.4, 0.8, { objectName: `Label ${i + 1}` });
});
panel(eight, 'What is not in it', 'Nothing behind a login, no personal data, and no page that a site asks robots to leave alone. The terms of the 6% offer could not be opened, so its limits are unknown.', 0.7, 4.1, 5.8, 2.3);
panel(eight, 'How sure it is', 'Each entry in the log needs two dated copies: the last with the old text and the first with the new. The Boost suspension comes from press reports.', 6.8, 4.1, 5.8, 2.3);

(async () => {
  const out = path.join(root, 'site/public/files/stakeholder-briefing.pptx');
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log('stakeholder-briefing.pptx, 8 slides');
})();
