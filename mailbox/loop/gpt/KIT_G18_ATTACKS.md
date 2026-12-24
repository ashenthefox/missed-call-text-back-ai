# Grade18 second isolated adversarial test

Upstream kit.py blob 177d4fecbb4f9e52d79100442f8d08d86886b212; test_kit.py blob 59b50a4caff8d8f09bbd617a72644b81a5590ad3. Verified the fetched Git blob hash for each of 13 new rules/tools files. All tests only in a temporary synthetic fixture. No account, publishing, real approval, private file, or production kit touched.

Baseline: ok    a kit without engines never says KIT OK
ok    unsaved kit says so
ok    save works
ok    saved kit says KIT OK
ok    a changed rule is noticed
ok    a lost file is a problem
ok    save refuses when a file is lost
ok    save --gone works and is logged
ok    a failed backup changes nothing
ok    a key blocks saving
ok    the unzipped backup says KIT OK
ok    invented links are not facts
ok    two pages of one site are one source
ok    two real sites pass
ok    script fault found: Well
ok    script fault found: secret
ok    script fault found: second question
ok    script fault found: long hook
ok    script fault found: that is why
ok    a good script passes
ok    text files are not media
ok    real media pass
ok    an approval without the code does not count
ok    an approval with the code counts
ok    a changed script cancels the approval
ok    invented gates do not count
ok    numbers from another film do not count
ok    a FAIL stays open
ok    a refusal is not an acceptance
ok    an accepted fault is marked with !, never with x
ok    one reason ten times is one reason
ok    a no is not a yes
ok    a yes without the video's code does not count
ok    a yes for this video counts
ok    a broken posted note does not count
ok    posted note of another film does not count
ok    a result needs numbers
ok    an unfinished job ends with an error code
ALL ATTACKS STOPPED

COUNT=38


Second suite: 0/17 blocked. A1–A17 raw stdout and exact harness attached. Some are explicitly documented limitations (e.g. source truth/authorship) rather than a claim the kit should autonomously decide them. Critical defects: prefix G1/G10 masks missing gate; no metric payload required; source existence and file validity are confused with evidence; stale eyes; placeholder engine and missing backup; symlink and partial commit. Working on a separate candidate patch, not overwriting upstream.
