// CCAO-F: dates, weights of the mixed review, and texts that only this exam needs
(() => {
const FOURD=[['Delegation','Decide whether and how to use AI','Know the goal, know what the tool can do, divide the work','Share it out, Pick it'],['Description','Say clearly what you need','Product: the result. Process: the approach. Performance: the behaviour','Ask it, Place it'],['Discernment','Judge what comes back','The result, the reasoning behind it, and how Claude behaved','Check it'],['Diligence','Take responsibility','Creation, transparency and deployment','Protect it']];
window.CERTS.ccao = {
  id: "ccao",
  key: "ccaof-v1",
  code: "CCAO-F",
  title: "Claude Certified Associate",
  who: "For anyone who uses Claude at work",
  start: "2026-12-17",
  exam: "2026-12-24",
  facts: "70 questions, 120 minutes, 720 of 1,000 to pass.",
  guide: "https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946609/Claude_Certified_Associate_-_Foundations_Exam_Guide_Updated_Dec_7.pdf",
  since: "7 December 2026",
  tiers: "Six tiers, heaviest at the top, 21 skills in all.",
  follow: "Weights and skills follow",
  mix: [4, 4, 3, 3, 3, 3],
  scale: 3.1,
  cast: "Four people work at Dabba Lane, an office lunch company: <b>Meera</b> in marketing, <b>Dev</b> in finance, <b>Farah</b> in HR and <b>Omar</b> in operations. You will meet them in every lesson.",
  sheet: () => `<div class="two"><div><h2>Which layer?</h2><table><tbody>${[['True every time','Instructions'],['Look it up','Knowledge'],['Same steps anywhere','Skill'],['Live data elsewhere','Connector'],['Facts about me','Memory'],['Only this time','Prompt'],['Edit, reuse, share','Artifact'],['Exact numbers','Code'],['Many current sources','Research']].map(r=>`<tr><td>${r[0]}</td><th>${r[1]}</th></tr>`).join('')}</tbody></table></div><div><h2>What broke?</h2><table><tbody>${[['Old facts','Knowledge'],['Wrong client or old role','Memory'],['Steps or layout changed','Skill version'],['Mixed tone or rules','Instructions']].map(r=>`<tr><td>${r[0]}</td><th>${r[1]}</th></tr>`).join('')}</tbody></table></div></div><h2>The AI Fluency framework (4 Ds)</h2><table class="stack"><tbody>${FOURD.map(r=>`<tr><th>${r[0]}</th><td>${r[1]}</td><td>${r[2]}</td><td class="mu">${r[3]}</td></tr>`).join('')}</tbody></table><h2>In the exam room</h2><ul><li>About 1 minute 40 per question. Flag it and move on at two minutes.</li><li>Read the last line first, and check how many answers it wants.</li><li>For ordering questions, find the step that must come first, then cross out the rest.</li><li>Between two good options, choose the one that acts earlier, checks at the source, or keeps a person accountable.</li><li>Be wary of "always", "guaranteed", "ask Claude to confirm" and "use the strongest model".</li></ul>`
};
})();
