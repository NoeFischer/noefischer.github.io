---
title: Working while Copilot works
date: 2026-12-14T15:50:00+01:00
description: What practitioners and the VS Code docs say about using the time an agent runs, from one background task to several GitHub Copilot sessions in separate worktrees.
---

**TL;DR:** The idle time is real, but more agents do not fix it on their own: the limit is how much you can review, not how much agents can write. Practitioners suggest a background agent on a clear task while you do your own focused work, and checking on it when you choose. In VS Code, run each parallel Copilot task in its own worktree and use the Inbox to see which session needs you.

## Key insights

**1. The bottleneck moves from writing code to reviewing it.** Osmani writes that "your cognitive bandwidth doesn't parallelize": starting an agent is cheap, but checking and merging its work is not. Adding agents only grows the queue in front of review. Zhao, who runs more than ten agents, comes to the same point: "The bottleneck became me." (Osmani, Zhao)

**2. The right number of agents is the number you can review properly.** Osmani puts it at "a low single digit" for most people, and at three to five in his earlier post. Khordoo runs three to four. Hashimoto runs one background agent at a time and does not yet want more. (Osmani, Khordoo, Hashimoto)

**3. Give background agents the work you are confident about, and keep the hard work yourself.** Hashimoto hands off the "slam dunks", issues an agent will almost certainly solve, and does his own deep work meanwhile. Osmani splits work into two piles: isolated tasks that only need you at the final gate, and work where "the judgement is the work", such as a strange bug or a design. He calls parallelizing the second pile "the big mistake". (Hashimoto, Osmani)

**4. You decide when to look, not the agent.** Hashimoto turns off agent desktop notifications because "context switching is very expensive", and checks in during natural breaks. Osmani advises reviewing several agents' output in one sitting and giving agents "a long leash", since you "never reload the context perfectly" when you come back to one. (Hashimoto, Osmani)

**5. Separate chats do not mean separate files.** The VS Code docs warn that chats in the same folder can change the same files. For parallel tasks they recommend one Git worktree per task, started from the same known-good commit. Khordoo's rule is "One task = One branch = One Git worktree = One terminal = One agent session". (VS Code docs, Khordoo)

**6. Write a short brief for each task before you delegate.** The VS Code guide asks for the outcome, the files the agent may edit, acceptance criteria, behavior to keep, what is out of scope, and how to validate. If two tasks need the same shared change, finish that change first. Hashimoto likewise splits work into "separate clear, actionable tasks" and gives the agent a way to verify its own work. (VS Code docs, Hashimoto)

**7. Knowing which agent needs you is the hard part.** Zhao checks tabs by hand and keeps asking whether each agent is working, finished, waiting or stuck. The Agents window in VS Code has an Inbox mode that collects questions, approvals, errors and finished responses, apart from sessions that are still working. By default VS Code shows an OS notification when a session needs input or a response arrives, but only when its window is not focused. (Zhao, VS Code docs)

**8. A finished session is a handoff, not a result.** The VS Code guide says to review each task on its own, run its checks in its worktree, then merge one branch at a time and test again. Passing tests in each worktree do not prove the combined change works. Osmani warns that busy is not the same as productive. (VS Code docs, Osmani)

## Where sources disagree

**How many agents.** Hashimoto runs one and says he does not want to run agents "for the sake of running agents". Zhao runs more than ten and looks for better tracking. Osmani and Khordoo land at three to five.

**Notifications.** Hashimoto turns them off. VS Code turns them on by default when its window is not focused, and its Inbox is built around surfacing input requests.

**Built-in or manual worktrees.** The VS Code docs use the Agents window's **New Worktree** option. Khordoo creates worktrees by hand, and says Claude Code's built-in worktree support "locks you into their ecosystem".

## Recommendations

Points marked *(ours)* are our own suggestions. The rest come from the sources.

1. **Before starting a session, ask which pile the task is in.** Delegate clear tasks with a known check. Keep design and odd bugs for yourself, and use the wait for that work. (Osmani, Hashimoto)
2. **Start with one background session, then add a second.** Stop adding when reviews start to feel shallow. (Osmani, Hashimoto)
3. **Use the Copilot harness and one worktree per task.** Commit first, since uncommitted files are not copied. Confirm each session's worktree and branch before it edits. (VS Code docs)
4. **Write the brief into the prompt.** Use the VS Code template: outcome, allowed files, acceptance criteria, out of scope, validation, and "do not commit". (VS Code docs) For a semantic model or report, name the one table, measure or page the task may touch. *(ours)*
5. **Turn on Inbox mode and decide on notifications.** Enable `sessions.list.inboxEnabled`. Set `chat.notifyWindowOnConfirmation` and `chat.notifyWindowOnResponseReceived` to `off` if pop-ups pull you out of focused work. (VS Code docs, Hashimoto)
6. **Review in batches at fixed points.** For example, check the Inbox after each block of your own work, then review and merge one branch at a time. (Osmani, VS Code docs)
7. **Start a slow task before a meeting or the end of the day.** Hashimoto blocks the last 30 minutes of each day for this. Copilot harness sessions keep running after you close the editor window, as long as VS Code itself stays open. (Hashimoto, VS Code docs)

## Sources

- Mitchell Hashimoto, [My AI Adoption Journey](https://mitchellh.com/writing/my-ai-adoption-journey) (2026): one background agent, end-of-day agents, and notifications turned off.
- Addy Osmani, [The Orchestration Tax](https://addyosmani.com/blog/orchestration-tax/) (2026): why review, not generation, limits parallel agents.
- Addy Osmani, [The Code Agent Orchestra](https://addyosmani.com/blog/code-agent-orchestra/) (2026): worktrees, file ownership and three to five agents.
- Zhao KK, [I Ran 10+ AI Coding Agents in Parallel. The Bottleneck Wasn't the AI.](https://dev.to/kikakkz/i-ran-10-ai-coding-agents-in-parallel-the-bottleneck-wasnt-the-ai-12e3) (2026): the cost of tracking which agent needs you.
- Mahmood Khordoo, [How I Run Multiple Coding Agents in Parallel Using Git Worktrees](https://dev.to/mahmood_khordoo_20b3f5980/how-i-run-multiple-coding-agents-in-parallel-using-git-worktrees-342d) (2026): a manual worktree and terminal setup in VS Code.
- Microsoft, [Delegate two tasks without mixing their changes](https://code.visualstudio.com/docs/agents/guides/delegate-two-tasks), [Work with agents in worktrees](https://code.visualstudio.com/docs/agents/run/worktrees) and [Choose an agent harness](https://code.visualstudio.com/docs/agents/run/agent-harnesses) (2026): task briefs, worktree isolation, merging, and sessions that outlive the window.
- Microsoft, [Organize and triage agent sessions](https://github.com/microsoft/vscode-docs/blob/main/docs/agents/run/sessions/organize-sessions.md) and [AI settings reference](https://github.com/microsoft/vscode-docs/blob/main/docs/agents/reference/ai-settings.md) (2026): Inbox mode and notification settings.
