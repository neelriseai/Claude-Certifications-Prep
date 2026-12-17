// CCAR-F: dates, weights of the mixed review, and texts that only this exam needs
(() => {
window.CERTS.ccar = {
  id: "ccar",
  key: "ccarf-v1",
  code: "CCAR-F",
  title: "Claude Certified Architect",
  who: "For people who design systems with Claude",
  start: "2026-12-25",
  exam: "2026-12-30",
  facts: "60 questions, 4 of 6 scenarios, 120 minutes, 720 of 1,000 to pass.",
  guide: "https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946250/Claude_Certified_Architect_-_Foundations_Exam_Guide.pdf",
  since: "November 2026",
  tiers: "Five tiers, heaviest at the top, 30 skills in all.",
  follow: "Weights, skills and scenarios follow",
  mix: [5, 4, 4, 4, 3],
  scale: 2.9,
  cast: "The same four people from Dabba Lane now build its systems: <b>Omar</b> the support agent, <b>Meera</b> the research system, <b>Dev</b> the invoice extractor, and <b>Farah</b> Claude Code and the pipeline. These match the scenarios in the exam.",
  sheet: () => `<div class="two"><div><h2>Where does it live?</h2><table><tbody>${[["Team rule, always", "./CLAUDE.md"], ["My taste, all projects", "~/.claude/CLAUDE.md"], ["By file type or path", ".claude/rules/ with paths"], ["Team command", ".claude/commands/"], ["On-demand procedure", ".claude/skills/"], ["Team MCP server", ".mcp.json, \${VAR} secrets"], ["My MCP server", "~/.claude.json"], ["What is loaded?", "/memory"]].map(r=>`<tr><td>${r[0]}</td><th>${r[1]}</th></tr>`).join('')}</tbody></table><h2>Which setting?</h2><table><tbody>${[["Text or tool", "tool_choice auto"], ["Some tool, for sure", "tool_choice any"], ["This tool first", "forced tool"], ["Run in a pipeline", "-p"], ["Parse the result", "--output-format json, --json-schema"], ["Noisy skill", "context: fork"], ["Block before", "PreToolUse"], ["Clean after", "PostToolUse"]].map(r=>`<tr><td>${r[0]}</td><th>${r[1]}</th></tr>`).join('')}</tbody></table></div><div><h2>What is the cause?</h2><table><tbody>${[["Agent stops early", "Loop reads text, not stop_reason"], ["Same call again and again", "Results not in the history"], ["Topic missing in report", "Coordinator split too narrow"], ["Subagent knows nothing", "Context not in its prompt"], ["Wrong tool", "Weak or overlapping descriptions"], ["Invented values", "Required field, no null"], ["Shallow on many files", "One pass for everything"], ["Vague on facts", "Summary ate the numbers"], ["Wrong citations", "Claim and source separated"], ["Colleague lacks rules", "Stored at user level"]].map(r=>`<tr><td>${r[0]}</td><th>${r[1]}</th></tr>`).join('')}</tbody></table><h2>Exam words, today's docs</h2><table><tbody>${[["Task tool", "now called Agent"], ["allowed-tools restricts", "docs: pre-approves; disallowed-tools blocks"], ["Commands and skills", "now merged, both paths work"]].map(r=>`<tr><td>${r[0]}</td><th>${r[1]}</th></tr>`).join('')}</tbody></table></div></div><h2>Numbers to know</h2><p>Batch: 50% cheaper, up to 24 hours, no promise of speed. Interval + 24 h must fit the deadline. Tools per agent: about 4 or 5, not 18. Few-shot: 2 to 4 examples.</p><h2>In the exam room</h2><ul><li>2 minutes per question. Read the scenario once, then rely on the question.</li><li>Find the cause in the logs or numbers first. Three options usually fix something else.</li><li>"First step" means the smallest change that deals with the cause.</li><li>"Must", "never", money or identity: choose code, not a prompt.</li><li>Be wary of larger models, self-rated confidence, sentiment, and flags you have never seen.</li></ul>`
};
})();
