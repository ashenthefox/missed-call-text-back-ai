# MASTER READY safe repair candidate

This candidate is separate from the original 428,371,008-byte MASTER READY package; the original files, split pieces and manifests are unchanged. It has no network downloader, no music or video generation, no media modifications. Film files are only copied from an existing local authorized directory after SHA-256 verification, or verified in the archive if present.

## Use after reviewing the trusted RUN.py checker

`python3 make_the_master_safe.py --source /path/to/pieces --output /path/to/new-output --films-dir /path/to/existing-owned-films --run-check`

The output directory must not exist. Optional `--films-dir` is needed only when the 55 manifest-listed films are absent from the archive. Missing or wrong films fail; no external fetching. The checker runs only after explicit `--run-check`; it is the extracted producer script, not sandboxed by this candidate. Review it before use. Nothing is written into an existing output folder. A failed promotion may leave a newly created incomplete directory; the next attempt intentionally refuses that directory. A legacy Windows-reserved name such as `con.py` is rejected on every OS: producer must fix the source/manifests and regenerate the package, not quietly omit/rename an unverifiable file.

Run unit-style fixture verification: `python3 test_make_the_master_safe.py`. Fixtures are temporary and synthetic, not actual video assets. Windows wrapper is statically reviewed, not executed in Windows. No claim is made that the real 58 archive pieces have been transferred or that their combined ZIP or 7,668 files have independently passed.

The package currently lists 58 owner-only pieces and valid recorded SHA strings, but live Drive metadata exposes MD5 only. The original batch has unparenthesized conditional command chains and no check return-code verification; the original Python joiner ignores RUN.py's exit code, permits re-extraction into old destinations and downloads film media. This replacement fails closed.

Original public GitHub source and credentials are not embedded. The additional UPDATE 01.zip is a separate package and not silently applied.
