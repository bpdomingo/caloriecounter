---
description: Run all work in parallel subagents
---

For the current task, decompose it into independent units of work and execute each unit as a parallel subagent using the Agent tool. Follow these rules:

1. **Decompose first** — identify all independent subtasks before starting any of them.
2. **Maximize parallelism** — launch all independent subagents in a single message so they run concurrently.
3. **Sequence only when necessary** — if a subtask depends on the output of another, wait for that result before launching the dependent agent.
4. **Synthesize at the end** — collect all subagent results and present a unified summary to the user.

Do not do any of the work yourself inline. Delegate everything to subagents.
