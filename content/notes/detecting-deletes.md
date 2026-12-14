---
title: Three ways to detect deleted rows
date: 2026-12-12T16:35:00+01:00
description: What six practitioners write about learning that a row was deleted in a source system, through a flag, a change log, or a comparison.
---

**TL;DR:** A query can only return rows that still exist, so a deleted row leaves nothing for a normal extract to find. The sources describe three ways around this: the source marks rows as deleted instead of removing them, you read the database's change log, or you compare the keys you hold with the keys the source still has. Only the change log sees every delete, but it needs access to the source database; comparison works without that access but is slow, and it can mistake missing rows for deleted ones.

## Key insights

**1. Deletes leave no trace for a normal extract.** Extracting rows changed since the last run relies on a column such as `updated_at`. A deleted row has no such column any more, so the extract cannot see it, nor what the row looked like before. Felix sorts sources into three cases: the source marks deletes, the source deletes but keeps a trail, or the source deletes and leaves no trace. (Moffatt, Felix)

**2. A delete flag is the easy case, but it does not last forever.** If the source sets a `deleted_at` column instead of removing rows, you just read the flagged rows. Felix calls this your lucky day. Brandur, writing about applications, lists the costs: every query must remember to exclude flagged rows, and the database stops enforcing that related rows are flagged too. Flagged rows are also often removed for good later, for example to meet data protection rules. (Felix, Brandur)

**3. Some sources keep a separate record of deletions.** Felix calls this a delete with an audit trail: the row is gone, but its history is stored elsewhere and you have to find it. Brandur's team moved from `deleted_at` columns to a single `deleted_record` table. Every delete in the application writes a copy of the row there, with the table name and time. For a data team, a table like this works as a list of deletes. (Felix, Brandur)

**4. The change log sees every delete.** Most databases write every insert, update and delete to a transaction log before applying it, in order to recover after a crash. Reading that log gives you every change, including deletes, with both the old and the new version of the row. It puts little load on the source and needs no extra columns in its tables. (Moffatt, Morling)

**5. The change log has operational costs.** You need the database administrators to give access to the log and to configure it. The source must keep the log long enough for you to read it, or you miss changes. On Postgres, an unread log can even fill the source's disk. Felix adds that it needs control over the source system. Triggers that copy deleted rows are an alternative, but they are code inside the source database that someone must test and maintain, and they slow down every write. (Moffatt, Felix)

**6. Comparison finds what is missing.** Without a flag or a log, compare. Pentapalli extracts only the primary keys from the source, finds keys in the target that are no longer in the source, and flags those rows as deleted. Walker replaces the raw copy of the source on every sync, so anything absent from the fresh copy is marked as deleted in the stored history. Felix also mentions comparing against old backups of the source. (Pentapalli, Walker, Felix)

**7. Comparison is costly and can be wrong.** Each comparison puts query load on the source, and Felix calls it a very expensive process. Not every missing row is deleted: sources archive records, and when several sources feed one table, a row is only gone once it is gone from all of them. Walker warns that replacing the raw copy discards data, so a deletion is lost if the stored history did not capture it first. (Moffatt, Felix, Walker)

## Where sources disagree

**Is comparison good enough.** Pentapalli and Walker use comparison in client projects. Moffatt calls it reasonable for a one-off copy but "not credible" as an ongoing way to capture changes.

**Should the source keep deleted rows.** Felix, writing from the warehouse side, hopes for sources that flag deletes. Brandur, writing from the application side, argues the flag is rarely worth its cost and that deleted rows are almost never restored. So a data team should not count on getting flags.

**A note on bias.** Moffatt's and Morling's posts first appeared on the blog of Decodable, a data streaming vendor. Moffatt says so in the post.

## Recommendations

Points marked *(ours)* are our own suggestions. The rest come from the sources.

1. **If the table is small, reload it in full.** A full reload sees deletes without any of the three methods. (Anandjiwala and Seattle Data Guy, in [Tracking changes and deletions between jobs](/notes/tracking-changes-and-deletions/))
2. **Otherwise, ask the source team how they delete.** If they flag deleted rows or keep a table of deleted rows, read that. Ask whether flagged rows are removed for good later. (Felix, Brandur) If they are, you still need a comparison now and then. *(ours)*
3. **If deletes matter and you can get access to the change log, use it.** Agree with the database administrators how long the log is kept. (Moffatt) This fits money, stock and personal data, where a missed delete causes real harm. *(ours)*
4. **If neither is available, compare keys on a schedule.** Extract only the primary keys and flag rows whose key is gone. (Pentapalli) Run it daily or weekly, depending on what the source can handle. *(ours)*
5. **Before flagging, rule out archived rows and rows another source still has.** (Felix)
6. **Do not flag anything if the key extract is unusually small.** A half-finished extract looks exactly like a mass delete. *(ours)*
7. **Mark deletes in your copy instead of removing rows.** (Felix)

## Sources

- Robin Moffatt, [Why Do I Need CDC?](https://rmoff.net/2024/10/15/why-do-i-need-cdc/) (2024): why polling misses deletes, and the costs of reading the change log.
- Gunnar Morling, [CDC Use Cases: 7 Ways to Put CDC to Work](https://www.morling.dev/blog/cdc-use-cases/) (2023): what reading the change log gives you compared with polling.
- Paul B. Felix, [Dealing with Deletes in the Data Warehouse](https://www.leapfrogbi.com/blog/dealing-with-deletes-in-the-data-warehouse/) (2013): the main ways to detect deletes, and what makes a missing row not a delete.
- Brandur Leach, [Soft Deletion Probably Isn't Worth It](https://brandur.org/soft-deletion) (2022): the costs of delete flags, and a separate table of deleted rows instead.
- Harsha Kumar Pentapalli, [Handling Hard Deletes from the Source System](https://appsassociates.com/blog/handling-hard-deletes-from-the-source-system/) (2025): detecting deletes by comparing primary keys.
- Daniel Walker, [Handling Hard Deleted Data from Source](https://medium.com/@danielpdwalker/handling-hard-deleted-data-from-source-5578e67f5a0c) (2021): detecting deletes by comparing fresh copies with stored history.
