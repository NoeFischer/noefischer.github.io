---
title: Data governance for Copilot agents on Microsoft Fabric
date: 2026-12-15T12:30:00+01:00
description: How the Fabric permission model and GitHub Copilot Business controls decide what an agent can query, and a simple setup for querying, test data, validation and admin rights.
---

**TL;DR:** When GitHub Copilot queries Microsoft Fabric through an MCP server, it acts with the identity it is given, usually the signed-in person, so it can do whatever that identity can. The safe setup is decided in Fabric, not in Copilot: agents reach real data only as Viewers behind OneLake security, admin rights are granted just in time, and agents build on synthetic data and read only validation results. Copilot's own policies decide which servers may run, but they do not protect data.

## Key insights

### Permission model

**1. The agent queries with the rights of the identity behind it.** The Fabric Data Warehouse MCP server "uses the signed-in user's identity" and its one tool, `executeSQL`, can also run `CREATE`, `DROP` or `DELETE`. A published Fabric data agent accepts a user or a service principal token. Datrick notes that with a service principal, every user works through its fixed permissions. (Microsoft, Datrick)

**2. Admin, Member and Contributor roles get past row, column and masking rules.** OneLake security is deny by default, but these roles "retain access through their Write permission". In a warehouse they have CONTROL and see unmasked data. Microsoft adds that anyone who can query can infer masked values by guessing, so masking is no boundary. (Microsoft)

**3. The SQL endpoint mode decides which rules apply.** New SQL analytics endpoints start in delegated mode: they read OneLake as the item owner and apply only SQL permissions. OneLake roles apply only after switching the endpoint to user's identity mode. (Microsoft)

**4. Admin rights can be granted just in time to the same account.** With PIM for Groups, people are eligible for a group, such as one that is Admin on a workspace, and activate membership when needed. Activation can require approval, MFA, a justification and a maximum duration. Apps can cache membership, so access may start late or outlast deactivation. (Microsoft)

### Querying

**5. Read-only must come from the database, and it is only the floor.** DeployHQ calls a `SELECT`-only role the guardrail "the database itself enforces". Mauricio lists read-only wrappers that failed, including a Postgres MCP server that ran `COMMIT; DROP SCHEMA public CASCADE`. Read-only queries can still expose sensitive columns or scan a whole warehouse, so Jack M adds curated views, row caps and cost budgets. (DeployHQ, Mauricio, Jack M)

### Copilot controls

**6. Copilot's policies govern which tools run, not which data they see.** Content exclusion "is not a filesystem security boundary" and is "not guaranteed to be respected by third-party MCP servers". The MCP policy is off by default for Business and Enterprise. An enterprise allowlist matches server URLs or commands; a custom registry matches names only and can be bypassed. (GitHub)

**7. Query results leave Fabric, so the whole data path needs review.** A data agent's answers "might be sent outside of Fabric's compliance boundary". Sessions record prompts, tool calls and responses. Datrick says a Fabric permission review "alone does not approve the full data flow", and CC Conceptualise logs every generated query. (Microsoft, GitHub, Datrick, CC Conceptualise)

### Prompt injection

**8. Private data, untrusted content and a way out make a leak possible.** Sietsma, building on Willison's "lethal trifecta", says LLMs cannot tell instructions from data, and advises splitting tasks and approving tool calls step by step. CC Conceptualise calls an over-privileged identity "a prompt-injection amplifier". The Copilot cloud agent's firewall does not cover other MCP servers. (Sietsma, CC Conceptualise, GitHub)

## Where sources disagree

**Whose identity the agent should use.** Microsoft's warehouse server runs as the signed-in user, which Datrick notes keeps per-user row and column rules. CC Conceptualise wants a dedicated read-only agent identity. Jack M wants both.

**Whether developers can be Contributors on real data.** Singh gives developers Contributor and says Copilot "inherits the security of the data". Microsoft's docs say Contributors get past OneLake roles and masking.

**A note on bias.** Microsoft and GitHub describe their own products. Datrick, CC Conceptualise and MyData Insights sell Fabric consulting. DeployHQ and Vericto, which published Mauricio's post, sell tooling.

## Recommendations

Points marked *(ours)* are our own suggestions. The rest come from the sources.

1. **Split Fabric into a dev zone and a real-data zone.** In dev, developers and agents may write. On tst and prod, everyone is Viewer by default. (Microsoft) The Copilot cloud agent only works in dev. *(ours)*
2. **Make admin rights on tst and prod just in time.** Assign one PIM group per environment as workspace Admin, with approval, MFA and a short duration. Run deployments under a service principal, and no agent sessions while elevated. (Microsoft) *(ours)*
3. **Hide personal data in OneLake, not with masking.** Use user's identity mode, roles per Entra group, and column-level security. (Microsoft, Singh)
4. **Without anonymized data, generate it.** The agent writes a committed generator with a fixed seed from the schema, run locally or in a feature workspace with no shortcuts to real data. Add edge cases from validation failures. *(ours)*
5. **Validate through a pipeline, not the agent.** The agent writes checks as code in a pull request; a pipeline runs them on tst and prod under a service principal. The agent reads only a results table with counts and keys. (DeployHQ, Jack M) *(ours)*
6. **Allow only approved MCP servers, and approve and log every query.** (GitHub, Microsoft, CC Conceptualise) Keep issues, web pages and email out of sessions with real data. (Sietsma)
7. **Start small and test the boundary.** Pilot one domain, client and identity. (Datrick, CC Conceptualise) As the agent's identity, an `UPDATE`, a `DROP` and a hidden column read must all fail. (DeployHQ)

## Sources

- Microsoft, [Permission model](https://learn.microsoft.com/en-us/fabric/security/permission-model) (2025): workspace roles, item permissions, compute permissions and OneLake security, and how they combine.
- Microsoft, [OneLake security roles, permissions, and scopes](https://learn.microsoft.com/en-us/fabric/onelake/security/data-access-control-model) (2026): deny by default, row and column security, and which roles bypass them.
- Microsoft, [OneLake security for SQL analytics endpoints](https://learn.microsoft.com/en-us/fabric/onelake/security/sql-analytics-endpoint-onelake-security) (2026): user's identity mode versus delegated mode, and the default.
- Microsoft, [Best practices for OneLake security](https://learn.microsoft.com/en-us/fabric/onelake/security/best-practices-secure-data-in-onelake) (2025): least privilege, Viewer plus OneLake roles, and a primary secured workspace.
- Microsoft, [Fabric Data Warehouse MCP server](https://learn.microsoft.com/en-us/fabric/data-warehouse/data-warehouse-mcp-server) (2026): Copilot running T-SQL as the signed-in user, with approval and least privilege.
- Microsoft, [Data agent as Model Context Protocol server](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-mcp-server) (2026): a curated question-answering tool, its identities, and the compliance boundary warning.
- Microsoft, [Dynamic Data Masking in Fabric Data Warehouse](https://learn.microsoft.com/en-us/fabric/data-warehouse/dynamic-data-masking) (2026): who sees unmasked data, and how masked values can be inferred.
- Microsoft, [Privileged Identity Management (PIM) for Groups](https://learn.microsoft.com/en-us/entra/id-governance/privileged-identity-management/concept-pim-for-groups) (2026): eligible group membership with approval, MFA, justification and time limits.
- Microsoft, [Activate your group membership or ownership in PIM](https://learn.microsoft.com/en-us/entra/id-governance/privileged-identity-management/groups-activate-roles) (2026): activation, and why apps may cache membership after it ends.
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
