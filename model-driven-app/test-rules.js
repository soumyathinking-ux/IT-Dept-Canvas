// Runs each business rule's server-compiled client code (the activated rule's clientdata) against a
// mock form and checks the effect, both when the condition is met and when it is not.
// Usage: node test-rules.js            (reads the activated rules from DV_ORG with DV_TOKEN)
//        node test-rules.js rules.json (array of {name, clientdata} saved earlier)
const fs = require('fs');
let byName;

async function loadRules() {
  if (process.argv[2]) return JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const org = (process.env.DV_ORG || '').replace(/\/+$/, '');
  if (!org || !process.env.DV_TOKEN) { console.error('Set DV_ORG and DV_TOKEN, or pass a rules.json file.'); process.exit(2); }
  const filter = "category eq 2 and type eq 2 and statecode eq 1 and (primaryentity eq 'itd_ticket' or primaryentity eq 'itd_itservice' or primaryentity eq 'itd_knowledgearticle')";
  const res = await fetch(`${org}/api/data/v9.2/workflows?$select=name,primaryentity,clientdata&$filter=${encodeURIComponent(filter)}`,
    { headers: { Authorization: `Bearer ${process.env.DV_TOKEN}`, Accept: 'application/json' } });
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${(await res.text()).slice(0, 400)}`);
  return (await res.json()).value;
}

function form(values) {
  const state = {};
  const attrs = {};
  for (const [k, v] of Object.entries(values)) {
    state[k] = { required: 'none', disabled: false, visible: true };
    const ctl = { setDisabled: (d) => (state[k].disabled = d), setVisible: (x) => (state[k].visible = x) };
    attrs[k] = { getValue: () => v, setRequiredLevel: (l) => (state[k].required = l), controls: { forEach: (f) => f(ctl, 0) } };
  }
  const ctx = { getFormContext: () => ({ data: { entity: { attributes: { get: (n) => attrs[n] ?? null } } } }) };
  return { ctx, state };
}

function run(ruleName, values) {
  if (!byName[ruleName]) throw new Error('rule not found or not active');
  const code = /<!\[CDATA\[([\s\S]*)\]\]>/.exec(byName[ruleName].clientdata)[1];
  const fnName = /function (pbl_\w+)/.exec(code)[1];
  const Mscrm = { BusinessRules: { Utility: { isNull: (x) => x == null }, ErrorHandlerFactory: { getHandler: (e) => ({ handleError: () => { throw e; } }) } } };
  const fn = new Function('Mscrm', 'Xrm', `${code}; return ${fnName};`)(Mscrm, undefined);
  const { ctx, state } = form(values);
  fn(ctx);
  return state;
}

const T = { low: 174400000, critical: 174400003, new: 174400000, onhold: 174400002, resolved: 174400003, closed: 174400004, operational: 174400000, outage: 174400003 };
const cases = [
  ['Critical tickets need a description', { itd_priority: T.critical, itd_description: null }, (s) => s.itd_description.required === 'required'],
  ['Critical tickets need a description', { itd_priority: T.low, itd_description: null }, (s) => s.itd_description.required === 'none'],
  ['Resolved tickets need a resolution', { itd_ticketstatus: T.resolved, itd_resolution: null, itd_resolvedon: null }, (s) => s.itd_resolution.required === 'required' && s.itd_resolvedon.required === 'required'],
  ['Resolved tickets need a resolution', { itd_ticketstatus: T.new, itd_resolution: null, itd_resolvedon: null }, (s) => s.itd_resolution.required === 'none' && s.itd_resolvedon.required === 'none'],
  ['Closed tickets are locked', { itd_ticketstatus: T.closed, itd_resolution: null, itd_priority: 1, itd_category: 1, itd_affectedserviceid: null }, (s) => s.itd_resolution.required === 'required' && s.itd_priority.disabled && s.itd_category.disabled && s.itd_affectedserviceid.disabled],
  ['Closed tickets are locked', { itd_ticketstatus: T.resolved, itd_resolution: null, itd_priority: 1, itd_category: 1, itd_affectedserviceid: null }, (s) => !s.itd_priority.disabled && !s.itd_category.disabled && !s.itd_affectedserviceid.disabled],
  ['Show hold reason when on hold', { itd_ticketstatus: T.onhold, itd_holdreason: null }, (s) => s.itd_holdreason.visible && s.itd_holdreason.required === 'required'],
  ['Hide hold reason when not on hold', { itd_ticketstatus: T.new, itd_holdreason: null }, (s) => !s.itd_holdreason.visible && s.itd_holdreason.required === 'none'],
  ['Hide hold reason when not on hold', { itd_ticketstatus: T.onhold, itd_holdreason: null }, (s) => s.itd_holdreason.visible],
  ['Explain any service issue', { itd_servicestate: T.outage, itd_statusmessage: null }, (s) => s.itd_statusmessage.required === 'required'],
  ['Explain any service issue', { itd_servicestate: T.operational, itd_statusmessage: null }, (s) => s.itd_statusmessage.required === 'none'],
  ['Published articles need a summary', { itd_ispublished: true, itd_summary: null, itd_reviewdueon: null }, (s) => s.itd_summary.required === 'required' && s.itd_reviewdueon.required === 'required'],
  ['Published articles need a summary', { itd_ispublished: false, itd_summary: null, itd_reviewdueon: null }, (s) => s.itd_summary.required === 'none' && s.itd_reviewdueon.required === 'none'],
];
(async () => {
  const rules = await loadRules();
  byName = Object.fromEntries(rules.map((r) => [r.name, r]));
  let fail = 0;
  for (const [name, values, check] of cases) {
    let ok;
    try { ok = check(run(name, values)); } catch (e) { ok = false; console.log(`  error (${name}):`, e.message); }
    if (!ok) fail++;
    console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}  given ${JSON.stringify(values)}`);
  }
  console.log(`\n${cases.length - fail}/${cases.length} passed`);
  process.exitCode = fail ? 1 : 0;
})().catch((e) => { console.error(e.message); process.exit(1); });
