// CCDV-F: dates, weights of the mixed review, and texts that only this exam needs
(() => {
window.CERTS.ccdv = {
  id: "ccdv",
  key: "ccdvf-v1",
  code: "CCDV-F",
  title: "Claude Certified Developer",
  who: "For people who write code with the Claude API",
  start: "2026-12-25",
  exam: "2026-12-30",
  facts: "70 questions, 120 minutes, 720 of 1,000 to pass.",
  guide: "https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946771/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7.pdf",
  since: "7 December 2026",
  tiers: "Eight tiers, heaviest at the top, 30 lessons in all.",
  follow: "Weights and skills follow",
  mix: [4, 3, 3, 2, 2, 2, 2, 2],
  scale: 4.4,
  cast: "The same four people from Dabba Lane now write its code: <b>Omar</b> the customer app, <b>Meera</b> the agents, <b>Dev</b> data and costs, and <b>Farah</b> prompts, tests and Claude Code.",
  sheet: () => `<div class="two"><div><h2>stop_reason</h2><table><tbody>${[["end_turn", "finished"], ["max_tokens", "cut off: flag, raise or shorten"], ["tool_use", "run the tools, return all results"], ["refusal", "HTTP 200, no usable answer"], ["pause_turn", "send it back to continue"]].map(r=>`<tr><td>${r[0]}</td><th>${r[1]}</th></tr>`).join('')}</tbody></table><h2>Errors</h2><table><tbody>${[["400, 413", "change the request"], ["401, 403", "fix key or rights"], ["429", "wait, retry-after"], ["500, 529", "back off, then fall back"], ["After HTTP 200", "error event in the stream"]].map(r=>`<tr><td>${r[0]}</td><th>${r[1]}</th></tr>`).join('')}</tbody></table><h2>Streaming order</h2><p>message_start, then per block: start, deltas, stop. Then message_delta (stop_reason, usage), then message_stop.</p><h2>Claude Code settings</h2><p>Managed, command line, local, project, user. Values: highest wins. Rules: deny, ask, allow.</p></div><div><h2>Where is the money?</h2><table><tbody>${[["Same input again", "cache"], ["Nobody waits", "batch, half price"], ["Long output, thinking", "lower effort, limits"], ["Old history", "prune, compact"], ["Easy work, big model", "route, after evaluation"]].map(r=>`<tr><td>${r[0]}</td><th>${r[1]}</th></tr>`).join('')}</tbody></table><h2>What is missing?</h2><table><tbody>${[["Never ends", "termination"], ["Flooded context", "isolation"], ["Starts from zero", "memory"], ["Forgets the rules", "context management"], ["Answers without the tool", "better tool description"], ["Invents facts", "documents and a way to say not found"]].map(r=>`<tr><td>${r[0]}</td><th>${r[1]}</th></tr>`).join('')}</tbody></table><h2>Which form?</h2><table><tbody>${[["Know-how", "Skill"], ["Action, one app", "custom tool"], ["Shared by many clients", "MCP server"], ["Guaranteed, every time", "hook"], ["For certain files", "Rules file"], ["Own context", "subagent"], ["Share the whole set", "plugin"]].map(r=>`<tr><td>${r[0]}</td><th>${r[1]}</th></tr>`).join('')}</tbody></table></div></div><h2>Numbers to know</h2><p>Cache write 1.25 times (5 minutes) or 2 times (1 hour), read one tenth or less, up to 4 breakpoints, order: tools, system, messages. Batch: half price, within 24 hours. SDK: 2 retries. Hook: exit code 2 blocks.</p><h2>Changed lately</h2><p>Current models return a 400 for temperature, for a prefilled last assistant turn, and the newest ones for forced tool_choice. Use effort, structured outputs and strict tools.</p><h2>In the exam room</h2><ul><li>About 1 minute 40 per question. Flag it, and move on at two minutes.</li><li>Read the log, the error or the usage numbers first. The cause is usually in them.</li><li>Ask: does this option remove the cause, or only make it rarer?</li><li>"Must", "never", "every time": a hook, rights or a schema. Not a prompt.</li><li>Be wary of retries for invalid requests, larger models, and longer cache lifetimes.</li></ul>`
};
})();
