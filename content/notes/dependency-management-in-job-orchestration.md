---
title: Dependency management in job orchestration
date: 2026-12-12
description: Six independent questions that describe how any orchestrator handles dependencies between data jobs.
---

An orchestrator does two things: it runs jobs, and it decides when they are allowed to run. The first part is mostly solved. The second part is dependency management, and it is where pipelines get slow, wrong or stuck. Most orchestrators can be compared without naming a single feature, by asking how they answer a small set of questions about dependencies.

A dependency is an edge between two things: a downstream run may only start once an upstream condition holds. Any edge raises six independent questions. What are its endpoints? Where do they live? How does the edge come to exist? Which instance of the upstream does it bind to? How is the condition checked? What happens when it does not hold? Those questions are the six axes below. A design choice answers exactly one of them, and together they cover the life of an edge from definition to failure.

## 1. Unit: what is depended on?

- **Task run.** "Run B after A succeeded." The edge connects processes. Simple to reason about inside one pipeline, but a successful task says nothing about which data it produced.
- **Data asset.** "Build the report after the orders table is updated." The edge connects data. The orchestrator now has to know which job produces which asset.
- **Partition of an asset.** "Build the report for 2026-12-11 after the orders partition for 2026-12-11 exists." The edge connects slices of data. This is the finest unit and the one that makes backfills and late data tractable.

The trade-off is bookkeeping versus precision. Task edges need no knowledge of data, and that is exactly their weakness: as Stephen Bailey argues in [Airflow's Problem](https://stkbailey.substack.com/p/airflows-problem), the hard question in a large data platform is how data assets affect each other, and a task graph does not answer it.

## 2. Scope: where do the endpoints live?

- **Within one pipeline.** Both ends are defined in the same graph and deployed together.
- **Across pipelines.** Both ends run in the same orchestrator but belong to separately deployed graphs.
- **Across systems or teams.** The upstream is produced somewhere the orchestrator does not control: another team's platform, a SaaS export, a file drop.

Each step outward removes guarantees. Inside a pipeline, the orchestrator sees both ends. Across systems, it sees only the downstream, and the dependency is only as reliable as the agreement with whoever owns the upstream. That agreement is what Chad Sanderson calls a data contract in [The Rise of Data Contracts](https://dataproducts.substack.com/p/the-rise-of-data-contracts): an explicit promise from producer to consumer, instead of an assumption buried in a schedule.

## 3. Declaration: how does the edge come to exist?

- **Explicit.** Someone writes the edge down: B depends on A.
- **Inferred.** The orchestrator derives the edge from code or lineage, for example by parsing which tables a query reads.
- **Implicit.** Nobody declares it. The edge exists only in timing: the report runs at 06:00 because the load usually finishes by 05:30.

Explicit edges are reliable but drift from reality when code changes and nobody updates the graph. Inferred edges stay in sync with the code but are only as good as the parser. Implicit edges cost nothing to create and are the main source of silent failures, because when the upstream is late nothing notices.

## 4. Mapping: which upstream instance does a run need?

- **Same period.** The run for day D needs the upstream partition for day D.
- **Window.** The run for day D needs a range, such as the last 7 days of upstream partitions.
- **Latest available.** The run takes whatever the newest upstream state is.

This axis decides what a backfill means. With same-period or window mappings, rerunning day D is well defined and repeatable, provided each run fully overwrites its own output partition. Maxime Beauchemin's [Functional Data Engineering](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a) makes this the core rule: treat partitions as immutable, overwrite them instead of mutating them, and recomputation becomes safe. "Latest available" is simpler to set up, but a rerun of last Tuesday silently uses today's data.

## 5. Satisfaction: how does the system learn the condition holds?

- **Assumed by time.** A clock schedule fires, and the upstream is assumed to be ready.
- **Pushed by the upstream.** The upstream signals completion, and the signal triggers the downstream.
- **Pulled by the downstream.** The downstream checks for the condition, by polling for a file, a partition or a status, until it holds.

Assumed readiness is the default, and it is only correct when the upstream is never late. Push is immediate and cheap, but requires the upstream to know about, or publish to, its consumers. Pull keeps the two sides decoupled, at the cost of polling and of deciding how long to wait. Bartosz Konieczny compares waiting on data with waiting on another job's completion in [Managing task dependencies: data or triggering?](https://www.waitingforcode.com/big-data-problems-solutions/managing-task-dependencies-data-triggering/read): checking for the data decouples the pipelines, while checking the upstream job's status enforces a strict order.

Note that satisfaction is independent of declaration. An explicit, declared edge can still be satisfied by a clock, and that combination is common and fragile.

## 6. Failure: what happens when the condition does not hold?

- **Wait.** Hold the downstream until the condition holds or a timeout expires.
- **Fail.** Stop the downstream and alert.
- **Skip.** Mark this run as not needed and move on.
- **Degrade.** Run anyway, on stale or partial input, and mark the output as such.

The right policy depends on the consumer, not on the pipeline. A finance report should wait and then fail loudly. A dashboard tile can degrade and show its data age. A run that is superseded by the next one can skip. The worst policy is the one nobody chose, which is usually "degrade without saying so": the downstream runs on yesterday's data and nobody knows.

## Applying the axes

Take a small pipeline: ingest orders from the shop database, transform them into a daily orders table, build a daily revenue report, and join a currency table owned by the finance team.

| Edge | Unit | Scope | Declaration | Mapping | Satisfaction | Failure |
| --- | --- | --- | --- | --- | --- | --- |
| ingest to orders table | partition | within pipeline | explicit | same day | push | fail |
| orders table to report | partition | within pipeline | inferred | same day | push | wait, then fail |
| currency table to report | asset | across teams | explicit | latest available | pull | degrade, with data age shown |

Written down like this, the risky edge is obvious. It is the one that crosses a team boundary, binds to "latest available" and degrades on failure, so the report needs to show which currency snapshot it used, and the two teams need to agree on when that table is ready.

## Defaults for a new platform

The axes describe options. When building a platform, these defaults avoid most dependency problems, and each exception should be a deliberate choice:

- **Unit:** partitions for anything time-based, whole assets only for small reference tables. Backfills and late data then become operations on single partitions.
- **Scope:** keep edges inside one pipeline where you can. Every edge that crosses a team boundary gets a named owner on the other side and an agreed time by which the data is ready.
- **Declaration:** explicit or inferred, never implicit. A schedule offset ("run at 06:00, the load is usually done by then") is not a dependency.
- **Mapping:** same period by default, and every run fully overwrites its own output partition. Use windows only when the logic needs them, and "latest available" only for reference data, recording which snapshot was used.
- **Satisfaction:** push between jobs the orchestrator runs. Pull, with a timeout, for upstreams it does not control. Use a clock only for true sources, such as an extract that runs at a fixed time.
- **Failure:** wait, then fail and alert. Degrade only where the output shows its data age.

To review an existing platform, list its edges, fill in the six columns as in the table above, and treat every implicit declaration and every unannounced degrade as a defect.

## Summary

Dependency management comes down to six choices per edge: the unit, the scope, how the edge is declared, which upstream instance it maps to, how readiness is detected, and what happens when it is missing. Tools differ mainly in which options they make easy. Describing a pipeline along these axes shows where it relies on assumptions instead of guarantees, and those assumptions are where it will break.

## Further reading

- Maxime Beauchemin, [Functional Data Engineering: a modern paradigm for batch data processing](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a). Immutable partitions and idempotent tasks, the basis for safe backfills.
- Stephen Bailey, [Airflow's Problem](https://stkbailey.substack.com/p/airflows-problem). Why task-level orchestration struggles with the real question: how data assets depend on each other.
- Bartosz Konieczny, [Managing task dependencies: data or triggering?](https://www.waitingforcode.com/big-data-problems-solutions/managing-task-dependencies-data-triggering/read). Waiting on data versus waiting on another job.
- Chad Sanderson, [The Rise of Data Contracts](https://dataproducts.substack.com/p/the-rise-of-data-contracts). Making cross-team dependencies explicit agreements.
