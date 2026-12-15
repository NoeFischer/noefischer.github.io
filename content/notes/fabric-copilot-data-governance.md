---
title: Data governance for Copilot agents on Microsoft Fabric
date: 2026-12-15T12:30:00+01:00
description: How the Fabric permission model and GitHub Copilot Business controls decide what an agent can query, and a simple setup that keeps it safe.
---

**TL;DR:** When GitHub Copilot queries Microsoft Fabric through an MCP server, it acts with the identity it is given, usually the signed-in person, so it can read and change whatever that identity can. The safe setup is decided in Fabric, not in Copilot: agents only reach real data through a Viewer role, OneLake security and curated views, and every query is approved and logged. Copilot's own policies decide which servers may run, but they do not protect data.

## Key insights

### Permission model

**1. The agent queries with the rights of the identity behind it.** The Fabric Data Warehouse MCP server "uses the signed-in user's identity" and exposes one tool, `executeSQL`, which can also run `CREATE`, `DROP` or `DELETE`. A published Fabric data agent accepts a user or a service principal token. Datrick notes that with a service principal, every user works through its fixed permissions. (Microsoft, Datrick)

**2. Admin, Member and Contributor roles are not bound by OneLake security.** OneLake security is deny by default and can limit rows and columns. But workspace Admins, Members and Contributors "retain access through their Write permission". Microsoft's advice is to give data consumers only the Viewer role, or share a single item. (Microsoft)

**3. The SQL endpoint mode decides which rules apply.** New SQL analytics endpoints start in delegated mode. They then read OneLake as the item owner and apply only SQL `GRANT`s, row-level security and masking. OneLake roles apply only after an Admin or Member switches the endpoint to user's identity mode. (Microsoft)

### Querying

**4. Read-only must come from the database, not from the prompt or a server flag.** DeployHQ calls a `SELECT`-only role the guardrail "the database itself enforces". Mauricio lists read-only wrappers that failed. A reference Postgres MCP server ran `COMMIT; DROP SCHEMA public CASCADE` because the role underneath could. In one talk, 18 of 19 "read-only" SQL MCP servers were bypassed. (DeployHQ, Mauricio)

**5. Read-only is the floor, not the design.** A read-only query can still return other tenants' rows, expose sensitive columns or scan a whole warehouse. Jack M gives the agent curated views only, with row-level security, row caps, timeouts and cost budgets. CC Conceptualise puts row and column rules in the platform: "The model must never be the security boundary." (Jack M, CC Conceptualise)

### Copilot controls

**6. Copilot's policies govern which tools run, not which data they see.** Content exclusion "is not a filesystem security boundary" and is "not guaranteed to be respected by third-party MCP servers". The "MCP servers in Copilot" policy is off by default for Business and Enterprise. An allowlist in the enterprise managed settings file matches server URLs and users cannot override it. A custom registry matches names only and can be bypassed. (GitHub)

**7. Query results leave Fabric, so the whole data path needs review.** A data agent's answers "might be sent outside of Fabric's compliance boundary" under the MCP client's terms. Sessions record prompts, tool calls and responses, and cloud sessions run through Actions are visible by default to anyone with access to the repository. Datrick concludes that a Fabric permission review "alone does not approve the full data flow". CC Conceptualise logs every generated query. (Microsoft, GitHub, Datrick, CC Conceptualise)

### Prompt injection

**8. Private data, untrusted content and a way out make a leak possible.** Sietsma, building on Willison's "lethal trifecta", says LLMs cannot tell instructions from data. He advises splitting tasks so each one lacks one of the three, and approving tool calls step by step. CC Conceptualise calls an over-privileged identity "a prompt-injection amplifier". Microsoft asks for approval of each `executeSQL` call. (Sietsma, CC Conceptualise, Microsoft)

## Where sources disagree

**Whose identity the agent should use.** Microsoft's warehouse server runs as the signed-in user, and Datrick notes that user tokens keep per-user row and column rules. CC Conceptualise wants a dedicated, read-only agent identity. Jack M wants both: a restricted role plus the caller's identity.

**Whether developers can be Contributors on real data.** Singh gives developers Contributor and says Copilot "inherits the security of the data", so row-level security keeps AI safe. Microsoft's docs say Contributors are not bound by OneLake security roles.

**How much server-side read-only modes help.** DeployHQ adds a read-only flag as a second layer behind the role. Mauricio's cases show such modes failing.

**A note on bias.** Microsoft and GitHub describe their own products. Datrick, CC Conceptualise and MyData Insights sell Fabric consulting. DeployHQ and Vericto, which published Mauricio's post, sell tooling.

## Recommendations

Points marked *(ours)* are our own suggestions. The rest come from the sources.

1. **Split Fabric into two zones.** In a dev workspace with sample or masked data, developers can be Contributors and agents can read and write. In workspaces with real data, people who use agents get Viewer or item sharing only. (Microsoft) "No Contributor on real data" is the core rule. *(ours)*
2. **Secure real data in OneLake.** Switch SQL endpoints to user's identity mode, define OneLake roles per Entra group, and hide personal data with row and column security. (Microsoft, Singh)
3. **Give agents curated views or a published data agent, not raw tables.** (Jack M, Microsoft)
4. **Allow only the Fabric MCP servers you approve.** Turn on the MCP policy, then allowlist the Fabric endpoint URLs in the managed settings file. Without an enterprise account, use "Registry only", which users can bypass by editing config files. (GitHub)
5. **Approve every query and log it.** Never auto-approve tools on real data; make changes through reviewed code. (Microsoft, CC Conceptualise, DeployHQ) Keep issues, web pages and email out of sessions with real data. (Sietsma)
6. **Keep real data away from the cloud agent and shared logs.** Give the Copilot cloud agent only the dev zone, and keep sessions with query results private. *(ours)*
7. **Start small and test the boundary.** Pilot one domain, one client and one identity on non-sensitive tables. (Datrick, CC Conceptualise) As the agent's identity, try an `UPDATE`, a `DROP` and a read of a hidden column. All three must fail. (DeployHQ)

## Sources

- Microsoft, [Permission model](https://learn.microsoft.com/en-us/fabric/security/permission-model) (2025): workspace roles, item permissions, compute permissions and OneLake security, and how they combine.
- Microsoft, [OneLake security roles, permissions, and scopes](https://learn.microsoft.com/en-us/fabric/onelake/security/data-access-control-model) (2026): deny by default, row and column security, and which roles bypass them.
- Microsoft, [OneLake security for SQL analytics endpoints](https://learn.microsoft.com/en-us/fabric/onelake/security/sql-analytics-endpoint-onelake-security) (2026): user's identity mode versus delegated mode, and the default.
- Microsoft, [Best practices for OneLake security](https://learn.microsoft.com/en-us/fabric/onelake/security/best-practices-secure-data-in-onelake) (2025): least privilege, Viewer plus OneLake roles, and a primary secured workspace.
- Microsoft, [Fabric Data Warehouse MCP server](https://learn.microsoft.com/en-us/fabric/data-warehouse/data-warehouse-mcp-server) (2026): Copilot running T-SQL as the signed-in user, with approval and least privilege.
- Microsoft, [Data agent as Model Context Protocol server](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-mcp-server) (2026): a curated question-answering tool, its identities, and the compliance boundary warning.
- GitHub, [Content exclusion for GitHub Copilot](https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/content-exclusion) (undated): what content exclusion covers, and why it is not a security boundary.
- GitHub, [MCP server usage in your company](https://docs.github.com/en/copilot/concepts/enterprise/mcp-management) (undated): the MCP policy, and managed settings allowlists versus registries.
- GitHub, [Extending GitHub Copilot Chat with MCP servers](https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/customize-copilot/extend-copilot-with-tools-and-context/extend-copilot-chat-with-mcp) (undated): the MCP policy is off by default for Business and Enterprise.
- GitHub, [MCP private registry enforcement](https://docs.github.com/en/copilot/reference/enterprise-administrators/mcp-private-registry-enforcement) (undated): name-based matching and how users can bypass it.
- GitHub, [Customizing or disabling the firewall for GitHub Copilot](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-the-firewall) (undated): exfiltration limits for the cloud agent, and what the firewall does not cover.
- GitHub, [About GitHub Copilot session data](https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/session-data) (undated): what sessions record, where, and who can see them.
- Datrick, [Microsoft Fabric Data Agent MCP Server Implementation and Security Assessment](https://datrick.com/microsoft-fabric-data-agent-mcp-server-implementation-security-assessment) (2026): user versus service principal tokens, the full data path, and a bounded pilot.
- CC Conceptualise, [Real-Time AI with Fabric Eventhouse and the MCP Connector](https://conceptualise.de/en/blog/fabric-eventhouse-mcp-real-time-ai) (2026): a dedicated read-only agent identity, security in the platform, and logging every query.
- Amit Kumar Singh (MyData Insights), [Securing a Microsoft Fabric Estate](https://mydatainsightspvtltd.com/blog/securing-microsoft-fabric-rbac-rls-ols) (2026): four security layers, Entra groups, and least privilege in practice.
- Korny Sietsma, [Agentic AI and Security](https://www.martinfowler.com/articles/agentic-ai-security.html) (2025): the lethal trifecta, splitting tasks, and keeping a person in the loop.
- Jack M, [Text-to-SQL Guardrails](https://dev.to/jackm-singularity/text-to-sql-guardrails-build-an-ai-data-assistant-that-cannot-leak-or-melt-your-warehouse-5c8j) (2026): why read-only is not enough, curated views, and two identities.
- DeployHQ, [How to Let AI Query Your Database Without Deleting It](https://dev.to/deployhq/how-to-let-ai-query-your-database-without-deleting-it-read-only-guardrails-for-claude-code-7j3) (2026): read-only roles, testing them, and changes through pipelines.
- Mauricio (Vericto), [AI agents with database access: 13 documented cases](https://dev.to/vericto/ai-agents-with-database-access-13-documented-cases-and-the-controls-that-stop-them-1dol) (2026): read-only modes that failed, and why the role underneath matters.
