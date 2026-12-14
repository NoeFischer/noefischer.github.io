---
title: Rules that get better as the agent works
date: 2026-12-14T09:45:00+01:00
description: What eight practitioners write about turning an agent's mistakes into lasting context, and keeping that context short and current, applied to refactoring Power BI models and reports.
---

**TL;DR:** A coding agent starts every session knowing nothing about your project, so whatever it should remember has to be written into files it reads. The simplest loop is to turn each repeated mistake into one line of guidance. The sources then add three habits: keep the main file short and use it as a map, move rules into automatic checks where possible, and clean the rules up on a schedule.

## Key insights

**1. The rules file is the agent's only memory.** Models do not learn between sessions. A file such as `CLAUDE.md` or `AGENTS.md` is read at the start of every session, which makes it the main way to carry knowledge forward. (Kyle at HumanLayer)

**2. The simplest loop: every repeated mistake becomes a line.** Hashimoto calls this harness engineering: when an agent makes a mistake, you make sure it never makes that mistake again. Each line in his project's `AGENTS.md` comes from a bad agent behaviour, and he says this almost completely resolved them. Osmani suggests telling the agent to record the correction itself, and Every gives the same advice for anyone starting out. (Hashimoto, Osmani, Klaassen)

**3. Keep the main file short and use it as a map.** HumanLayer's root file is under sixty lines. They warn that adding narrow "hotfix" rules makes the agent more likely to ignore the whole file. OpenAI tried one big `AGENTS.md` and found that it crowded out the task and went stale. They now keep a file of about 100 lines that points to a `docs/` folder, which the agent reads only when it needs it. (Kyle, Lopopolo)

**4. Keep each lesson in the cheapest form that stops it from happening again.** Every's capture step tries a test or lint rule first, then a written coding standard, and writes a longer note only for what neither can hold. HumanLayer: "Never send an LLM to do a linter's job." OpenAI writes custom lint messages that tell the agent how to fix the problem. In Power BI, Buhler's hooks block any new measure that has no description, display folder or format string. (Klaassen and Chow, Kyle, Lopopolo, Buhler)

**5. Capture right after the work, and only what is not obvious.** Every records a lesson when the work is done and the context is still fresh. It writes only lessons that the code does not already show, that will stay true, and that would be costly to forget. If the same problem comes back although a note exists, the note did not work, and the lesson moves up to a stronger form such as a check. (Klaassen and Chow)

**6. Rules go stale, so clean them up on a schedule.** OpenAI used to spend every Friday cleaning up "AI slop". Now background agents scan for deviations and open small fix-up pull requests. Every's refresh decides for each note whether to keep, update, merge, replace or delete it: "Captures add docs. A refresh keeps the set lean." (Lopopolo, Klaassen and Chow)

**7. Taste can be written down, but judgement still needs a person.** Every asks teams to write their taste into the rules instead of passing it on in reviews. Buhler's report design skill turns design taste into checkable rules, such as equal spacing, theme colours and one question per page. It admits that "subjective evaluation is difficult for AI", so it adds a screenshot review loop. Böckeler notes that harnesses can only go so far, and should direct human input to where it matters most. (Klaassen, Buhler, Böckeler)

## Where sources disagree

**Append or curate.** Osmani and Every's guide encourage adding a note after each mistake. HumanLayer warns that this kind of appending is why agents learn to ignore the file. Every's own plugin writes most lessons to a separate folder instead of the main file.

**Who writes the rules.** OpenAI has the agent write every fix, including its own instructions. HumanLayer says never to auto-generate the main file and to think carefully about every line. Buhler sits in between: his context files are "human-written and revised by Claude Code after iterative use".

**Archive or delete.** Osmani suggests moving outdated notes to an archive file. Every deletes them and relies on git history, because archives clutter search.

**A note on bias.** OpenAI sells Codex, and Böckeler points out its vested interest. Every sells the compound engineering plugin. Buhler's project is part of Tabular Editor.

## Recommendations

Points marked *(ours)* are our own suggestions. The rest come from the sources.

1. **Start with one short root file that is a map.** Say what the model and report are for, where the standards live and how to check the work. (Kyle, Lopopolo)
2. **Write two standards files, one per job, and load each only when it applies.** The semantic model file covers naming, descriptions, display folders and format strings. The visuals file describes the gold standard report. (Kyle) Point to the gold standard report itself instead of describing it in prose. *(ours)*
3. **End each refactoring session by asking what you had to correct twice.** Have the agent propose one line for it, or an edit to an existing line. (Hashimoto, Osmani) Accept or reject the line in the pull request, like any other change. *(ours)*
4. **Turn rules that can be checked into checks.** Missing descriptions, missing format strings and naming patterns suit hooks or Tabular Editor's Best Practice Analyzer rules. (Buhler, Klaassen and Chow) Delete the written rule once a check covers it. (Klaassen and Chow)
5. **For visuals, use an objective checklist and screenshot review, and keep the final look for yourself.** (Buhler, Böckeler)
6. **Clean up the rules on a schedule.** Remove rules a check now covers, merge duplicates and drop rules that no longer apply. (Lopopolo, Klaassen and Chow) Once a month is a good start. *(ours)*
7. **Keep the rules in git next to the project files.** Then every change to a rule is reviewed and can be undone. (Lopopolo)

## Sources

- Mitchell Hashimoto, [My AI Adoption Journey](https://mitchellh.com/writing/my-ai-adoption-journey) (2026): the simplest loop, where each agent mistake becomes a rule or a tool.
- Addy Osmani, [Self-Improving Coding Agents](https://addyosmani.com/blog/self-improving-agents/) (2026): how to structure a learnings file, and how to keep it from growing too large.
- Kyle (HumanLayer), [Writing a good CLAUDE.md](https://www.humanlayer.dev/blog/writing-a-good-claude-md) (2025): why the main file must stay short, loading detail only when needed, and leaving style to linters.
- Ryan Lopopolo (OpenAI), [Harness engineering: leveraging Codex in an agent-first world](https://openai.com/index/harness-engineering/) (2026): the main file as a map, rules enforced by custom lints, and scheduled cleanup agents.
- Birgitta Böckeler, [Harness Engineering - first thoughts](https://www.martinfowler.com/articles/exploring-gen-ai/harness-engineering-memo.html) (2026): an outside reading of the OpenAI post, its limits and its cost.
- Kieran Klaassen (Every), [Compound Engineering](https://every.to/guides/compound-engineering) (undated): the plan, work, review, compound loop, and writing taste into the system.
- Kieran Klaassen and Trevin Chow, [`ce-compound` skill documentation](https://github.com/EveryInc/compound-engineering-plugin/blob/main/docs/guides/ce-compound.md) (undated): what is worth capturing, in which form, and how to keep notes current.
- Kurt Buhler, [power-bi-agentic-development](https://github.com/data-goblin/power-bi-agentic-development) (2026): Power BI skills and hooks, including a report design rule set with a quality gate.
