---
title: One workspace, many repos
date: 2026-12-14T10:15:00+01:00
description: What five practitioners and the Claude Code and VS Code docs say about giving a coding agent the context of several separate repositories in one session, and where its rules should live.
---

**TL;DR:** Without a monorepo, the usual answer is a parent folder that holds all repos, with the agent started there and a short rules file at each level. Adding repos to a session is not the same as loading their rules, so check what actually loads. Shared standards should live in one versioned place, not as copies in every repo.

## Key insights

**1. Shared rules belong in a parent folder, because the agent reads upward.** Claude Code reads the `CLAUDE.md` in the folder where it starts and in every folder above it. It reads a subfolder's file only when it works on files there. Japhet relies on this: start in any repo below a shared parent folder, and the parent's rules come along. Starting in the parent folder itself gives access to every repo, with each repo's rules loaded when needed. (Claude Code docs, Japhet)

**2. Rules work best in layers, each adding only what the others lack.** Japhet uses three: the whole organisation, a team or product, and the single repo. Gray uses a similar split: personal preferences in the home folder, the employer's conventions in a work folder, and the current repo's state in the repo. The root file is read in every session, so both keep it short. (Japhet, Gray)

**3. The parent folder can be a small repo of its own.** Japhet calls it a bootstrap repo. It holds no code, only the rules files, a manifest of all repos with a one-line description each, and scripts that run across them. The other repos are cloned inside it but ignored by its git. Japhet stopped listing repos in the rules files because such lists go stale, and points to the manifest instead. (Japhet)

**4. Adding a repo to a session does not load its rules.** Repos added with `--add-dir` give Claude Code access to their files, but their `CLAUDE.md` loads only if an environment variable is set. Repos added through the `additionalDirectories` setting never load it. Keima found that Claude Code on the web sets that variable by default, so the same setup behaves differently there. In VS Code, which files load depends on the agent you select, and some lookups are off by default. (Claude Code docs, VS Code docs, Keima)

**5. Only instructions travel up the folder tree, not settings.** Claude Code does not inherit `.claude/settings.json` from parent folders. mk668a lists what breaks when each repo's `.claude/` folder is copied up into the parent: hooks run in the wrong folder, one repo's deny rule blocks every other repo, and environment values collide. The tool mk668a built instead runs a separate Claude Code session inside each repo and lets the parent session hand out the work. (Claude Code docs, mk668a)

**6. Copies of shared rules drift, and links break.** Gray first linked a shared rules folder into each repo with a setup script. Paths moved, and broken links later turned up in every repo. Gray now keeps all rules in one dotfiles repo that wires them up per machine. Claude Code's docs offer user-level rules, which apply to every project on the machine, and plugins for skills that need their own versions across repos. Waselnuk suggests one short baseline file in a template repo, with a bot that opens a pull request in every repo when it changes. (Gray, Claude Code docs, Waselnuk)

**7. Secrets and work in progress do not belong in shared files.** Gray splits each level into committed files and ignored files. Account IDs and the state of the current ticket stay local, while reusable patterns are committed. (Gray)

## Where sources disagree

**Where to start the session.** Japhet and Gray start in the repo they work on and get the shared layers from the folders above. mk668a starts in the parent folder and hands each task to a separate session inside the right repo, so that its hooks and permissions stay intact.

**Where shared rules live.** Japhet keeps them in a bootstrap repo the team shares. Gray keeps them in personal dotfiles. Waselnuk copies a baseline into every repo with a bot.

**How far files go.** Waselnuk argues that at hundreds of repos, files cannot say who owns what or why a decision was made, and that a central context layer over all repos is needed. Unblocked, where Waselnuk works, sells such a layer.

## Recommendations

Points marked *(ours)* are our own suggestions. The rest come from the sources.

1. **Create a small workspace repo as the parent folder.** Clone the model and report repos inside it, ignored by its git, and keep a manifest with one line per repo. (Japhet)
2. **Keep the root file to a map and the rules that apply everywhere.** (Japhet, Gray) Put the semantic model and report standards in separate rules files that load only for matching paths. (Claude Code docs) In Power BI projects, patterns such as `**/*.SemanticModel/**` and `**/*.Report/**` fit. *(ours)*
3. **Give each repo a short file of its own for its quirks.** For example, which model it is, its exceptions and how to validate it. (Japhet)
4. **Start in the parent folder for work across repos, and in one repo for work inside it.** (Claude Code docs) In VS Code, open that folder as a normal folder rather than adding repos to a multi-folder workspace, so you do not depend on how each agent handles several folders. *(ours)*
5. **Test what loads.** Put a different code word in each rules file and ask the agent to list the codes it knows. (Keima) Repeat after changing tools or settings. *(ours)*
6. **Keep personal habits in your user-level file, and workspace IDs or secrets in ignored files.** (Gray)
7. **Package the standards as a plugin once they settle.** Then every machine and teammate gets the same version. (Claude Code docs)

## Sources

- Anthropic, [How Claude remembers your project](https://code.claude.com/docs/en/memory) and [Set up Claude Code in a monorepo or large codebase](https://code.claude.com/docs/en/large-codebases) (2026): which rules files load from where, and what `--add-dir` does and does not load.
- Microsoft, [Custom instructions reference](https://code.visualstudio.com/docs/agents/reference/custom-instructions-reference) (2026): which instruction files each agent in VS Code reads, and the settings that control it.
- Karun Japhet, [Structuring Claude Code for Multi-Repo Workspaces](https://dev.to/javatarz/structuring-claude-code-for-multi-repo-workspaces-4147) (2026): a bootstrap repo with three layers of rules and a repo manifest.
- Glenn Gray, [How I Manage Claude Code Context Across 20+ Repositories](https://dev.to/tallgray1/how-i-manage-claude-code-context-across-20-repositories-5b16) (2026): personal, organisation and project layers from dotfiles, and why linked copies broke.
- mk668a, [Run Claude across all your repos from one session](https://dev.to/mk668a/run-claude-across-all-your-repos-from-one-session-without-merging-anyones-claude-36j2) (2026): what breaks when repo settings are merged, and running one session per repo instead.
- Keima (Classmethod), [Connecting Multiple Repositories in Claude Code on the Web](https://dev.classmethod.jp/en/articles/claude-code-web-multiple-repositories/) (2026): a code-word test of which rules files load with several repos.
- Brandon Waselnuk (Unblocked), [Context Engineering Across Hundreds of Repos](https://getunblocked.com/blog/context-engineering-across-hundreds-of-repos/) (2026): five steps from a shared baseline file to a central context layer.
