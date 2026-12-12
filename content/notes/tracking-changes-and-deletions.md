---
title: Tracking changes and deletions between jobs
date: 2026-12-12T16:28:00+01:00
description: What six practitioners write about how a job learns what changed upstream, and why deletions are the hard part, summarised as seven key insights.
---

**TL;DR:** A job that processes only what changed needs a reliable way to find the changes, and the cheapest way, a timestamp or increasing ID, cannot see deletions. The sources describe three ways to see them: a delete flag in the source, a change log, or a comparison with what you already hold. Downstream, most of them prefer marking rows as deleted over removing them, unless the data must truly be erased.

## Key insights

**1. The cheapest change tracking cannot see deletions.** A watermark stores the last `updated_at` or ID a job processed, and the next run reads everything newer. It needs only a small state table. But a deleted row has no new timestamp, so the watermark never sees it. Felix puts it simply: inserts and updates are easy to detect, deletes need special attention. (Anandjiwala, Felix)

**2. Move the watermark only after a successful load, and look back.** A row stamped 09:58 can land in the source at 10:05, after the watermark has moved past 10:00. The fix is to re-read a small window on every run, for example the last hour, and merge on a key, so rows read twice do no harm. (Anandjiwala)

**3. Deletions are seen through a flag, a change log, or a comparison.** If the source marks rows as deleted instead of removing them, you just read the flag. A change log records every insert, update and delete in order, but it needs control over the source system and is complex to run. Without either, compare what you hold with what still exists in the source. Walker does this by replacing the raw copy on every sync, so anything missing from the fresh copy is marked as deleted. A deletion that is never captured this way is lost. (Felix, Anandjiwala, Walker) More detail in [Three ways to detect deleted rows](/notes/detecting-deletes/).

**4. Missing does not always mean deleted.** Source systems archive records, and archived records should not be treated as deleted. When several sources feed the same target, a record is only gone once it is gone from all of them. (Felix)

**5. A full rebuild sees deletions for free.** Rebuilding the whole table each run handles deletes trivially. Seattle Data Guy expects most people to build it by default. It suits small, cheap tables and sources without reliable change tracking, and it breaks down as tables grow. Replacing one whole partition at a time is a middle path that avoids matching individual rows. Beauchemin goes further: never update or delete in place, overwrite whole partitions, and store each dimension as a full snapshot per run. (Anandjiwala, Seattle Data Guy, Beauchemin)

**6. Downstream, mark deletions instead of removing rows.** Felix never removes rows from the layer that keeps source history, and records a deletion timestamp instead. Removing rows further down causes a chain of work: facts that point to the deleted row must be repointed, history gaps closed, and aggregates adjusted. Removing facts also changes numbers that were reported yesterday. Marking keeps all of that intact. The cost is that every query must decide whether to include deleted rows, which a view can hide. (Felix)

**7. When data must really go, design for it early.** Konieczny's book code shows two approaches for personal data. One keeps personal attributes in a separate table from the start, so a removal touches only that table. The other rewrites the dataset without the person, and swaps the new copy in only when the job succeeds. In both, removed data may stay in storage until old versions are cleaned up. (Konieczny)

## Where sources disagree

**Mark or remove.** Felix prefers marking whenever possible. Konieczny's merge example applies a source delete flag as a real delete in the target. It also warns that if ingestion starts from a later version of the source, rows that were already deleted can be inserted by mistake.

**Rebuild or track.** Anandjiwala treats processing only the changes as the default once a table is no longer small. Seattle Data Guy treats the full rebuild as the simple default until it gets too slow or costly. Beauchemin avoids row-level changes altogether.

**Is a change log worth it.** Anandjiwala reserves it for critical sources where deletes and full history matter, because it is complex to run. Felix notes it may not be possible at all without control over the source system.

## Recommendations

Points marked *(ours)* are our own suggestions. The rest come from the sources.

1. **Rebuild small tables in full.** Move to incremental loading only when the rebuild gets too slow or costly. (Seattle Data Guy, Anandjiwala)
2. **If you use a watermark, move it only after a successful load.** Re-read a short window each run and merge on a key. (Anandjiwala)
3. **For every incremental source, decide how deletes will be detected.** "We ignore deletes" is a valid answer only if it is written down. See [Three ways to detect deleted rows](/notes/detecting-deletes/). *(ours)*
4. **Keep a layer with the full history of each source, and never remove rows from it.** Mark deletions there with a timestamp. (Felix)
5. **Mark deletions downstream too, and give most users a view that hides them.** (Felix)
6. **If personal data must be erasable, keep it in its own table from the start.** Check that it is really gone once old versions are cleaned up. (Konieczny)

## Sources

- Vasav Anandjiwala, [Incremental Data Processing: The Patterns Behind Fast, Reliable Pipelines](https://dataloader.substack.com/p/incremental-data-processing-the-patterns) (2026): watermarks, change logs, ways to apply changes, and which of them see deletes.
- Paul B. Felix, [Dealing with Deletes in the Data Warehouse](https://www.leapfrogbi.com/blog/dealing-with-deletes-in-the-data-warehouse/) (2013): how to detect deletes and what they do to dimensions and facts.
- Daniel Walker, [Handling Hard Deleted Data from Source](https://medium.com/@danielpdwalker/handling-hard-deleted-data-from-source-5578e67f5a0c) (2021): capturing deletes by comparing fresh copies with stored history.
- Seattle Data Guy, [Full Refresh vs Incremental Pipelines](https://seattledataguy.substack.com/p/full-refresh-vs-incremental-pipelines) (2026): when a full rebuild is the right choice. Summarised from the free part of the article.
- Maxime Beauchemin, [Functional Data Engineering](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a) (2018): overwriting partitions and snapshotting dimensions instead of changing rows.
- Bartosz Konieczny, [Data Engineering Design Patterns book code](https://github.com/bartosz25/data-engineering-design-patterns-book) (repository, last updated 2026): examples of applying delete flags and removing personal data.
