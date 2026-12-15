---
title: Feature workspaces for Copilot agents on Fabric
date: 2026-12-15T15:10:00+01:00
description: How branching out to a Fabric feature workspace works in practice, where real data can slip in, and a setup where agents only ever see fake data.
---

**TL;DR:** [Data governance for Copilot agents on Microsoft Fabric](/notes/fabric-copilot-data-governance/) lets agents write only in a dev zone with fake data. A Fabric feature workspace fits that zone: branching out copies item definitions from Git but never data. The risk is what the definitions point to, since shortcuts and the Default value set of a variable library come along and can reach real data.

## Key insights

### Setup

**1. Branching out copies definitions from the last commit, never data.** Branch out creates a Git branch and a workspace synced to it, with all items or only the ones you select plus their dependencies. A lakehouse arrives empty, because Git tracks its metadata but not tables or files. Anything not yet committed in the source workspace stays behind. (Microsoft, Neelakantam)

**2. An admin profile lets developers branch out without admin rights.** A workspace admin presets the role developers get, the admins of each new workspace, and its capacity. Fabric then creates the workspace "on the workspace admin's behalf", under the identity of the admin who last saved the profile. The feature is in preview. (Microsoft, Neelakantam)

### Data

**3. Shortcut definitions come along and can point at real data.** Shortcuts are stored in `shortcuts.metadata.json` and recreated from Git. External shortcuts keep the same targets in every stage unless remapped with a variable library. Shortcuts to external systems always use delegated authentication: they reach the target through a stored connection identity, not the person querying. (Microsoft)

**4. A new workspace starts with the Default value set.** Tim describes value sets as profiles, such as Test and Prod, and each workspace can have a different one active. The active value set is workspace state and "isn't stored in Git", so a newly imported library runs with Default. Whatever Default points to is what the feature workspace uses. (Tim, Microsoft)

**5. A deployment plan can seed data during branch-out.** A plan can run a notebook or pipeline before or after items deploy, including during branch-out. It is in preview, does not set up connections or workspace identities, and stops on failure without rolling back. (Microsoft)

### Workflow

**6. Workspace and branch sync both ways, and an update can drop local edits.** Singh's feature workspaces sync with their branch in both directions, and updates can be triggered through an API. Neelakantam found that accepting incoming changes during an update discards the conflicting edit in the workspace. After one update, an item outside the conflict still showed a change. (Singh, Neelakantam)

**7. Settings and role members do not follow a branch.** Settings from the source branch are not copied. OneLake role definitions are in Git, but member IDs are not, and members survive only where role names match. Every branch workspace also needs capacity. (Microsoft, Neelakantam)

## Where sources disagree

**How long a feature workspace lives.** Neelakantam creates one per change and deletes it after the merge. Singh keeps a long-lived feature workspace and branch per developer and merges dev back into it after each merge.

**What to automate.** Microsoft offers admin profiles, deployment plans and a workspace relation API. Neelakantam builds the team process only on the generally available parts, because those three are in preview.

**A note on bias.** Microsoft documents its own product. The three practitioners describe their own setups. Neelakantam's test ran once, on a trial capacity.

## Recommendations

Points marked *(ours)* are our own suggestions. The rest come from the sources.

1. **Make the Default value set the dev one.** Put dev and fake-data targets in Default, and keep Test and Prod as named sets that only tst and prod workspaces activate. (Microsoft, Tim) Then a forgotten setting fails safe. *(ours)*
2. **Keep shortcuts in branch workspaces on dev data only.** Remap per stage with a variable library. (Microsoft) Add a CI check that fails a pull request when `shortcuts.metadata.json` names a tst or prod workspace or storage account. *(ours)*
3. **Set up an admin profile on the dev workspace.** Developers get Contributor, a small admin group owns every branch workspace, and a dev capacity pays for them. (Microsoft) Pilot it while it is in preview. (Neelakantam)
4. **Seed fake data at branch-out.** Attach a deployment plan that runs the committed generator notebook, so every feature workspace starts with the same data. (Microsoft) *(ours)*
5. **Commit the dev workspace, then branch out per change with only the items you need.** (Neelakantam)
6. **Let Copilot change files, not the workspace.** Copilot edits the local clone and pushes; the workspace then updates from Git. Nobody edits the same items in the UI meanwhile, and every update ends with a Git status check. (Singh, Neelakantam) *(ours)*
7. **Delete the feature workspace after the merge.** (Neelakantam)

## Sources

- Microsoft, [Development process using branch workspace](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/branched-workspace) (2026): branch out, selective branching, deployment plans at branch-out, and limitations.
- Microsoft, [Branch workspace admin profiles in Microsoft Fabric](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/branch-workspace-admin-profile) (2026): letting developers branch out under a preset admin identity, role and capacity.
- Microsoft, [Lakehouse git integration and deployment pipelines](https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-git-deployment-pipelines) (2026): what Git tracks for a lakehouse, including shortcuts and OneLake roles.
- Microsoft, [OneLake security roles, permissions, and scopes](https://learn.microsoft.com/en-us/fabric/onelake/security/data-access-control-model) (2026): passthrough and delegated shortcuts.
- Microsoft, [Lifecycle Management of the Microsoft Fabric Variable library](https://learn.microsoft.com/en-us/fabric/cicd/variable-library/variable-library-cicd) (2026): the active value set is workspace state and starts as Default.
- Microsoft, [What is a deployment plan in Microsoft Fabric?](https://learn.microsoft.com/en-us/fabric/cicd/deployment-plan/deployment-plan-overview) (2026): running notebooks and pipelines around a deployment.
- Sai Prudhvi Neelakantam, [Fabric Branch Workspaces: Ready for Team Git?](https://dev.to/geekindata/fabric-branch-workspaces-ready-for-team-git-38g7) (2026): a tested branch, commit, merge and update loop, with what is still in preview.
- Ajit Singh, [Implementing Enterprise-Grade CI/CD for Microsoft Fabric](https://medium.com/@ajit.iter06/implementing-enterprise-grade-ci-cd-for-microsoft-fabric-a-technical-deep-dive-8e019e4b3833) (2026): long-lived feature workspaces per developer, and pipeline-only deployments to UAT and prod.
- Tim, [Tips & Tricks for Fabric Variable Libraries](https://medium.com/@TimsMind/tips-tricks-for-fabric-variable-libraries-330944f43d86) (2025): value sets as environment profiles, and how they look in Git.
