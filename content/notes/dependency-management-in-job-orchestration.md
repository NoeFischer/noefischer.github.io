---
title: Dependency management in job orchestration
date: 2026-12-12
description: How data jobs should wait for each other, explained on one small pipeline. One rule and five decisions, each with a default.
---

Every morning, a revenue report should show yesterday's sales. It reads an orders table, which a transformation job builds from data ingested from the shop database. It also converts currencies, using a rates table that the finance team maintains.

```text
shop database --> ingest --> orders table --> revenue report
                                                 ^
finance team ---> currency rates ----------------+
```

Each arrow is a dependency: the job on the right should only run once the thing on the left is ready. Dependency management means deciding, for every arrow, what "ready" means, how the job finds out, and what happens when it is not. This note covers one rule, then five decisions, all on this pipeline.

## The rule: wait for the data, not for the clock

The simplest setup has no dependencies at all: ingest runs at 05:00, the transformation at 05:30 and the report at 06:00, because each step usually finishes in time. Then one day ingest is slow. The transformation runs on half a day of orders, the report on that, and revenue is wrong. Nothing failed, so nobody is told.

The report never depended on the orders table. It relied on a coincidence: that the table is usually ready by 06:00. The rule: every arrow must be known to the system, so the report waits for the orders table, not for the clock. In an existing platform, replacing such timing assumptions is often the most valuable cleanup.

## 1. What exactly does the report wait for?

"Wait for the orders table" can mean three different things:

- **A job:** the job that builds the table has succeeded.
- **A table:** the table has been updated, and the report reads whatever it contains.
- **A slice:** the part of the table for yesterday (a partition) exists.

The difference shows when you rerun. Say a bug made last Tuesday's report wrong, and you rerun Tuesday after the fix. If the report waits for a job or a table, the rerun reads the table as it is today, and "Tuesday's report" quietly includes everything since. If it waits for Tuesday's slice, it produces Tuesday's report again, provided every run completely replaces its own output slice instead of appending to it. That is the core rule of Maxime Beauchemin's [Functional Data Engineering](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a).

Waiting for a job has a second weakness: a job can succeed and still produce nothing useful. Stephen Bailey describes the bigger shift in [Airflow's Problem](https://stkbailey.substack.com/p/airflows-problem): data teams have moved from debugging their DAGs to debugging their data, and a scheduler of jobs was not built for that. Bartosz Konieczny adds in [Managing task dependencies: data or triggering?](https://www.waitingforcode.com/big-data-problems-solutions/managing-task-dependencies-data-triggering/read) that waiting on data keeps pipelines decoupled, while waiting on a job enforces a strict order.

**Default:** wait for slices for anything organised by date. For a small reference table, like the currency rates, wait for the table and record which version each run used.

## 2. Who owns what you are waiting for?

The orders table is built in the same pipeline as the report. The currency rates come from finance's own system, on their schedule. In general, what you wait for lives in one of three places:

- **The same pipeline:** deployed together with the job that waits.
- **Another pipeline:** same orchestrator, deployed separately.
- **Outside:** another team's system, a vendor export, a file drop.

The further away it is, the less the orchestrator knows. For the currency rates, it sees only the report, so the dependency is only as reliable as what finance promised. Chad Sanderson argues in [The Rise of Data Contracts](https://dataproducts.substack.com/p/the-rise-of-data-contracts) for writing such promises down as data contracts: API-like agreements between the engineers who produce data and the teams who consume it.

**Default:** every outside dependency has a named owner and an agreed ready time, for example "rates for day D by 07:00".

## 3. Who writes the arrow down?

- **By hand:** someone states "the report depends on the orders table".
- **Read from the code:** the orchestrator sees that the report's query selects from the orders table, and adds the arrow itself.

Arrows written by hand go stale when someone adds a join and forgets the graph. Arrows read from code stay current, but only see the code: nothing in the report's query says the currency rates arrive from finance around 06:45.

**Default:** read arrows from the code inside your own transformations, and write them by hand where data enters from outside.

## 4. How does the report find out the data is ready?

- **It is told:** the producer announces it is done, which starts the next job. Ingest finishes and starts the transformation.
- **It checks:** the waiting job looks every few minutes, like the report checking for today's currency rates.

Being told is instant, but the producer has to announce completion somewhere the consumer listens: for the currency rates, finance would have to change their system. Checking needs nothing from the producer, but someone must decide how long to keep checking.

**Default:** be told between your own jobs. Check, with a deadline, for data from outside.

## 5. What if the data is not there in time?

It is 07:00, and the currency rates are still missing. The report can do one of three things:

- **Fail:** no report, and someone is alerted.
- **Skip:** no report and no alert, which is only fine if tomorrow's run covers today.
- **Run anyway:** build the report with yesterday's rates.

Running anyway is the coincidence from the start of this note, chosen on purpose. It is acceptable when the result says so: the report can state "converted at rates from 10 December", and a day-old rate is still useful. For missing orders, running anyway would report half a day of revenue, so there the report should fail.

**Default:** fail after the deadline. Run anyway only when the output shows how old its input is.

## The whole pipeline

| Arrow | Waits for | Lives | Written | Finds out by | If late |
| --- | --- | --- | --- | --- | --- |
| ingest to orders table | yesterday's slice | same pipeline | by hand | being told | fail |
| orders table to report | yesterday's slice | same pipeline | from code | being told | fail |
| currency rates to report | the latest table | outside (finance) | by hand | checking until 07:00 | run anyway, show the rate date |

Every choice is a default except the last, which is deliberate.

## Checklist

For every arrow in a pipeline:

1. Does the job wait for the data, or does it rely on timing?
2. Does it wait for a job, a table, or the right slice of it?
3. Who owns the data, and what did they promise?
4. Is the arrow written by hand or read from the code?
5. Is the job told the data is ready, or does it check?
6. What happens when the deadline passes, and will anyone see it?

## Further reading

- Maxime Beauchemin, [Functional Data Engineering](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a): safe reruns through replaceable slices.
- Stephen Bailey, [Airflow's Problem](https://stkbailey.substack.com/p/airflows-problem): from debugging DAGs to debugging data.
- Bartosz Konieczny, [Managing task dependencies: data or triggering?](https://www.waitingforcode.com/big-data-problems-solutions/managing-task-dependencies-data-triggering/read): waiting on data versus waiting on a job.
- Chad Sanderson, [The Rise of Data Contracts](https://dataproducts.substack.com/p/the-rise-of-data-contracts): agreements between data producers and consumers.
