---
title: Handing all the work to agents
date: 2026-12-14T22:00:00+01:00
description: What practitioners write about giving every task to coding agents, in five parts, slicing, context, speed, improvement and failure.
---

**TL;DR:** [Working while Copilot works](/notes/working-while-copilot-works/) found that review limits parallel agents, so what does it take to hand all the work to agents? The sources say: cut tasks until nothing is left to look up, keep all knowledge in the repository, review plans instead of code, and turn repeated failures into checks. No check catches a misunderstood goal, so that part stays with a person.

## Key insights

### Slicing

**1. A task is small enough when the agent has nothing left to look up.** Brilliantov cuts work into iterations of one concern: one or two files, their test, and one command that checks them. If the agent has to find anything, such as a type or "how the neighbour did it", the cut was wrong. A question back is "a defect in how I cut the work". (Brilliantov)

**2. One end-to-end feature per session, with a check the agent cannot quietly change.** Anthropic's agents tried to build a whole app at once and ran out of context, or saw some progress and declared the project done. The fix was a list of over 200 features, all marked failing, where agents may only flip the status. Each session picks one, tests it end to end, commits and writes a progress note. (Young)

### Context

**3. Anything outside the repository does not exist for the agent.** OpenAI found that knowledge in chat threads or people's heads is invisible to the agent, so they kept moving it into the repo. Their `AGENTS.md` of about 100 lines is "a map, not a 1,000-page instruction manual", pointing to design docs, specs and execution plans. Anthropic's sessions read a progress file and the git log to learn where work stands. (Lopopolo, Young)

**4. Less context gives better work, so load only what the current step needs.** Horthy ranks the worst things in a context window: wrong information, then missing information, then noise. He keeps the window 40 to 60% full by splitting work into research, plan and implement, each saved to a file for a fresh session. Osmani feeds only the relevant part of a spec, and Böckeler advises adding rules gradually. (Horthy, Osmani, Böckeler)

### Speed

**5. Let the agent draft the research and the plan, and spend your time reviewing those.** Osmani lets the agent expand a short brief into a spec and ask him about gaps. Horthy's reason: a bad line of a plan can mean hundreds of bad lines of code, and a bad line of research thousands. He can read a 200-line plan daily, not 2,000 lines of code. At OpenAI, humans prioritise, write acceptance criteria and check outcomes, and agents do most code review. (Osmani, Horthy, Lopopolo)

### Improvement

**6. Every repeated failure should change the repository, ideally as a check.** When Codex struggled, OpenAI asked "what capability is missing, and how do we make it both legible and enforceable for the agent?", then had Codex write the fix, sometimes as a lint whose message says how to repair the problem. Böckeler calls this the steering loop: when an issue happens more than once, improve the guides that steer the agent and the sensors that check it. (Lopopolo, Böckeler)

### Failure

**7. Checks catch structure, not a misunderstood goal.** Böckeler finds that neither tools nor AI reviewers reliably catch misdiagnosis, overengineering or misunderstood instructions. "Correctness is outside any sensor's remit if the human didn't clearly specify what they wanted." Jain adds that when one agent writes code and tests, the same misreading shows up in both. (Böckeler, Jain)

**8. Agents drop stated requirements, copy bad patterns and fail where nobody knows the code.** In Jain's experiment, a cheaper model passed 3 of 10 runs although the brief stated every requirement, and 10 of 10 with specs and checks during the work. OpenAI's agents copied uneven patterns, and cleanup once took a fifth of the week. Horthy failed on an unfamiliar codebase because the research was too shallow, and concludes you need at least one expert in that code. (Jain, Lopopolo, Horthy)

## Where sources disagree

**How big a task is.** Brilliantov's iterations take 15 to 35 minutes. Anthropic uses one feature per session. OpenAI sees single runs of more than six hours. Brilliantov notes the cost: forty iterations took most of a day to write, which only pays on repetitive work, since "you can't specify what you haven't found yet".

**Whether anyone reads the code.** At OpenAI, humans may review pull requests but do not have to. Horthy stopped reading every line but still reads tests closely. Osmani quotes Willison: "I won't commit code I couldn't explain to someone else."

**How much checking during the work.** OpenAI and Böckeler put checks at the core. Jain's frontier model passed every run without them, at a seventh of the cost, but he still keeps a final check.

**A note on bias.** OpenAI sells Codex, Anthropic sells Claude, HumanLayer sells a coding tool and Jain founded Specmatic, the tool in his experiment.

## Recommendations

Points marked *(ours)* are our own suggestions. The rest come from the sources.

1. **Write the work as a list of end-to-end checks first, all failing.** Each session takes one. (Young)
2. **Cut each task until it names every file and fact it needs, plus one command that checks it.** Treat a question from the agent as a cut to fix. (Brilliantov)
3. **Keep a short root file that is a map, a docs folder and a progress file in the repository.** (Lopopolo, Young)
4. **Review research and plans instead of code.** Have the agent draft both, and correct them before it writes code. (Osmani, Horthy)
5. **After each failure, ask what was missing and have the agent add it as a check or a doc.** (Lopopolo, Böckeler)
6. **Keep acceptance checks that the implementing agent cannot edit.** (Jain, Young)
7. **Start full delegation on repetitive work in code you know well.** (Brilliantov, Horthy) Keep vague goals and odd bugs for yourself until checks for them exist. *(ours)*

## Sources

- Ryan Lopopolo (OpenAI), [Harness engineering: leveraging Codex in an agent-first world](https://openai.com/index/harness-engineering/) (2026): a product with no hand-written code, the repository as the only source of knowledge, and cleanup agents.
- Justin Young (Anthropic), [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) (2025): a failing feature list, one feature per session, and progress notes between sessions.
- Dex Horthy (HumanLayer), [Advanced Context Engineering for Coding Agents](https://www.humanlayer.dev/blog/advanced-context-engineering) (2025): research, plan and implement, and why reviewing plans gives more leverage than reviewing code.
- Anton Brilliantov, [Splitting Until It Fits](https://dev.to/anton_brilliantov/splitting-until-it-fits-3100) (2026): a concrete rule for when a task is small enough, and what fine slicing costs.
- Addy Osmani, [How to write a good spec for AI agents](https://addyosmani.com/blog/good-spec/) (2026): letting the agent draft the spec, and feeding it one part at a time.
- Birgitta Böckeler, [Context Engineering for Coding Agents](https://www.martinfowler.com/articles/exploring-gen-ai/context-engineering-coding-agents.html) (2026): who decides what the agent loads, and why to keep context small.
- Birgitta Böckeler, [Harness engineering for coding agent users](https://www.martinfowler.com/articles/harness-engineering.html) (2026): guides, sensors, the steering loop, and what no check catches.
- Naresh Jain, [Are Harnesses Worth the Cost?](https://www.martinfowler.com/articles/are-harnesses-worth-the-cost.html) (2026): an experiment on when checks during the work pay off, and requirements agents drop.
