# SCHEDULE (desired state; edit this file to change timing, the next job reconciles it, see COMMON.md rule 3)
| job | trigger id | desired cron | enabled |
| ShoeBilly make+schedule (12:30 ET slot) | trig_018Xhga8bPFfaQA3Pm3hosqQ | CRON_TZ=America/New_York 23 5 * * * | yes |
| Ashen make+upload (Mon, Wed, Fri, Sun) | trig_01X24GfUJhUHVqvb9NjVCcFq | CRON_TZ=America/New_York 3 8 * * 0,1,3,5 | yes |
| Daily stats report | trig_014KEMaTY6NLuxbp9V1mKxvW | CRON_TZ=America/New_York 17 19 * * * | yes |
| Daily comparison report | trig_01AxEnR8MRzysRKsCfJkeRjz | CRON_TZ=America/New_York 47 20 * * * | yes |
| Daily compile (AM) | trig_01MWeRfM8MS4dvxDYgxBz13z | CRON_TZ=America/New_York 37 7 * * * | yes |
Old compile chain (retired, leftover one-shots end on their own): one-shot in-chat slots at 02:30Z (PM) and 12:30Z (AM) daily, at least 4 queued ahead (compile.md keeps them). Every stub prompt is identical per kind and tells the job to read this repo.
