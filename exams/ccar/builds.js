// CCAR-F: hands-on builds, one per module
(C => {
const BUILDS=[
{
"n": "Repair a broken agent",
"t": 40,
"why": "You will fix an agentic loop, a missing gate and a missing limit, and watch the behaviour change after each fix. It runs on your laptop with Python, and needs no API key.",
"copy": [
[
"agent_lab.py (save and run with: python agent_lab.py)",
"# agent_lab.py: a support agent with four faults. No API key needed.\n# fake_model plays Claude: it reacts to the tool results it can SEE.\ndef fake_model(msgs):\n    seen = [r for m in msgs if m[\"role\"] == \"user\" and isinstance(m[\"content\"], list)\n            for r in m[\"content\"]]\n    def call(name, **args):\n        return {\"stop_reason\": \"tool_use\", \"content\": [\n            {\"type\": \"text\", \"text\": \"Let me look into that.\"},\n            {\"type\": \"tool_use\", \"id\": f\"t{len(seen)}\", \"name\": name, \"input\": args}]}\n    last = seen[-1][\"content\"] if seen else \"\"\n    if not seen:                      return call(\"process_refund\", order=\"DL-1\", amount=900)\n    if \"Call get_customer\" in last:   return call(\"get_customer\", email=\"ritu@example.com\")\n    if \"verified\" in last:            return call(\"process_refund\", order=\"DL-1\", amount=900)\n    if \"escalate_to_human\" in last:   return call(\"escalate_to_human\", summary=\"?\")\n    return {\"stop_reason\": \"end_turn\", \"content\": [{\"type\": \"text\", \"text\": \"All done.\"}]}\n\nstate, log = {\"customer_id\": None}, []\n\ndef run_tool(name, args):\n    log.append(name)\n    if name == \"get_customer\":\n        state[\"customer_id\"] = \"C-77\"\n        return \"verified customer C-77\"\n    if name == \"process_refund\":\n        # FAULT 3: no check that the customer is verified\n        # FAULT 4: no limit of 500; larger refunds must go to a person\n        log.append(\"MONEY SENT\")\n        return \"refund sent\"\n    if name == \"escalate_to_human\":\n        return \"ticket opened\"\n\ndef agent(text):\n    msgs = [{\"role\": \"user\", \"content\": text}]\n    for turn in range(10):                       # safety net only\n        r = fake_model(msgs)\n        msgs.append({\"role\": \"assistant\", \"content\": r[\"content\"]})\n        if any(b[\"type\"] == \"text\" for b in r[\"content\"]):   # FAULT 1\n            return \"stopped\"\n        results = [{\"type\": \"tool_result\", \"tool_use_id\": b[\"id\"],\n                    \"content\": run_tool(b[\"name\"], b[\"input\"])}\n                   for b in r[\"content\"] if b[\"type\"] == \"tool_use\"]\n        # FAULT 2: results are never added to msgs\n    return \"hit the safety net\"\n\nout = agent(\"My lunch never came. Refund my 900 rupees.\")\nprint(log, \"|\", out)\nwant = [\"process_refund\", \"get_customer\", \"process_refund\", \"escalate_to_human\"]\nprint(\"PASS\" if log == want and out == \"done\" else \"NOT YET\")\n"
],
[
"Review prompt for Claude, after your own attempt",
"Here is my repaired agent loop. Review it as a strict architect. For each of these four points, say whether it is guaranteed by code or only likely: (1) the loop ends at the right time, (2) Claude sees every tool result, (3) no refund without verification, (4) no refund above 500. Do not rewrite the code. Ask me one question about each weak point."
],
[
"Handoff to complete",
"{customer_id, issue, root_cause, refund_amount, done_so_far, recommended_action}"
]
],
"steps": [
"Run the file. Before you change anything, predict which fault stops it first.",
"Fix fault 1: let stop_reason decide. Run it again. Why does it now hit the safety net?",
"Fix fault 2: add the tool results to the messages. Run it. Money is sent without verification.",
"Fix fault 3 with a gate in process_refund, whose message says \"Call get_customer first\".",
"Fix fault 4 with a limit whose message names \"escalate_to_human\". Run until it says PASS.",
"Replace the \"?\" summary with a handoff that a person could act on without seeing the chat.",
"Give your version to Claude with the review prompt."
],
"key": "Fault 1: return \"done\" only when stop_reason is not \"tool_use\". Fault 2: msgs.append({\"role\": \"user\", \"content\": results}). Until then, the model never sees an answer, so it repeats the same call. Fault 3: if state[\"customer_id\"] is empty, return an error that names get_customer. Fault 4: if amount is above 500, return an error that names escalate_to_human. The same two rules could sit in a PreToolUse hook. The final log is process_refund, get_customer, process_refund, escalate_to_human, with no MONEY SENT.",
"done": "The script prints PASS, and you can say which two fixes are guarantees that a prompt could never give."
},
{
"n": "Set up Claude Code for a team",
"t": 45,
"why": "You will configure a small test repository the way a team would, then prove that each part loads when it should. Use a practice folder, not client code.",
"copy": [
[
"Create the practice repository",
"mkdir lunch-tests && cd lunch-tests && git init\nmkdir -p src/cart api .claude/rules .claude/commands .claude/skills/audit\necho \"export const total = (a) => a.reduce((s, x) => s + x, 0)\" > src/cart/cart.ts\necho \"// TODO tests\" > src/cart/cart.test.ts"
],
[
"CLAUDE.md",
"# Lunch tests\n- TypeScript only. Never commit secrets.\n- Every test name says what the user sees."
],
[
".claude/rules/testing.md",
"---\npaths:\n  - \"**/*.test.ts\"\n---\nStart every test file with the comment: // rule loaded\nOne behaviour per test."
],
[
".claude/commands/review.md",
"Review the uncommitted changes. Report only bugs and security issues, each with file, line, severity and fix. Skip style."
],
[
".claude/skills/audit/SKILL.md",
"---\nname: audit\ndescription: List risky patterns in a folder\ncontext: fork\nallowed-tools: Read Grep Glob\nargument-hint: \"[folder]\"\n---\nAudit $ARGUMENTS. Return the three most important findings only."
],
[
"Pipeline command",
"claude -p \"List the exported functions in src\" --output-format json \\\n  --json-schema '{\"type\":\"object\",\"properties\":{\"functions\":{\"type\":\"array\",\"items\":{\"type\":\"string\"}}},\"required\":[\"functions\"]}'"
],
[
"No Claude Code on this machine? Ask Claude in a chat",
"I will describe a repository setup. For each file, quiz me: who receives it, when does it load, and what would go wrong if it were in another place? One question at a time."
]
],
"steps": [
"Create the folder and the files.",
"Start claude, and run /memory. Is the project CLAUDE.md listed?",
"Ask for a small change in cart.ts, and then for a test in cart.test.ts. Only the test should begin with \"// rule loaded\".",
"Run /review, then /audit src. Notice that the audit returns only its result.",
"Ask for a plan to split the cart into three modules, in plan mode. Then fix one typo directly. Compare the effort.",
"Run the pipeline command. Is the output something that a script can read?",
"Move the CLAUDE.md text to ~/.claude/CLAUDE.md for a moment. Say who loses it. Then move it back."
],
"key": "cart.ts gets the project rules only. cart.test.ts gets the project rules and the testing rule. The audit runs in a fork, so its searches do not fill your session. With -p and a schema you get JSON, and your answer is in its structured output field. If the rules sit in ~/.claude/CLAUDE.md, every colleague and the CI job lose them.",
"done": "You can point at each file and say who gets it and when it loads."
},
{
"n": "Build an honest extractor",
"t": 40,
"why": "You will design a schema that allows \"not there\", see what retries can and cannot fix, and catch an invoice that contradicts itself. You can do it all in a Claude chat.",
"copy": [
[
"Three fictional invoices",
"A) Patel Foods, 5 Jan 26. Rice 1,200 + lentils 800 + delivery 150. Total 2,150. PO: DL-771\nB) FreshBox. about two dozen crates at 45 each. Total 1,080. Invoice date: 12/13/2026\nC) Mehta Transport, 2026-01-09. Fuel 900, tolls 340. Total 1,420. PO number as agreed by phone."
],
[
"Step 1: the trap",
"Extract supplier, invoice_date, po_number and total from these invoices. All four fields are required strings."
],
[
"Step 2: schema request",
"Write a JSON schema for a tool called record_invoice: supplier, invoice_date (YYYY-MM-DD or null), po_number (nullable), line_items, stated_total, calculated_total, conflict_detected, category (food, transport, other, unclear) and category_detail (nullable). Then show the tool_use input you would produce for invoices A, B and C."
],
[
"Step 3: validator",
"Write and run a short Python check on those three inputs: the dates match YYYY-MM-DD, calculated_total is the sum of the line items, and conflict_detected is true when the totals differ. Print one specific error message per problem."
]
],
"steps": [
"Run step 1. Look closely at the PO number for C and the date for B. Was anything made up or forced?",
"Run step 2. Compare the results for the same two fields.",
"Run step 3. Which messages are format problems, and which are conflicts in the document?",
"Write a retry message for one format problem: the document, the failed output, the exact error.",
"Say why no retry can find the PO number for C.",
"Add two few-shot examples with reasons: one for \"about two dozen\", and one for a correct null.",
"Decide for each invoice: accept, retry or human review."
],
"key": "A is clean: 2,150. B: 24 crates at 45 is 1,080, so the total is fine, but 12/13/2026 can only be 13 December if it is written month first. That is ambiguous across suppliers, so add a format rule and flag it. C: 900 + 340 = 1,240, but the invoice says 1,420, so conflict_detected is true and a person should look. The PO for C must be null: the number is not in the document. Accept A, accept or check B, review C.",
"done": "C has a null PO and a conflict flag, and you can explain why a retry would not help."
},
{
"n": "Make tools easy to choose",
"t": 35,
"why": "You will measure how often Claude chooses the wrong tool, improve only the descriptions, and measure again.",
"copy": [
[
"Version 1: poor descriptions",
"You are an agent with these tools. For each request, reply with the tool name only.\n- get_customer: Gets customer information\n- lookup_order: Gets order information\n- search_records: Searches records\n- process_refund: Handles refunds"
],
[
"Ten requests",
"1 Where is order 12345?\n2 What is the email on my account?\n3 DL-88 arrived cold\n4 I moved, update my address\n5 Was I charged twice for 555?\n6 Show my last three orders\n7 I want my money back for DL-90\n8 Is R. Sharma a customer?\n9 What did I order on Friday?\n10 Can I still return DL-12?"
],
[
"Error design task",
"Design structured errors for process_refund for these cases: the payment service timed out; the amount is text; the 30-day window has passed; the agent has no right to refund. For each one give errorCategory, isRetryable, a message for the agent and a sentence for the customer. Then tell me which case an agent should retry."
],
[
"Project file",
"{\"mcpServers\": {\"orders\": {\"command\": \"node\", \"args\": [\"orders-server.js\"],\n  \"env\": {\"ORDERS_TOKEN\": \"${ORDERS_TOKEN}\"}}}}"
]
],
"steps": [
"Write your own expected tool for each of the ten requests first.",
"Run version 1 with the ten requests in a new chat. Count the mistakes and the doubtful ones.",
"Rewrite each description: purpose, input format, two example requests, and when to use another tool.",
"Split or remove search_records. Say why it causes trouble.",
"Run the ten requests again in a new chat, and compare the counts.",
"Do the error design task. Check that \"no orders found\" is not among the errors.",
"Explain where the project file belongs, and what each colleague has to set."
],
"key": "Expected, with good descriptions: lookup_order for 1, 3, 5, 9 and 10; get_customer for 2, 4 and 8; process_refund for 7, after verification. Number 6 depends on your boundary: decide who owns order lists, and write it down. search_records overlaps with everything, so remove it or give it one purpose. Errors: the timeout is transient and can be retried. Text as an amount is validation: correct it, then call again. The 30-day window is business: do not retry, offer an alternative. No right is permission: escalate. The file is .mcp.json in the project root, and each person sets ORDERS_TOKEN.",
"done": "The second run has fewer mistakes, and you changed nothing but the descriptions."
},
{
"n": "Survive a long conversation",
"t": 35,
"why": "You will watch facts disappear in a summary, protect them, and then handle two sources that disagree.",
"copy": [
[
"Long case (fictional)",
"Customer Anil Deshpande, order DL-4471, paid 1,860 on 3 Dec. Delivered 4 Dec, 2 h 40 min late. One of three boxes was missing (value 620). On 5 Dec agent Kiran promised a 620 refund by 12 Dec and a 10% voucher. On 13 Dec nothing had arrived. The customer also says the app shows order DL-4417, which is not his. He prefers email. He was polite until today, and now he is angry."
],
[
"Squeeze it",
"Summarise this case in one friendly sentence. Now summarise your summary in ten words."
],
[
"Protect it",
"Create a CASE FACTS block from the original text: IDs, amounts, dates, promises, open issues. One line each, no adjectives. I will paste it at the top of every later prompt."
],
[
"Two sources",
"Source 1: \"City lunch market 4.2 bn\" (trade body, survey, published March 2023). Source 2: \"City lunch market 5.1 bn\" (consultancy, card data, published April 2026). Return JSON for each claim: claim, excerpt, source, published, method. Then write two sentences for a report that a reader could check."
],
[
"Review numbers",
"Extraction accuracy on labelled data. Printed invoices: 4,700 of 4,750 correct. Handwritten receipts: 150 of 250 correct. What is the overall accuracy? Should we stop human review? Answer with a decision for each type."
]
],
"steps": [
"Run the squeeze. List every fact that disappeared.",
"Run the protect prompt. Check it against the original, line by line.",
"Should this case be escalated? Name the reason. Anger is not one.",
"Two order numbers look alike. Write the question the agent should ask.",
"Run the two-sources prompt. Does the answer show both figures, with their dates?",
"Work out the review numbers yourself before you ask Claude.",
"Write the error that a subagent should return if source 2 had timed out."
],
"key": "The squeeze usually loses the 620, the 12 Dec promise, the voucher and the second order number. Escalate, because the promise was broken and somebody must authorise what happens next, or because he asks for a person. Question: \"Can you confirm the order number, DL-4471 or DL-4417?\" Market: show both. The dates and methods differ, so it may be growth. Review: 4,850 of 5,000 is 97% overall, yet handwritten is only 60%. Automate printed invoices, with sampling, and keep people on handwritten receipts. Error: failure type, what was attempted, partial results, alternatives.",
"done": "Your facts block would let a new agent continue the case without reading the story."
}
];
Object.assign(C, {BUILDS});
})(window.CERTS.ccar);
