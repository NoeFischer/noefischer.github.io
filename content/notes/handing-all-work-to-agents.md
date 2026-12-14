---
title: Handing all the work to agents
date: 2026-12-14T22:00:00+01:00
description: What practitioners write about giving every task to coding agents, in five parts, slicing, context, speed, improvement and failure.
---

**TL;DR:** [Working while Copilot works](/notes/working-while-copilot-works/) found that review limits parallel agents, so what does it take to hand all the work to agents? The sources say: cut tasks until nothing is left to look up, keep a short map and all knowledge in the repository, let agents prepare the work, and turn repeated failures into checks. No check catches a misunderstood goal, so that part stays with a person.

## Key insights

### Slicing

**1. A task is small enough when the agent has nothing left to look up.** Brilliantov cuts work into one concern: one or two files, their test, and one command that checks them. If the agent has to find anything, such as "how the neighbour did it", the cut was wrong. Hashimoto likewise splits work into "clear, actionable tasks", with separate planning and execution sessions for vague requests. (Brilliantov, Hashimoto)

**2. Write down what done means before the agent starts.** Anthropic's agents tried to build a whole app at once, or saw some progress and declared the project done. The fix was a list of over 200 end-to-end features, all marked failing, where each session takes one. Osmani calls an external done-condition the "single highest-leverage move", so the agent cannot quietly redefine done. (Young, Osmani)

### Context

**3. Anything outside the repository does not exist for the agent.** OpenAI kept moving knowledge from chat threads and people's heads into the repo. Their `AGENTS.md` of about 100 lines is "a map, not a 1,000-page instruction manual", pointing to design docs and plans. Anthropic's sessions start by reading a progress file and the git log. (Lopopolo, Young)

**4. Less context often works better, and a wrong summary is worse than none.** In Copes's blinded test, a 6-line `AGENTS.md` scored about as well as 86 KB of docs, and 7 points better than a tidy 2.7 KB guide. A two-sentence summary in that guide made all three runs trust it and miss a real bug. Horthy ranks wrong information as worse than missing information, and missing information as worse than noise. (Copes, Horthy)

### Speed

**5. Let agents prepare the work, and spend your time choosing and reviewing it.** Hashimoto has agents triage issues at the end of the day, then picks the ones an agent "will almost certainly solve well". Horthy reviews research and plans instead of code, because a bad line of a plan can mean hundreds of bad lines of code. Hashimoto still finds a "constant stream of high quality work" to delegate hard, with an agent running 10 to 20% of his day. (Hashimoto, Horthy)

### Improvement

**6. Every repeated failure should become a check, not another paragraph.** Hashimoto calls it harness engineering: when an agent makes a mistake, make sure it never makes it again. Copes writes a test for each recurring failure instead of a new rule, and moves checkable rules out of `AGENTS.md`. OpenAI has the agent write these fixes, sometimes as lints with repair instructions. Böckeler calls this the steering loop. (Hashimoto, Copes, Lopopolo, Böckeler)

### Failure

**7. Checks catch structure, not a misunderstood goal.** Böckeler finds that neither tools nor AI reviewers reliably catch misdiagnosis or misunderstood instructions: "Correctness is outside any sensor's remit if the human didn't clearly specify what they wanted." Osmani notes that models "skew positive" when they grade their own work. Jain adds that when one agent writes code and tests, the same misreading appears in both. (Böckeler, Osmani, Jain)

**8. Agents copy bad patterns, and people lose track of their own code.** OpenAI's agents copied uneven patterns, and cleanup once took a fifth of the week. Osmani cites a trial where engineers who coded with AI scored 50% on a comprehension quiz against 67% without. Horthy failed on an unfamiliar codebase and concludes you need at least one expert in that code. (Lopopolo, Osmani, Horthy)

## Where sources disagree

**How big a task is.** Brilliantov's tasks take 15 to 35 minutes and Hashimoto's evening agents under half an hour. OpenAI sees single runs of more than six hours.

**Whether preparing is cheaper than doing.** OpenAI estimates a tenth of the time of writing by hand. Osmani finds defining a day of agent work "harder than doing the work yourself". Brilliantov spent most of a day writing forty tasks for two days of code, and says it only pays on repetitive work.

**Whether anyone reads the code.** At OpenAI, humans may review pull requests but do not have to. Horthy still reads tests closely, and Osmani insists a person must be able to explain every change.

**How much checking during the work.** Jain's frontier model passed every run without checks during the work, at a seventh of the cost, but he keeps a final check.

**A note on bias.** OpenAI and Anthropic sell models, HumanLayer sells a coding tool, and Jain founded Specmatic, the tool in his experiment.

## Recommendations

Points marked *(ours)* are our own suggestions. The rest come from the sources.

1. **Write the work as a list of end-to-end checks first, all failing.** Each session takes one. (Young, Osmani)
2. **Cut each task until it names every file and fact it needs, plus one command that checks it.** Treat a question from the agent as a cut to fix. (Brilliantov)
3. **Keep a short root file that points to the code, docs and a progress file.** Do not summarise tricky code in it. (Lopopolo, Copes)
4. **Let agents triage and plan, and correct the plan before any code is written.** (Hashimoto, Horthy)
5. **After each repeated failure, add a test or lint, not a sentence.** (Hashimoto, Copes)
6. **Keep acceptance checks that the implementing agent cannot edit.** (Young, Jain)
7. **Start on repetitive work in code you know well.** (Brilliantov, Horthy) Keep vague goals and odd bugs for yourself until checks for them exist. *(ours)*

## Sources

- Mitchell Hashimoto, [My AI Adoption Journey](https://mitchellh.com/writing/my-ai-adoption-journey) (2026): clear tasks, overnight triage, delegating "slam dunks", and harness engineering.
- Anton Brilliantov, [Splitting Until It Fits](https://dev.to/anton_brilliantov/splitting-until-it-fits-3100) (2026): a concrete rule for when a task is small enough, and what fine slicing costs.
- Flavio Copes, [How to prune AGENTS.md and test whether it actually helps](https://flaviocopes.com/prune-agents-md/) (2026): a blinded test of short versus long agent docs, and tests instead of prose.
- Addy Osmani, [Long-running Agents](https://addyosmani.com/blog/long-running-agents/) (2026): done-conditions, self-grading and why defining work is hard.
- Addy Osmani, [Own the Outer Loop](https://addyosmani.com/blog/own-the-outer-loop/) (2026): accountability for agent work, and the cost to understanding.
- Dex Horthy (HumanLayer), [Advanced Context Engineering for Coding Agents](https://www.humanlayer.dev/blog/advanced-context-engineering) (2025): research, plan and implement, and why reviewing plans gives more leverage than reviewing code.
- Ryan Lopopolo (OpenAI), [Harness engineering: leveraging Codex in an agent-first world](https://openai.com/index/harness-engineering/) (2026): a product with no hand-written code, the repository as the only source of knowledge, and cleanup agents.
- Justin Young (Anthropic), [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) (2025): a failing feature list, one feature per session, and progress notes between sessions.
- Birgitta Böckeler, [Harness engineering for coding agent users](https://www.martinfowler.com/articles/harness-engineering.html) (2026): guides, sensors, the steering loop, and what no check catches.
- Naresh Jain, [Are Harnesses Worth the Cost?](https://www.martinfowler.com/articles/are-harnesses-worth-the-cost.html) (2026): an experiment on when checks during the work pay off.
