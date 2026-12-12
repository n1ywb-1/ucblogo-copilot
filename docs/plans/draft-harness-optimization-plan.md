I would start by compressing your system instructions into dense, imperative rules and shifting prose-heavy validation into deterministic checks. Since prompt prose consumes tokens on every single agent turn, trimming bloat and replacing natural language explanations with structural constraints cuts API costs immediately while improving compliance.

1. Apply Zero-Cost Structural Compression

Models parse explicit syntax faster and with fewer errors than conversational paragraphs. Refactor your harness files (SKILL.md, system prompts, and agent instructions) using these rules:
• Strip conversational filler: Delete polite framing ("Please ensure you...", "It is very important that..."). Use direct imperative verbs ("Validate...", "Reject...", "Output...").
• Replace prose explanations with schemas: Instead of describing how an output should look across three sentences, provide a single minimal JSON, YAML, or Markdown skeleton.
• Deduplicate across the stack: Audit your base system prompt, repo-level instructions, and task-specific skill files to ensure the same guardrail isn't repeated three times per context window.
• Use negative constraints sparingly: State what to do rather than long lists of what not to do, except for critical failure modes (e.g., forbidding string interpolation in shell commands).

2. Offload Prose to Deterministic Code & Types

Every rule enforced by a compiler, linter, or test runner is a rule you can delete from your prompt prose.
• Enforce format via parsers: Instead of writing two paragraphs begging the agent to output valid JSON or properly escaped shell arguments, wrap the tool execution in a strict schema validator or AST parser that feeds terse error messages back to the agent on failure.
• Move "Definition of Done" to scripts: Replace prose checklists ("Make sure tests pass and types match before finishing") with a single shell hook or verification script that blocks task completion until exit code 0 is returned.

3. Use Low-Cost Automated Prompt Optimization

Instead of paying frontier models to iteratively rewrite your prompts or manually A/B testing hundreds of runs, use cheap or free optimization loops:
• Run meta-prompting on mini/flash models: Feed your current harness prompt and 3–5 failure logs into a fast, low-cost model (like a Flash or Haiku tier) with instructions to compress the text by 40% while preserving all edge-case constraints.
• Optimize only on failure: Don't tune prose preemptively. Run your harness on your actual workload, collect the specific diffs where an agent broke a rule, and add a single one-line constraint targeting only that failure mode.
• Use open-source prompt compilers locally: If you have a local Python environment and a set of input/output test cases, tools like DSPy can automatically tune prompt instructions and few-shot examples using pennies worth of cheap API calls.

4. Leverage Prompt Caching

If your harness has a static core (global rules, tool definitions, coding standards), structure your files so the unchanging text sits strictly at the very top of the context window. Put dynamic repository state, file diffs, and user tasks at the bottom. Most providers automatically discount cached prefix tokens by 50% to 90%, making the size of your core harness prose nearly free after the first turn.
If you share:
• A snippet of your current harness prose (or SKILL.md file)
• Which models and runner you are using (e.g., Copilot, custom Python loop, Claude Code)
I can rewrite and compress a section for you directly or suggest model-specific caching tweaks.
