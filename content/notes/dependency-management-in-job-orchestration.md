---
title: Dependency management in job orchestration
date: 2026-12-12T11:10:00+01:00
description: What six practitioners write about how data jobs should depend on each other, summarised as eight key insights.
---

**TL;DR:** The sources agree that dependencies should be modelled between pieces of data, not only between jobs, and that every job should be safe to rerun. Most pain they describe, from broken backfills to silent data errors, comes from jobs that cannot be rerun cleanly or from upstream data nobody agreed on.

## Key insights

**1. Think in a graph of partitions, not a graph of jobs.**
A job graph says what runs after what. A partition graph says which slice of data was built from which other slices. That second view maps every partition to the job run that produced it, which makes lineage and reruns easy to reason about. (Beauchemin)

**2. Every job should overwrite its own output, so a rerun gives the same result.**
Appending or updating rows means a second run changes the data again. One rerun of an append-only job can silently double a month of revenue. Each job run should fully replace exactly one partition. (Beauchemin, luminousmen)

**3. Keep raw input unchanged, so anything downstream can be rebuilt.**
If source data is stored once and never modified, any derived table can be recomputed from it. Without that copy, a fix means reconstructing history by hand. The same applies to downstream tables: manual fixes and one-off updates mean they can no longer be rebuilt from their inputs. (Beauchemin, luminousmen)

**4. Avoid partitions that depend on the previous partition of the same table.**
When today's partition is computed from yesterday's, the dependency chain grows by one step every day. After three years of daily partitions it is over a thousand steps deep, and reprocessing a few months back can mean recomputing hundreds of partitions in sequence, with little room to parallelise. (Beauchemin)

**5. Knowing that data is "ready" needs a deliberate signal.**
Waiting on data requires a completeness marker, such as a success file written at the end of a job. For databases or continuously arriving data, there is often no clear marker, and teams fall back on heuristics like "no new writes for N minutes". For late-arriving events, partitioning by processing time instead of event time lets each partition land on time, as a block that does not change later. (Konieczny, Beauchemin)

**6. Dependencies on other teams need explicit agreements.**
Loading data straight from a production database turns its schema into an API nobody agreed to provide. The producing engineers usually do not know who uses the data, so changes break downstream jobs without warning. Data contracts make that dependency explicit and versioned. (Sanderson, luminousmen)

**7. Backfills travel along dependencies, and their real cost is trust.**
A backfill can mean rerunning thousands of jobs for each partition and their upstream tasks, and it affects every user of the table. When numbers change unexpectedly, people start to doubt the dataset. (Seattle Data Guy) Many backfills are avoidable, because they fix bugs that went unnoticed for months. A useful test: how long, and how many people, does it take to rebuild a partition from three months ago? (luminousmen)

**8. "The job ran" is not the same as "the data is right".**
Monitoring that jobs ran and data is fresh is common, while checking that the output is correct is rare. As platforms grow, the hard problems shift from debugging the job graph to debugging the data and the impact of bad data across many processes. (luminousmen, Bailey)

## Where sources disagree

- **Wait on data or on the job that produces it?** Waiting on data decouples pipelines: the producer can change without touching the consumer. Waiting on the job enforces the order and makes the producer visible to anyone changing it, at the cost of rigidity. Konieczny concludes that it depends on how tightly coupled the system should be. (Konieczny)
- **Strictness versus speed.** Even Beauchemin accepts breaking his own rules: if a dimension table lands late, joining its latest available partition can be worth it to deliver results earlier. (Beauchemin)
- **Are backfills unavoidable?** Seattle Data Guy treats them as a necessary evil and focuses on doing them safely. He describes two camps, swapping in a fully rebuilt table versus simply rerunning the pipeline, and says the right choice depends on the infrastructure and on how strict the audit requirements are. luminousmen argues that most backfills are a symptom of missing idempotency, raw copies and correctness checks. (Seattle Data Guy, luminousmen)

## Recommendations

Points marked *(ours)* are our own suggestions. The rest come from the sources.

1. **Make every job overwrite exactly one partition.** Start here, because it makes every later fix and rerun safe. (Beauchemin, luminousmen)
2. **Keep an unchanged copy of all raw input.** Without it, no downstream table can be rebuilt. (Beauchemin, luminousmen)
3. **Find tables that read their own previous partition.** Check whether they can be computed from raw input instead. (Beauchemin)
4. **List every upstream table owned by another team.** Write down the owner and what you rely on, such as columns and arrival time. Start with the ones that have broken before. (Sanderson's data contracts; the order is ours)
5. **Rebuild a partition from three months ago once, and time it.** The result tells you how painful your next backfill will be. (luminousmen)
6. **Add at least one correctness check to each important table.** A check that the job ran is not enough. (luminousmen, Bailey)
7. **Within a team, wait on the job. Across teams, wait on the data.** Inside a team the tight coupling is cheap. Across teams, waiting on data lets the producer change without breaking you. *(ours, based on Konieczny's trade-off)*

## Sources

- Maxime Beauchemin, [Functional Data Engineering](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a) (2018): idempotent jobs, immutable partitions, past dependencies, late data.
- Bartosz Konieczny, [Managing task dependencies: data or triggering?](https://www.waitingforcode.com/big-data-problems-solutions/managing-task-dependencies-data-triggering/read) (2020): waiting on data versus waiting on a job.
- Stephen Bailey, [Airflow's Problem](https://stkbailey.substack.com/p/airflows-problem) (2022): from debugging job graphs to debugging data.
- Chad Sanderson, [The Rise of Data Contracts](https://dataproducts.substack.com/p/the-rise-of-data-contracts) (2022): agreements between data producers and consumers.
- Seattle Data Guy, [Backfills: The Necessary Evil of Data Engineering](https://seattledataguy.substack.com/p/backfills-the-necessary-evil-of-data) (2026): why backfills happen and why they are costly.
- luminousmen, [Most of Your Backfills Didn't Have to Happen](https://luminousmen.com/post/most-of-your-backfills-didnt-have-to-happen/) (2026): the five missing properties behind avoidable backfills. Summarised from the free part of the article.
