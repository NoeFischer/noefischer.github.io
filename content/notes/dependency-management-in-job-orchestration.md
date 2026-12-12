---
title: Dependency management in job orchestration
date: 2026-12-12
description: Most dependency problems come from waiting on a stand-in for the data instead of the data itself. An argument in six claims.
---

Most problems in job orchestration are dependency problems, and most dependency problems have the same cause: a job waits for a stand-in instead of for the thing it actually needs. A clock time stands in for "the input is ready". A successful upstream job stands in for "the input is complete". The current state of a table stands in for "the input for the period I am computing". Each stand-in is usually right, and that is exactly what makes it dangerous: when it is wrong, nothing fails.

My argument is that a dependency should point as directly as possible at the data a run needs, and that wherever it cannot, the gap should be explicit. The six claims below apply that idea to each decision an orchestrator forces on you. Together they cover what a dependency is: what it waits for, where that lives, how it is recorded, how readiness is detected, and what happens when readiness never comes.

## 1. Depend on data, not on the clock

A job scheduled for 06:00 because its input is usually ready by 05:30 has no dependency on that input. It has a timing assumption. The assumption holds on most days, so it survives code review and testing, and it fails only on the days when something upstream is slow. On those days the job runs on incomplete input and succeeds, because from its point of view nothing is wrong.

This is the strongest claim in the note, and the others build on it. A dependency the system does not know about cannot be waited on, checked, or reported. Converting timing assumptions into declared dependencies is therefore not a refinement but the precondition for everything else, and in an existing platform it is often the most valuable cleanup available.

## 2. Depend on the slice of data, not on the job or the table

Once a dependency is declared, the question is what it points at. Pointing at an upstream job is the most common choice and the weakest one. A job's success is a statement about a process, while the downstream needs a statement about data. A job can succeed and write nothing, or write the wrong day.

Pointing at a table is better, but it binds the run to whatever state the table has when the run starts. That is harmless for today's run and wrong for every rerun: recomputing last Tuesday reads today's table. Pointing at the partition for the period being computed fixes this, provided each run fully overwrites its own output partition. Maxime Beauchemin makes this the core of [Functional Data Engineering](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a): idempotent tasks that overwrite their partition are what make backfills safe.

Others draw related distinctions. Bartosz Konieczny shows in [Managing task dependencies: data or triggering?](https://www.waitingforcode.com/big-data-problems-solutions/managing-task-dependencies-data-triggering/read) that waiting on data keeps pipelines decoupled, while waiting on a job enforces a strict order, and he treats the choice as a trade-off rather than a rule. Stephen Bailey describes the broader shift in [Airflow's Problem](https://stkbailey.substack.com/p/airflows-problem): data teams have moved from debugging their DAGs to debugging their data, and a scheduler of jobs was not built for that.

The exception is small reference data, such as exchange rates, where a run reasonably takes the latest version. Even then the run should record which version it used, so the stand-in is at least visible.

## 3. The further away the data lives, the more the promise has to be written down

Inside one pipeline, the orchestrator sees both sides of a dependency and can enforce it. Across pipelines it still sees both sides but no longer deploys them together. Outside the orchestrator, in another team's system or a vendor's export, it sees only the consumer. There, the dependency is only as reliable as what the producer promised, and an unwritten promise is another stand-in.

The consequence is that distance should raise the bar for explicitness. Every dependency on data from outside needs a named owner and an agreed time by which the data is ready. Chad Sanderson argues in [The Rise of Data Contracts](https://dataproducts.substack.com/p/the-rise-of-data-contracts) for formalising such promises as data contracts: API-like agreements between the engineers who produce data and the teams who consume it.

## 4. Let the code declare dependencies wherever the code knows them

A dependency can be written down by hand or derived from the code, for example from the tables a query reads. Hand-written dependencies are a second copy of information the code already contains, and second copies drift: someone adds a join and forgets the graph. Derived dependencies cannot drift, because they are the code.

Derivation has a limit, though. A query knows which table it reads but not where that table comes from or when it arrives. So the rule is not "derive everything" but "derive what the code knows, and write down by hand only what it cannot know", which in practice means the boundaries where data enters from outside.

## 5. Producers should announce readiness, and consumers should check only what they cannot be told

There are two ways for a job to learn that its input is ready: the producer announces it, or the consumer checks for it. Announcing is immediate and exact, but it requires the producer to publish its completion somewhere the consumer can see. Checking requires nothing from the producer, but it costs polling and forces a decision about how long to wait.

Between jobs you control, there is no reason to check: the producer can announce. Checking is the right tool only where the producer cannot be changed, which is again the outside boundary. There it should always come with a deadline, because a check without one turns a late input into a job that waits forever.

## 6. A missing input should stop the run, unless the output admits it

When the deadline passes and the input is still missing, a run can fail, skip, or proceed with stale input. Failing is loud and safe. Skipping is acceptable only when the next run supersedes this one. Proceeding is the timing assumption from the first claim, now chosen deliberately, and it fails just as silently.

That does not make proceeding wrong. A report converted at yesterday's exchange rates can be more useful than no report. But it is only acceptable when the output says so, for example by stating the date of the rates it used. Without that, the consumer is back to trusting a stand-in without knowing it.

## Conclusion

Each of these claims removes a stand-in or makes one visible. Declared dependencies replace clock times. Partitions replace jobs and tables. Written agreements replace unwritten promises at team boundaries. Derived dependencies replace hand-kept copies. Announcements replace guessing, and deadlines and visible data age replace silent waiting and silent staleness.

A useful way to review a pipeline follows directly: for every dependency, ask what it actually waits for, and what it waits for instead. Wherever those two answers differ, the pipeline is trusting a stand-in, and that is where it will eventually be wrong without telling anyone.

## Further reading

- Maxime Beauchemin, [Functional Data Engineering](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a): safe reruns through idempotent, partition-overwriting tasks.
- Bartosz Konieczny, [Managing task dependencies: data or triggering?](https://www.waitingforcode.com/big-data-problems-solutions/managing-task-dependencies-data-triggering/read): waiting on data versus waiting on a job.
- Stephen Bailey, [Airflow's Problem](https://stkbailey.substack.com/p/airflows-problem): from debugging DAGs to debugging data.
- Chad Sanderson, [The Rise of Data Contracts](https://dataproducts.substack.com/p/the-rise-of-data-contracts): agreements between data producers and consumers.
