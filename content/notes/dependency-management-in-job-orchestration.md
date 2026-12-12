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

Each arrow is a dependency: the job on the right should only run once the thing on the left is ready. Dependency management means deciding, for every arrow, what "ready" means, how the job finds out, and what happens when it is not ready. This note walks through those decisions on this pipeline. There is one rule to apply first, and then five decisions.

## The rule: wait for the data, not for the clock

The simplest setup has no dependencies at all. Ingest runs at 05:00, the transformation at 05:30 and the report at 06:00, because each step usually finishes in time.

Then one day ingest is slow. The transformation runs on half a day of orders, the report runs on that, and the revenue figure is wrong. Nothing failed, so nobody is told.

The report never depended on the orders table. It relied on a coincidence: that the table is usually ready by 06:00. So the rule is that every arrow has to be known to the system, so that the report waits for the orders table instead of for the clock. Replacing timing assumptions like this is often the most valuable cleanup in an existing platform. The five decisions below are about how to do it.

## 1. What exactly does the report wait for?

"Wait for the orders table" can mean three different things:

- **A job:** the job that builds the table has succeeded.
- **A table:** the table has been updated, and the report reads whatever it contains.
- **A slice:** the part of the table for yesterday (a partition) exists.

The difference shows when you rerun. Say a bug made last Tuesday's report wrong, and you fix it and rerun Tuesday. If the report waits for a job or a table, the rerun reads the table as it is today, and "Tuesday's report" quietly includes everything since. If it waits for Tuesday's slice, the rerun produces Tuesday's report again. That only holds if every run completely replaces its own output slice instead of appending to it, which is the core rule of Maxime Beauchemin's [Functional Data Engineering](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a).

Waiting for a job has a second weakness: a job can succeed and still produce nothing useful. Stephen Bailey argues in [Airflow's Problem](https://stkbailey.substack.com/p/airflows-problem) that the hard question in a growing platform is how data assets affect each other, and a graph of jobs does not answer it. Bartosz Konieczny compares the two approaches in [Managing task dependencies: data or triggering?](https://www.waitingforcode.com/big-data-problems-solutions/managing-task-dependencies-data-triggering/read): waiting on data keeps pipelines decoupled, while waiting on another job enforces a strict order.

**Default:** wait for slices for anything organised by date. For a small reference table, like the currency rates, wait for the table and record which version each run used.

## 2. Who owns what you are waiting for?

The orders table is built in the same pipeline as the report. The currency rates are not: finance produces them, in their own system, on their own schedule. In general, the thing you wait for lives in one of three places:

- **The same pipeline:** defined and deployed together with the job that waits.
- **Another pipeline:** run by the same orchestrator, but deployed separately.
- **Outside:** another team's system, a vendor export, a file someone drops.

The further away it is, the less the orchestrator knows. Inside one pipeline, it sees both sides. For the currency rates, it sees only the report, and the dependency is only as reliable as what finance promised. Chad Sanderson argues for writing that promise down as a data contract in [The Rise of Data Contracts](https://dataproducts.substack.com/p/the-rise-of-data-contracts).

**Default:** every outside dependency has a named owner and an agreed ready time, for example "rates for day D by 07:00".

## 3. Who writes the arrow down?

- **By hand:** someone states "the report depends on the orders table".
- **Read from the code:** the orchestrator sees that the report's query selects from the orders table, and adds the arrow itself.

Arrows written by hand go stale: someone adds a join to the report and forgets to update the graph. Arrows read from code stay current, but they only see what is in the code. Nothing in the report's query says that the currency rates arrive from finance's system around 06:45.

**Default:** read arrows from the code inside your own transformations, and write them by hand where data enters from outside.

## 4. How does the report find out the data is ready?

- **It is told:** the producer announces that it is done, and that starts the next job. Ingest finishes and starts the transformation.
- **It checks:** the waiting job looks every few minutes. The report checks whether today's currency rates are there yet.

Being told is instant and cheap, but the producer has to announce completion somewhere the consumer listens. For the currency rates, that would mean finance changing their system. Checking needs nothing from the producer, but someone has to decide how long to keep checking.

**Default:** be told between your own jobs. Check, with a deadline, for data from outside.

## 5. What if the data is not there in time?

It is 07:00, and the currency rates are still missing. The report can do one of three things:

- **Fail:** the report is not built, and someone is alerted.
- **Skip:** no report today, and no alert. This is only fine if tomorrow's run covers today.
- **Run anyway:** build the report with yesterday's rates.

Running anyway is the coincidence from the start of this note again, only chosen on purpose. It is acceptable when the result says so. Here, the report can state "converted at rates from 10 December", and a day-old exchange rate is still useful. For the orders table, running anyway would mean reporting revenue from half a day, so there the report should fail.

**Default:** fail after the deadline. Run anyway only when the output shows how old its input is.

## The whole pipeline

With all five decisions made, the pipeline looks like this:

| Arrow | Waits for | Lives | Written | Finds out by | If late |
| --- | --- | --- | --- | --- | --- |
| ingest to orders table | yesterday's slice | same pipeline | by hand | being told | fail |
| orders table to report | yesterday's slice | same pipeline | from code | being told | fail |
| currency rates to report | the latest table | outside (finance) | by hand | checking until 07:00 | run anyway, show the rate date |

Every choice is a default except the last one, and that one is deliberate.

## Checklist

For every arrow in a pipeline:

1. Does the job wait for the data, or does it rely on timing?
2. Does it wait for a job, a table, or the right slice of it?
3. Who owns the data, and what did they promise?
4. Is the arrow written by hand or read from the code?
5. Is the job told the data is ready, or does it check?
6. What happens when the deadline passes, and will anyone see it?

## Further reading

- Maxime Beauchemin, [Functional Data Engineering: a modern paradigm for batch data processing](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a). Why each run should replace its own slice of data, and how that makes reruns safe.
- Stephen Bailey, [Airflow's Problem](https://stkbailey.substack.com/p/airflows-problem). Why a graph of jobs struggles with the real question: how data depends on data.
- Bartosz Konieczny, [Managing task dependencies: data or triggering?](https://www.waitingforcode.com/big-data-problems-solutions/managing-task-dependencies-data-triggering/read). Waiting on data versus waiting on another job.
- Chad Sanderson, [The Rise of Data Contracts](https://dataproducts.substack.com/p/the-rise-of-data-contracts). Turning dependencies between teams into explicit agreements.
