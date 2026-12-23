export const meta = {
  name: 'fidget-toys',
  description: 'Design, animate and red-team printable fidget toys, one designer and one fresh reviewer each',
  phases: [
    { title: 'Design', detail: 'one designer per toy: optimise, model, film, measure' },
    { title: 'Red team', detail: 'a fresh engineer tries to break each toy, then repairs it' },
  ],
}
const ROOT = '/home/user/apperaxxing/fidgets'
const DESIGN = { type: 'object', additionalProperties: false, required: ['id', 'gates_pass', 'summary', 'key_number', 'open_issues'], properties: {
  id: { type: 'integer' }, gates_pass: { type: 'boolean', description: 'fk check ended with ALL GATES PASS on the final files' },
  summary: { type: 'string', description: 'what the toy is and how it works, 2 or 3 sentences' }, key_number: { type: 'string', description: 'the optimum in one line, with what it beat' },
  open_issues: { type: 'array', items: { type: 'string' }, description: 'anything not finished, uncertain or weak, honestly' }, kit_problems: { type: 'array', items: { type: 'string' }, description: 'bugs or gaps in the tools or brief that cost you time' } } }
const REVIEW = { type: 'object', additionalProperties: false, required: ['id', 'gates_pass', 'faults', 'remaining', 'scores', 'verdict'], properties: {
  id: { type: 'integer' }, gates_pass: { type: 'boolean' }, verdict: { type: 'string', enum: ['ship', 'rework'], description: 'rework only if a serious fault remains that you could not repair' },
  faults: { type: 'array', items: { type: 'object', additionalProperties: false, required: ['fault', 'evidence', 'fixed'], properties: { fault: { type: 'string' }, evidence: { type: 'string', description: 'the measurement or calculation' }, fixed: { type: 'boolean' } } } },
  remaining: { type: 'array', items: { type: 'string' }, description: 'what is still weak or unproven after your repairs' },
  scores: { type: 'object', additionalProperties: false, required: ['works', 'prints', 'feel', 'look', 'film', 'optimum', 'eyes_free'], properties: Object.fromEntries(['works', 'prints', 'feel', 'look', 'film', 'optimum', 'eyes_free'].map(k => [k, { type: 'integer', minimum: 0, maximum: 10 }])) },
  safety: { type: 'string', description: 'likeliest way it could hurt someone, and what the design does about it' }, kit_problems: { type: 'array', items: { type: 'string' } } } }

const designer = t => `You are designing toy ${t.id} of 50, "${t.name}", in ${ROOT}/toys/${t.dir}/ (create it).
First read ${ROOT}/kit/BRIEF.md completely and follow it. It holds the rules, tools, file formats and order of work.
${t.stage === 'started' ? 'The folder already holds unfinished work by a designer who was cut off. Read it, keep what is good and carry on from there.' : ''}

Your toy:
- Mechanism (yours alone): ${t.mechanism}
- Gesture: ${t.gesture}
- Idea: ${t.brief}
- Optimise: ${t.objective}
- Palette, use only these: ${t.palette.join(', ')}
- Hands: ${t.hands}. Family: ${t.family}. id ${t.id}, slug ${t.slug}.

The idea is a starting point: keep the mechanism and the gesture, but improve everything else wherever your engineering or your eye says so.
Take the time it needs. You're done when the mechanism truly works as geometry, it can really be printed and put together, the film shows it working truthfully,
the look would earn a place in a design shop, and "fk check" ends with ALL GATES PASS on the final files.
Your final answer is data for a pipeline, not a message to a person. Report honestly: an open issue you name gets fixed, one you hide ships.`

const reviewer = (t, d) => `You are a product safety and mechanisms engineer with fresh eyes. Somebody is about to print, assemble and use toy ${t.id} of 50, "${t.name}" (${t.mechanism}), exactly as drawn in ${ROOT}/toys/${t.dir}/.
Your job is to find out why it will disappoint or fail, prove it by measurement, and then repair it yourself. Assume there are at least three real faults.

First read ${ROOT}/kit/BRIEF.md completely: its rules, tools and file formats bind you too, and you may change any file in this toy's folder and nothing outside it. Then read all the toy's files, and look at out/sheet.png and at your own section pictures (fk build TOY --section ...).
The brief for this toy was: ${t.brief} Gesture: ${t.gesture}. Optimise: ${t.objective}. Palette: ${t.palette.join(', ')}.
${d ? `The designer reported (claims, not facts): gates pass ${d.gates_pass}; ${d.key_number}; open issues: ${JSON.stringify(d.open_issues)}` : 'No report from the designer reached you. Read NOTES.md, and finish anything that is unfinished.'}

Attack it in this order, with numbers of your own:
1. Does it WORK? Do the parts engage by the amounts that the feel needs (tooth overlap, detent depth, pin in slot through the full travel)? Forces in the comfortable range? Does anything jam at the tight printer (+0.1 mm on every surface) or skip or fall out at the loose one (-0.05 mm)?
2. Can it be PUT TOGETHER? Trace every part's real path in. A captured part needs a real way in: measure each lip and the strain as it snaps. If it prints assembled, are all gaps at least 0.35 mm, with no fused first layer and no drooping bridge that welds it shut?
3. Does it HOLD? Re-derive every flexure's strain. For the one flexure or snap that matters most, write and run a stress test (cad --help tests) or a simulated fit (cad --help fits) if it takes only a few minutes. Every entry under contacts, holds, supports_ok, loop_note must be true and necessary; delete the rest.
4. Is the FILM true? Check contacts at several moments with --pose or section pictures: the pawl on the tooth, the fingertip on the part it pushes, the leaf on the bump. Is it seamless, well paced, and clear what the toy does? Does anything pass through anything?
5. Is it OPTIMAL? Re-run optimize.py. Is the objective what makes this toy feel good, are the equations right, is the baseline fair, are the constraints the true ones, is the winner on the edge of the search range? Fix the model and the CAD if not.
6. Is it KIND? Small parts, pinch gaps, sharp edges, likely misuse, a shape that could read as a weapon or as obscene. Rounding where the hand goes.
7. Is it GOOD? Works by touch alone, quiet, endless, comfortable in the hand, distinct from its neighbours. Would a design shop stock it, or does it look like a first draft: plain cylinders, unrounded slabs, colours muddled, mechanism hidden? If so, raise it.
8. Is the LABEL true? Every number and claim in toy.json, in plain British English with no hype and no medical or safety promises.

Then repair everything you found, the most serious first, re-run the optimiser, the full film, the sheet, the print files and the gates, and look at the result again. Don't stop at listing faults.
Save your final answer as review.json in the toy's folder too (the same keys as you return).
Score the toy as it is after your repairs, strictly: 7 is good, 9 is as good as the best on sale. Your final answer is data for a pipeline, not a message to a person.`

const toys = [/*TOYS*/], lanes = (args && args.lanes) || 6, queue = [...toys], done = []; let halted = false
log(`${toys.length} toys: ${toys.map(t => t.name).join(', ')}`)
const one = async t => {
  const tag = String(t.id).padStart(2, '0') + ' ' + t.name; let d = null
  if (t.stage !== 'designed' && t.stage !== 'rework') {
    d = await agent(designer(t), { label: 'design:' + tag, phase: 'Design', schema: DESIGN })
    if (!d) { halted = true; return { id: t.id, name: t.name, error: 'designer was cut off' } }
  }
  const r = await agent(reviewer(t, d), { label: 'review:' + tag, phase: 'Red team', schema: REVIEW })
  if (!r) { halted = true; return { id: t.id, name: t.name, design: d, error: 'reviewer was cut off' } }
  log(`${t.name}: ${r.verdict}, gates ${r.gates_pass ? 'pass' : 'FAIL'}, ${r.faults.length} faults found, scores ${Object.values(r.scores).join(' ')}`)
  return { id: t.id, name: t.name, design: d, review: r }
}
await parallel(Array.from({ length: Math.min(lanes, toys.length) }, () => async () => { while (queue.length && !halted) { const t = queue.shift(); let r; try { r = await one(t) } catch (e) { halted = true; r = { id: t.id, name: t.name, error: String(e && e.message) } } done.push(r) } }))
if (queue.length) log(`Not started: ${queue.map(t => t.name).join(', ')}`)
return { done, not_started: queue.map(t => t.id) }
