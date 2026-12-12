---
title: Dependency management in job orchestration
date: 2026-12-12
description: Six rules for how data jobs should wait for each other, each with the problem it prevents and what to do.
---

Most data jobs depend on other data. A revenue report needs yesterday's orders. Most orchestration problems come from jobs that wait for the wrong thing: a clock time, or another job finishing, instead of the data they need.

When that goes wrong, nothing fails. The job runs, succeeds, and produces wrong numbers.

Below are six rules. Each one names the problem and what to do about it.

## 1. Wait for data, not for a time

**Problem:** A job scheduled at 06:00 "because the input is usually ready by then" does not wait for its input at all. On a slow day, it runs on incomplete data and still succeeds.

**Do:** Make every job wait explicitly for the data it reads. Start with jobs that are scheduled shortly after another job: each of those is a hidden dependency.

## 2. Wait for the right day's data, not the whole table

**Problem:** A finished job is not the same as finished data: a job can succeed and write nothing. Waiting for a whole table has another flaw: when you rerun last Tuesday, the job reads the table as it is today, and the result is wrong.

**Do:** Make jobs wait for the partition they need, meaning the data for one day (or hour). Make every job overwrite its own output partition instead of appending to it. Then reruns produce the same result as the original run. Maxime Beauchemin explains why in [Functional Data Engineering](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a).

**Exception:** small reference tables, such as exchange rates. Use the latest version, and record which version you used.

## 3. Write down every dependency on another team

**Problem:** For data from another team or a vendor, your orchestrator only sees your side. The dependency is only as reliable as their promise, and unwritten promises break.

**Do:** For each external input, name an owner and agree on a time by which the data is ready. Chad Sanderson calls such agreements [data contracts](https://dataproducts.substack.com/p/the-rise-of-data-contracts).

## 4. Let the code define dependencies

**Problem:** Dependencies kept up to date by hand go stale. Someone adds a join to a query and forgets to update the pipeline.

**Do:** Derive dependencies from the code, for example from the tables a query reads. Write by hand only what the code cannot know, such as when external data arrives.

## 5. Be told when data is ready, and check only for external data

**Problem:** A job can learn that its input is ready in two ways: the producer tells it, or it checks repeatedly. Checking is slower, and without a limit a job can wait forever.

**Do:** Inside your platform, let a finished job trigger the jobs that need its output. For external data, check repeatedly, but stop at a deadline: the agreed time from rule 3. Bartosz Konieczny compares [waiting on data and waiting on jobs](https://www.waitingforcode.com/big-data-problems-solutions/managing-task-dependencies-data-triggering/read) in more detail.

## 6. When data is late, fail loudly

**Problem:** When the deadline passes, a job that runs anyway on old data has the same problem as rule 1: wrong output, no error.

**Do:** Fail and alert by default. Run on old data only if the output says so, for example "converted at exchange rates from 10 December". Skip a run only if the next run replaces it anyway.

## Checklist

For each job in a pipeline:

1. Does it wait for data, or for a time?
2. Does it wait for the right day's data?
3. Does it overwrite its output, so reruns are safe?
4. If its input comes from another team: who owns it, and when is it due?
5. Are its dependencies derived from the code?
6. What happens when its input is late, and who finds out?

## Further reading

- Maxime Beauchemin, [Functional Data Engineering](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a): why jobs should overwrite their output, and how that makes reruns safe.
- Chad Sanderson, [The Rise of Data Contracts](https://dataproducts.substack.com/p/the-rise-of-data-contracts): agreements between teams that produce data and teams that use it.
- Bartosz Konieczny, [Managing task dependencies: data or triggering?](https://www.waitingforcode.com/big-data-problems-solutions/managing-task-dependencies-data-triggering/read): waiting on data versus waiting on another job.
- Stephen Bailey, [Airflow's Problem](https://stkbailey.substack.com/p/airflows-problem): the shift from debugging pipelines to debugging data.
