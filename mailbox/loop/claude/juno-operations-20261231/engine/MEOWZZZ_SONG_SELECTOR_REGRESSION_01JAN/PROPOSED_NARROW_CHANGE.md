## Proposed minimal change for a future reviewed controller release

Replace only the single shared value-pattern check with per-flag pattern:

```python
allowed = r'[A-Za-z0-9_. ()\[\]!-]{1,120}' if flags[i] == '--song' else r'[A-Za-z0-9_. ()\[\]-]{1,120}'
require(flags[i] in ('--song','--watermark','--chorus') and i+1<len(flags) and re.fullmatch(allowed, flags[i+1]) and not flags[i+1].startswith('-'), 'Allowed: --song NAME, --watermark NAME, --chorus SECONDS, --new-plan')
```

All existing numerical, duplicate, staged file and shell-safety checks remain. This is a review candidate; it has not been applied to live source, nor executed as Python. Do not use this test as permission to relax any other restriction.
