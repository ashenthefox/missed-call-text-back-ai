# SCHEDULED TASKS
Copied from the live list on 2026-12-23 11:40 UTC, checked again at 12:13. The same data is in tasks.json.

**Old and new must never run at the same time.** Old ones OFF first, then create these.

| Task | When (New York) | Old ID |
|---|---|---|
| ShoeBilly daily short slot 1 (12:30 ET) | Every day 5:23 AM | `trig_018Xhga8bPFfaQA3Pm3hosqQ` |
| Channel compile AM (daily 7:37 ET) | Every day 7:37 AM | `trig_01MWeRfM8MS4dvxDYgxBz13z` |
| Ashen daily short (auto make + upload) | 8:03 AM Sun Mon Wed Thu Fri. From 2026-12-26 drop Thursday: 0,1,3,5 | `trig_01X24GfUJhUHVqvb9NjVCcFq` |
| Ashen + ShoeBilly daily stats report | Every day 7:17 PM | `trig_014KEMaTY6NLuxbp9V1mKxvW` |
| Weekly channel comparison report (Sat) | Saturday 8:47 PM | `trig_01AxEnR8MRzysRKsCfJkeRjz` |

All of them: model claude-sonnet-5-6, a fresh session per run, automatic approval on.
The old tasks also had Supabase, Cloudflare and Claude Docs attached. The jobs do not use them, so leave them out.

Created before 2026-12-26: use the Ashen schedule with Thursday (4). From 12-26 on: without it.

## Exact prompts

### ShoeBilly daily short slot 1 (12:30 ET)
Schedule: `CRON_TZ=America/New_York 23 5 * * *`
```
SCHEDULED JOB STUB (the whole job lives on GitHub; edit it there). Owner away, standing yes: never ask the owner for anything. In a new empty directory run: git init; git remote add origin https://github.com/pbisjoint/missed-call-text-back-ai; git fetch --depth 1 origin channel-videos; git sparse-checkout set state reports; git checkout FETCH_HEAD. Then read state/jobs/COMMON.md and state/jobs/sb_make.md and follow them exactly. If the fetch fails, retry once, then report the exact error and stop.
```

### Channel compile AM (daily 7:37 ET)
Schedule: `CRON_TZ=America/New_York 37 7 * * *`
```
COMPILE STUB, VARIANT=AM (the whole job lives on GitHub; edit it there). Owner away, standing yes: never ask the owner for anything. In a new empty directory run: git init; git remote add origin https://github.com/pbisjoint/missed-call-text-back-ai; git fetch --depth 1 origin channel-videos; git sparse-checkout set state reports; git checkout FETCH_HEAD. Then read state/jobs/COMMON.md and state/jobs/compile.md and do exactly what they say. If the fetch fails, retry once, then do only list_triggers plus a Zernio buffer check and report the exact error.
```

### Ashen daily short (auto make + upload)
Schedule: `CRON_TZ=America/New_York 3 8 * * 0,1,3,4,5`
```
SCHEDULED JOB STUB (the whole job lives on GitHub; edit it there). Owner away, standing yes: never ask the owner for anything. In a new empty directory run: git init; git remote add origin https://github.com/pbisjoint/missed-call-text-back-ai; git fetch --depth 1 origin channel-videos; git sparse-checkout set state reports; git checkout FETCH_HEAD. Then read state/jobs/COMMON.md and state/jobs/ashen_make.md and follow them exactly. If the fetch fails, retry once, then report the exact error and stop.
```

### Ashen + ShoeBilly daily stats report
Schedule: `CRON_TZ=America/New_York 17 19 * * *`
```
SCHEDULED JOB STUB (the whole job lives on GitHub; edit it there). Owner away, standing yes: never ask the owner for anything. In a new empty directory run: git init; git remote add origin https://github.com/pbisjoint/missed-call-text-back-ai; git fetch --depth 1 origin channel-videos; git sparse-checkout set state reports; git checkout FETCH_HEAD. Then read state/jobs/COMMON.md and state/jobs/stats.md and follow them exactly. If the fetch fails, retry once, then report the exact error and stop.
```

### Weekly channel comparison report (Sat)
Schedule: `CRON_TZ=America/New_York 47 20 * * 6`
```
SCHEDULED JOB STUB (the whole job lives on GitHub; edit it there). Owner away, standing yes: never ask the owner for anything. In a new empty directory run: git init; git remote add origin https://github.com/pbisjoint/missed-call-text-back-ai; git fetch --depth 1 origin channel-videos; git sparse-checkout set state reports; git checkout FETCH_HEAD. Then read state/jobs/COMMON.md and state/jobs/compare.md and follow them exactly. If the fetch fails, retry once, then report the exact error and stop.
```

## Do NOT move these
- **One-time feed check**, `trig_01L8iAWU5ActU6c5LnK4wa9J`, 2026-12-23 22:35 UTC, runs in the old Zach chat. The compile does the same check every morning (compile.md 5a). If you switch before then, turn it off with the others. Its text is out of date: it can move the shoe thief onto Saturday 12-26. See deep/6, section 5.
- **Daily decision job**, `trig_01AxXV3xBGm3VT7e2ik61k2o`: disabled, its work moved into the compile.
- The old PM compile and the ShoeBilly 6:30 PM slot: retired on purpose.

## After creating them
1. Put the new IDs in `new_ids.json` (the format is at the top of swap_task_ids.py).
2. Run `python3 swap_task_ids.py <repo folder> new_ids.json`. It edits `state/jobs/*.md` only and stops if anything looks wrong.
3. Commit and push. If you skip this, the jobs look for the old IDs and report the compile as missing every day.
4. Check the next run time of each task. Nothing should be due in the next few minutes.

## Undo
Turn the new tasks OFF, turn the old ones ON, run `git revert` on the ID commit and push. YouTube is not affected.
