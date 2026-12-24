# Real-recording material check — 5/5 actual CC0 public previews
The public Freesound page for each explicitly lists CC0, exact sound URLs and SHA recorded. No account creation, source audio not published. We decoded 48kHz mono and measured 5ms relative RMS, first sustained 20/40dB decay and post-peak 100ms spectrum. Root audio input unsupported; this is numeric, not a claimed blind listening comparison. No sound or music synthesized.

| Material / recorded object | old MAT first-mode t20, size1 theoretical | measured RMS t20 | measured dominant | proposed effective decay coefficient (1/s) |
|---|---:|---:|---:|---:|
| Plastic container | 50.1ms | 25ms | 714.8Hz | 92.10 |
| Metal surface | 209.3ms | 60ms | 2068.4Hz | 38.38 |
| Glass tap | 255.8ms | 65ms | 1951.2Hz | 35.42 |
| Ceramic cup | 153.5ms | 35ms | 3322.3Hz | 65.79 |
| Two wooden pieces | 44.3ms | 55ms | 2736.3Hz | 41.87 |

candidate_parameters.json contains observed separated peak ratios and relative amplitudes, plus old values so you can compare. Strongest mode is not always lowest (plastic 369.1Hz is -19.6dB vs 714.8Hz); current MAT monotonic decreasing per-index amplitude assumption cannot match that object. Size/shape/hammer/contact and room differ, MP3 preview can change transients, so do NOT replace universal MAT with one sample per material. Treat these numbers as five object-specific optional presets, then repeat with matched dimensions and fresh recordings. Use actual CC0 recordings for reference; no claim of perceptual superiority until listened. Worst limitation = unknown physical size and mixing of contact noise with resonances; t20 is effective broadband decay, not fitted modal decay.