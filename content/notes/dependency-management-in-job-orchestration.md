---
title: Dependency management in job orchestration
date: 2026-12-12
description: Five independent choices that define how data jobs depend on each other, with a default for each.
---

An orchestrator's main job is deciding when a job may run. That decision rests on dependencies: a downstream run may start only once a condition on its upstream holds. This note splits dependency management into five independent choices, lists the options for each, and recommends a default.

## First: dependency or coincidence?

A dependency exists only if the system knows about it. A report scheduled for 06:00 because the load usually finishes by 05:30 does not depend on the load. It relies on a coincidence. When the load is late, nothing waits and nothing fails: the report is built on yesterday's data, and nobody notices.

Everything below assumes the dependency is declared. In an existing platform, replacing coincidences with declared dependencies is often the most valuable cleanup there is.

## The five choices

A declared dependency is defined by five questions. The first three describe the edge, the last two decide what happens at run time:

1. **Target:** what does a run wait for?
2. **Scope:** where does the upstream live?
3. **Authoring:** how is the edge written down?
4. **Detection:** how does a run learn its upstream is ready?
5. **Reaction:** what happens when the upstream is not ready?

The choices are independent. Any combination is possible, and each one fails in its own way.

### 1. Target: what does a run wait for?

- **Job:** an upstream job run has succeeded.
- **Dataset:** an upstream dataset has been updated, and the run uses its latest state.
- **Partitions:** specific slices of an upstream dataset for the run's period, either the same period or a window such as the last 7 days.

A job target is the simplest, but a successful job says nothing about the data it produced. Stephen Bailey argues in [Airflow's Problem](https://stkbailey.substack.com/p/airflows-problem) that the hard question in a growing platform is how data assets affect each other, and a graph of jobs does not answer it. Bartosz Konieczny describes the practical trade-off in [Managing task dependencies: data or triggering?](https://www.waitingforcode.com/big-data-problems-solutions/managing-task-dependencies-data-triggering/read): waiting on data keeps pipelines decoupled, while waiting on another job enforces a strict order.

A dataset target makes the data explicit, but reruns are not reproducible: rerunning last Tuesday uses today's data. A partition target makes reruns and backfills well defined, provided each run fully overwrites its own output partition. That rule is the core of Maxime Beauchemin's [Functional Data Engineering](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a).

**Default:** partitions for anything time-based. Use a dataset target for small reference tables, and record which version each run used.

### 2. Scope: where does the upstream live?

- **Same pipeline:** both ends are defined and deployed together.
- **Other pipeline:** same orchestrator, separately deployed.
- **Outside:** another team's platform, a vendor export, a file drop.

Each step outward loses guarantees. Inside a pipeline, the orchestrator sees both ends. Outside, it sees only the consumer, and the dependency is only as reliable as the agreement with the producer. Chad Sanderson makes the case for writing that agreement down as a data contract in [The Rise of Data Contracts](https://dataproducts.substack.com/p/the-rise-of-data-contracts).

**Default:** let code that belongs together share a pipeline, but do not merge pipelines just to avoid cross-pipeline edges. Every outside dependency gets a named owner and an agreed time by which the data is ready.

### 3. Authoring: how is the edge written down?

- **Explicit:** someone writes "B depends on A".
- **Inferred:** the edge is derived from code, for example from the tables a query reads.

Explicit edges drift when code changes and nobody updates the graph. Inferred edges stay in sync with the code, but only cover what the parser understands. A file drop or an API call never shows up in a query.

**Default:** inferred inside transformation code, explicit at every boundary the code does not show.

### 4. Detection: how does a run learn its upstream is ready?

- **Push:** the upstream signals completion, and the signal starts or unblocks the downstream.
- **Pull:** the downstream checks for the condition, by polling for a partition, a file or a status.

Push is immediate and cheap, but the producer has to publish its completion somewhere the consumer can see. Pull needs nothing from the producer, at the cost of polling and of deciding how long to wait.

**Default:** push between jobs the orchestrator runs, pull with a timeout for everything outside.

### 5. Reaction: what happens when the upstream is not ready?

After any waiting, a run does exactly one of three things:

- **Fail:** stop and alert.
- **Skip:** do not run, without an error.
- **Proceed:** run on stale or partial input.

Proceed is the dangerous one. It is the coincidence from the start of this note again, now chosen on purpose, and it fails just as silently.

**Default:** wait until the agreed ready time, then fail. Skip only when the next run supersedes this one. Proceed only when the output shows how old its input is.

## Example

A small pipeline ingests orders, transforms them into a daily orders table, and builds a daily revenue report that joins a currency table owned by the finance team.

| Edge | Target | Scope | Authoring | Detection | Reaction |
| --- | --- | --- | --- | --- | --- |
| ingest to orders table | same-day partition | same pipeline | explicit | push | fail |
| orders table to report | same-day partition | same pipeline | inferred | push | fail |
| currency table to report | dataset | outside | explicit | pull, until 07:00 | proceed, showing the rate date |

Every choice is a default except the last one, and that deviation is deliberate: a revenue report with yesterday's exchange rates is still useful, as long as it says so.

## Summary

Declare every dependency, because a schedule offset is not one. Then make five choices per edge: target, scope, authoring, detection and reaction. The defaults are partition targets, owned boundaries, inferred edges inside code, push inside and pull outside, and failing rather than proceeding silently. Every deviation should be deliberate.

## Further reading

- Maxime Beauchemin, [Functional Data Engineering: a modern paradigm for batch data processing](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a). Immutable partitions and idempotent tasks, the basis for safe backfills.
- Stephen Bailey, [Airflow's Problem](https://stkbailey.substack.com/p/airflows-problem). Why a graph of tasks struggles with the real question: how data assets depend on each other.
- Bartosz Konieczny, [Managing task dependencies: data or triggering?](https://www.waitingforcode.com/big-data-problems-solutions/managing-task-dependencies-data-triggering/read). Waiting on data versus waiting on another job.
- Chad Sanderson, [The Rise of Data Contracts](https://dataproducts.substack.com/p/the-rise-of-data-contracts). Turning cross-team dependencies into explicit agreements.
