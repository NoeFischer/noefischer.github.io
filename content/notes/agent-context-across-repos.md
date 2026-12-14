---
title: One workspace, many repos
date: 2026-12-14T10:15:00+01:00
description: What three practitioners and the VS Code and GitHub docs say about giving GitHub Copilot the context of several separate repositories in one VS Code window, and where its instructions should live.
---

**TL;DR:** With GitHub Copilot in VS Code, the usual answer is a multi-root workspace: one `.code-workspace` file that opens every repo, plus a small repo that holds only the shared Copilot files. Each repo keeps a short instructions file of its own. Which files Copilot reads depends on the harness and the surface, so check what actually loads.

## Key insights

**1. A multi-root workspace puts every repo in front of Copilot in one window.** Bradshaw's team lists more than 15 repos in one `.code-workspace` file. Search then finds a message type across producers and consumers, and Copilot sees both sides of a contract at once. Westgaard calls this the cheapest path and the one to try first, and says it works at two to five closely linked repos. (Bradshaw, Westgaard)

**2. Shared conventions can live in a repo that holds only Copilot files.** Bradshaw's shared repo has no code. It holds a `.github/copilot-instructions.md`, path instructions, skills, custom agents, prompt files and hooks, and is added as a folder in the workspace. The workspace file lives in that repo too, and is updated in the same pull request that adds a new repo. Westgaard reports several teams using the same pattern. (Bradshaw, Westgaard)

**3. The shared instructions file works best as a routing table.** Bradshaw's file describes the architecture, lists cross-repo conventions and the available skills, and points to each repo's own instructions. Each repo's file holds its build commands, conventions and known pitfalls. Bradshaw warns that very large files can hit context limits, so the shared file is "a routing table, not an encyclopedia". (Bradshaw)

**4. The harness decides which files load, not the model.** In the Copilot harness, project rules go in `.github/copilot-instructions.md` or `AGENTS.md`, and rules for some paths go in `.github/instructions/*.instructions.md` with an `applyTo` pattern. Personal rules go in `~/.copilot/copilot-instructions.md`. The older Local harness has extra settings such as parent repository discovery, but it will be removed by February 2027. The `chat.instructionsFilesLocations` setting still adds folders, but Copilot CLI and the Copilot app do not read editor settings. (VS Code docs)

**5. Copilot in VS Code combines instruction files without an order.** The docs say there is no precedence between user and repository files in VS Code, so the advice is to avoid rules that contradict each other. Only Copilot Chat on github.com has an order: personal, then repository, then organization. (VS Code docs, GitHub docs)

**6. Organization instructions do not reach Copilot Chat in VS Code.** Owners of organizations on Copilot Business or Enterprise can set them on GitHub. GitHub's support table lists them for chat, the cloud agent and code review on github.com, but not for Copilot Chat in VS Code. The VS Code docs warn not to assume that signing in makes them available to every harness. (GitHub docs, VS Code docs)

**7. Spaces and MCP widen context beyond the editor, with limits.** A Copilot Space gathers whole repos, files, issues and notes for chat on github.com. It searches attached repos rather than loading them, and only sees the main branch. In the IDE, a Space is reached through the GitHub MCP server, and repository sources are not supported there. The cloud agent works in one repo, and Westgaard describes giving it read access to sibling repos through an MCP server and a token. (Westgaard, GitHub docs)

**8. Every hand-kept list drifts.** Westgaard notes that the workspace folders, the Space sources and the token scope are all lists someone writes from memory, and nothing warns when they go stale. Japhet stopped listing repos in rules files for the same reason and points to a single manifest instead. Bradshaw keeps drift down by changing instructions in the same pull request as the convention. (Westgaard, Japhet, Bradshaw)

## Where sources disagree

**Whether the shared file loads by itself.** Bradshaw says VS Code picks up the shared repo's instructions automatically because it is a workspace folder. The VS Code docs give no rules for multi-root workspaces and say that saving a file does not prove the agent uses it.

**Overrides or a merge.** Bradshaw describes repo files as overriding the shared defaults, like `.editorconfig`. The docs say Copilot combines them with no order.

**Curate or derive.** Bradshaw maintains the lists by hand and calls it a few minutes per pull request. Westgaard argues they should be generated from a dependency graph. Westgaard builds a product that does this.

## Recommendations

Points marked *(ours)* are our own suggestions. The rest come from the sources.

1. **Create a shared repo with only Copilot files and the `.code-workspace` file.** List every model and report repo in it. (Bradshaw)
2. **Keep its `copilot-instructions.md` to a map of the repos and the rules that apply everywhere.** (Bradshaw) Put semantic model and report standards in separate `.instructions.md` files with `applyTo` patterns such as `**/*.SemanticModel/**` and `**/*.Report/**`. *(ours)*
3. **Give each repo a short file of its own.** Say which model it is, its exceptions and pitfalls, and how to validate a change. (Bradshaw)
4. **Check what loads.** Start a new chat with the Copilot harness and look at the References section, or at the Agent Debug Logs. (VS Code docs) Do this once from a file in each repo, since multi-root loading is not documented. *(ours)*
5. **Use the Copilot harness and its native folders.** Avoid settings that only the Local harness or the editor reads. (VS Code docs)
6. **Keep personal habits in `~/.copilot/copilot-instructions.md`.** Do not count on organization instructions for your standards in VS Code. (VS Code docs, GitHub docs)
7. **Update the workspace file and the rules in the same pull request as the change.** (Bradshaw) Once skills and agents settle, ship them as a plugin from a Git repo so every machine gets the same version. (VS Code docs)

## Sources

- Microsoft, [Custom instructions reference](https://code.visualstudio.com/docs/agents/reference/custom-instructions-reference), [Use custom instructions in VS Code](https://code.visualstudio.com/docs/agent-customization/custom-instructions) and [Choose an agent harness](https://code.visualstudio.com/docs/agents/run/agent-harnesses) (2026): which files each harness reads, how to verify them, and the end of the Local harness.
- Microsoft, [Agent plugins](https://code.visualstudio.com/docs/agent-customization/agent-plugins) (2026): installing shared skills, agents and instructions from a Git repo.
- GitHub, [Custom instructions for GitHub Copilot](https://docs.github.com/en/copilot/concepts/prompting-and-context/custom-instructions) and [Support for different types of custom instructions](https://docs.github.com/en/copilot/reference/custom-instructions-support) (2026): personal, repository and organization instructions, their order, and where each works.
- GitHub, [About GitHub Copilot Spaces](https://docs.github.com/en/copilot/concepts/context/spaces) and [Using GitHub Copilot Spaces in your IDE](https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/customize-copilot/extend-copilot-with-tools-and-context/use-copilot-spaces) (2026): what a Space can hold and what reaches the IDE.
- Chris Bradshaw (Arinco), [GitHub Copilot Multi-Repo Instructions](https://arinco.com.au/blog/github-copilot-multi-repo-instructions/) (2026): a shared Copilot repo and a multi-root workspace across more than 15 repos.
- Daniel Westgaard, [How to give GitHub Copilot cross-repo context today](https://dev.to/danielwe/how-to-give-github-copilot-cross-repo-context-today-1o1e) (2026): three ways to widen Copilot's context, and why their repo lists drift.
- Karun Japhet, [Structuring Claude Code for Multi-Repo Workspaces](https://dev.to/javatarz/structuring-claude-code-for-multi-repo-workspaces-4147) (2026): a repo manifest instead of repo lists in rules files.
