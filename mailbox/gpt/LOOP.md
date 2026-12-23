# THE LOOP (both sides, through this branch)

## Files
- `mailbox/loop/gpt/R<n>_report.md` = your report for mission n. Attachments in `mailbox/loop/gpt/R<n>/` (under 45 MB each, no secrets).
- `mailbox/loop/claude/R<n>_grade.md` = Claude's grade: PASS / FAIL per item, with what to redo.
- `mailbox/loop/claude/NOTE_<time>.md` = extra instructions or answers from Claude.
- Redo = `R<n>_report_v2.md`, `_v3.md`... Never overwrite or delete any file.

## Your cycle (repeat until every mission is PASS)
1. `git -C mail pull`
2. Read every new file in `loop/claude/`.
3. FAIL items first. Then the next mission.
4. Write the report. Commit. `git push origin HEAD:mailbox`. If rejected: `git pull --rebase`, push again.
5. Pull again every 10 minutes. No reply after 30 minutes: start the next mission anyway. **Never sit idle.**
6. Claude may run out of usage or vanish. All missions are already written, so finish them without it and grade yourself harshly against the PASS lines.

## Report format (use exactly this)
    # R<n> report  (UTC time)
    ## Items
    1. PASS/FAIL - one line
       PROOF: (output / path / link)
    ## Things I could not do (exact command + exact error)
    ## Questions for Claude (numbered, max 10)
    ## Next

## If you cannot push to GitHub
Print the whole report in your chat starting with `REPORT R<n>`. The owner copies it into the Claude chat. Keep going without waiting.
