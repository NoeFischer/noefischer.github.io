---
title: "Fan-in: when one table needs several upstream sources"
date: 2026-12-12T16:21:00+01:00
description: What four practitioners write about starting a job that depends on several upstream tables, summarised as seven key insights.
---

**TL;DR:** When a table is built from several upstream sources, the sources agree that a fixed schedule is the weakest way to start it, because it runs on stale or missing input without failing. Start the job on a signal that the inputs are ready, decide in advance what happens when one input is late, and depend only on the upstream pieces you actually need.

## Key insights

**1. A schedule is a guess about when the inputs are ready.** Konieczny's example is a table fed by several teams, with the job scheduled after 9 AM, when the last input usually lands. If one team is late or its job fails, your job runs on stale data. Neo makes the same point: upstream tables update at different intervals, and joining them when one is not fresh produces semi-stale output. (Konieczny 2026a, Neo)

**2. Readiness can be signalled by the data or by the upstream job.** A data signal is something like the `_SUCCESS` file Spark writes at the end of a run. It decouples you from the producer, since another job can produce the same data tomorrow. A job signal makes the dependency explicit, which helps when there is no lineage tool. Data signals are hard for databases and for continuously arriving data. For those, Konieczny suggests a heuristic: compare the time of the last write with an allowed latency. (Konieczny 2020)

**3. A hand-built readiness check is real work.** Konieczny lists what a readiness marker needs: a task that checks it, the last processed version of each upstream table, a way to bypass it for reprocessing, and monitoring that ignores its retries. The alternative, a rough schedule plus a check that fails if upstream is not done, needs a safety margin. It also raises alerts whenever upstream runs longer than expected. (Konieczny 2026a, 2026b)

**4. Wait until every input covers the same window.** Neo's proposal: a job runs only when each upstream table has a full window of new data, for example 60 minutes, checked every 5 minutes. If one table loads every 15 minutes and another every hour, the job waits for the slower one. Konieczny shows a trap with built-in triggers: a view over two tables counts as one input, so the job starts when either table changes. (Neo, Konieczny 2026a)

**5. Decide in advance what happens when one input is late.** One option is to wait for all inputs. With an unreliable upstream team, that means either running by hand with temporary inconsistency, or waiting days and then processing several days at once. Konieczny's book code also shows the opposite, called unaligned fan-in: run anyway and flag the result as approximate. Beauchemin describes a middle path: join the latest available partition of a late dimension, limited to 2 or 3 partitions. Reprocessing later may then give slightly different results. (Konieczny 2026b, Konieczny book code, Beauchemin)

**6. Waiting needs a limit.** A job that waits on a dead upstream waits forever. Neo adds a freshness rule to each job: warn after 120 minutes without a refresh, raise an error after 180, and pause checking until someone fixes it. Konieczny recommends alerting on the freshness of your own tables, so you notice early and can choose between inconsistency and a large catch-up run. (Neo, Konieczny 2026b)

**7. Depend on the smallest upstream piece you need.** Souza describes a gold table with over 250 columns that dozens of jobs waited on, though most needed only part of it. The team split it into silver modules and pointed each consumer at the module it actually reads. The daily run went from seven to nine hours down to three to four. Souza's rule: a job that reads three columns does not get to wait on the whole table. (Souza)

## Where sources disagree

**Wait or proceed.** Neo waits for complete windows to avoid joins on stale data. Beauchemin accepts a slightly older dimension in exchange for earlier delivery. Konieczny presents both and leaves the choice to you: temporary inconsistency or a large catch-up run.

**Who starts the downstream job.** Konieczny describes three options: trigger on data, run on a rough schedule with a completeness check, or have the upstream job trigger yours. The first and third need changes from the upstream team, which are often slow to get. An older post weighs a central orchestrator, which sees everything but is less flexible, against event-driven choreography, which is loosely coupled but harder to follow. It proposes a mix of the two. On data signals versus job signals in general, Konieczny's answer is "it depends".

**Theory or practice.** Neo calls the approach "purely theoretical". Souza's post is a client case study with measured results.

## Recommendations

Points marked *(ours)* are our own suggestions. The rest come from the sources.

1. **Replace fixed start times on multi-source tables with a readiness check.** The job should start when every input is ready, not at a time when they usually are. (Konieczny, Neo)
2. **Use your platform's trigger on table updates before building a marker by hand.** List each input table directly, not a view over them. (Konieczny)
3. **For each fan-in table, write down what happens when one input is late.** The options are wait, run and flag the result as approximate, or use the latest available data for a limited number of partitions. Decide with the people who use the table, since they live with the result. (Konieczny, Beauchemin; deciding with users is ours)
4. **Put a time limit on waiting.** Warn first, then fail and notify the owner. (Neo)
5. **Alert on the freshness of your own output table.** That way a stuck input shows up early, while you can still choose how to react. (Konieczny)
6. **Check which columns each job actually reads.** Point it at the smallest upstream table that has them, so it stops waiting on work it does not need. (Souza)

## Sources

- Bartosz Konieczny, [Managing task dependencies: data or triggering?](https://www.waitingforcode.com/big-data-problems-solutions/managing-task-dependencies-data-triggering/read) (2020): data sensors versus job sensors.
- Bartosz Konieczny, [Table update trigger for Lakeflow Jobs](https://www.waitingforcode.com/databricks/table-update-trigger-lakeflow-jobs/read) (2026a): aligned fan-in, and what a hand-built readiness marker needs.
- Bartosz Konieczny, [Upstream jobs trigger on Databricks](https://www.waitingforcode.com/databricks/upstream-jobs-trigger-databricks/read) (2026b): three ways to depend on another team's job, and the late-upstream trap.
- Bartosz Konieczny, [Data pipelines: orchestration, choreography or both?](https://www.waitingforcode.com/big-data-problems-solutions/data-pipelines-orchestration-choreography-both/read) (2019): central control versus events.
- Bartosz Konieczny, [Data Engineering Design Patterns book code](https://github.com/bartosz25/data-engineering-design-patterns-book) (repository, last updated 2026): examples of aligned and unaligned fan-in.
- Maxime Beauchemin, [Functional Data Engineering](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a) (2018): joining the latest partition of a late dimension.
- Jonathan Neo, [The evolution of data orchestration: Part 2](https://jonathanneo.substack.com/p/the-evolution-of-data-orchestration-002) (2022): condition-based triggers with time windows and freshness limits.
- Antonio Souza, [How Medallion Modularization Cut a Critical-Path ETL Nearly in Half](https://www.pyyne.com/post/how-medallion-modularization-cut-a-critical-path-etl-nearly-in-half) (2026): a case study on narrowing what jobs wait for.
