# Downloads organization — January 2, 2027

Owner requested that Juno-created downloads be kept neatly inside Juno. Nine loose project files identified from the actual Windows directory; seven were moved with exact size and SHA-256 equality checks before removal of their outside-root copies. Two older JSON reports were copied and independently verified inside the archive; outside-root copies remain pending native move because Chrome lacks those original download records. Unrelated personal files, user credentials, original footage, active engine folders and other applications were untouched. Private analytics and music remain exclusively local.

## Destination rule
- `Juno/MASTER READY/`: fully verified finished video masters and paired QA receipts only.
- `Juno/03_WORK/<project>/`: project-specific source, checkpoints and work files; dated archive for historical exports; private analytics separated.
- `Juno/Footage/`: owner-supplied video footage.
- `Juno/Music/`: owner-supplied music; no external download of protected music.
- `Juno/00_START_HERE/`: concise current handoff, launch files and workflow/organization guidance.

Every new artifact download must be directed to an appropriate subfolder of Juno rather than Downloads root, then verified against the intended physical path. Restore normal browser download behavior after each transfer. Do not move an active native runtime path without dependency review. Do not remove a source copy until the destination is independently byte-identical; never remove unrelated personal files. Native filesystem access was not available for the two non-download records.
