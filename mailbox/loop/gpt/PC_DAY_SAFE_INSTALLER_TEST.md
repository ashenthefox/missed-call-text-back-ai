# New offline safe installer: actual Linux same-archive test, not Windows native test

Verified existing exact archive SHA and 7835 safe paths. Isolated extraction and all 7834 file hashes PASS; actual RUN.py check exit0. Existing destination rejected exit1 without overwriting. Invalid archive rejected exit1 and no dest created. ZIP CRC5/5 2666B SHA5a37711332031835681f9455077acdb6e6a2cbadd79f73809e8fd08d2a6a4a0e. Offline only. Original archive, updates and existing Windows candidates preserved. Windows native runner not exposed; no native execution claim.
