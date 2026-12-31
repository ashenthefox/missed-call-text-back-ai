#!/usr/bin/env python3
"""songs.py - analyse every song in songs/ and pick the song + window whose DROP can land at ~57% of the edit.
usage: python scripts/songs.py [--seconds 24] [--song NAME_SUBSTRING] [--window K]
writes work/songs.json (ranking + reasons) and work/song_choice.json (the chosen song/window)"""
import argparse, os, sys
import numpy as np
import librosa
from scipy.signal import find_peaks
from common import *

HOP = 512; SR = 22050

def _csmean(cs, a, b):
    return (cs[b] - cs[a]) / np.maximum(1, (b - a))

def chorus_candidates(y, sr, down, low, rms, ft, dur):
    """song STRUCTURE: per bar energy + repetition. A chorus = a loud 4-bar block that steps UP from the bar before it (the pre-chorus) and comes back later in the song.
    returns [(score, time of the chorus downbeat)], best first"""
    n = len(down) - 1
    if n < 8:
        return []
    ch = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=HOP); mf = librosa.feature.mfcc(y=y, sr=sr, hop_length=HOP, n_mfcc=13)[1:]
    idx = [min(ch.shape[1] - 1, int(t / ft)) for t in down]
    def per_bar(x):
        return np.array([x[..., idx[i]:max(idx[i] + 1, idx[i + 1])].mean(-1) for i in range(n)])
    z = lambda X: (X - X.mean(0)) / (X.std(0) + 1e-6)
    V = np.hstack([z(per_bar(ch)), z(per_bar(mf))]); V /= np.linalg.norm(V, axis=1, keepdims=True) + 1e-9; sim = V @ V.T
    R = per_bar(rms); Lw = per_bar(low)
    e = 0.6 * Lw / (np.percentile(Lw, 95) + 1e-9) + 0.4 * R / (np.percentile(R, 95) + 1e-9)
    out = []
    for i in range(1, n - 3):
        level = float(e[i:i + 4].mean()); step = float(e[i] - e[i - 1])
        if step < 0.08 or level < np.percentile(e, 45):
            continue
        rep = sum(1 for j in range(0, n - 3) if abs(j - i) >= 8 and float(np.mean([sim[i + k, j + k] for k in range(4)])) > 0.45)
        out.append((1.2 * level + 1.0 * min(step, 0.6) + 0.35 * min(rep, 4) / 4.0 - 0.25 * down[i] / max(dur, 1.0), float(down[i])))
    return sorted(out, reverse=True)

def analyse(path, cfg, T):
    y, sr = librosa.load(path, sr=SR, mono=True)
    dur = len(y) / sr; ft = HOP / sr
    onset = librosa.onset.onset_strength(y=y, sr=sr, hop_length=HOP)
    tempo, beats = librosa.beat.beat_track(onset_envelope=onset, sr=sr, hop_length=HOP, start_bpm=100, tightness=100)
    bpm = float(np.atleast_1d(tempo)[0]); bt = librosa.frames_to_time(beats, sr=sr, hop_length=HOP)
    if len(bt) < 8:
        bt = np.arange(0, dur, 60.0 / max(60.0, bpm))
    else:
        # the tracker often misses quiet intros: if the pulse is steady, extend the grid over the WHOLE song
        d = np.diff(bt); per = float(np.median(d))
        if np.std(d) / per < 0.08:
            k = np.arange(-int(bt[0] / per) - 1, int((dur - bt[0]) / per) + 2)
            g = bt[0] + k * per; bt = g[(g >= 0) & (g <= dur)]
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=HOP))
    fr = librosa.fft_frequencies(sr=sr, n_fft=2048)
    low = S[(fr >= 25) & (fr < 150)].sum(0); rms = librosa.feature.rms(S=S)[0]
    k = max(1, int(0.1 / ft)); sm = lambda x: np.convolve(x, np.ones(k) / k, mode="same")
    low, rms = sm(low), sm(rms)
    n = len(low); w = int(2.0 / ft); gap = int(0.1 / ft)
    cl = np.concatenate([[0], np.cumsum(low)]); cr = np.concatenate([[0], np.cumsum(rms)])
    idx = np.arange(w + gap, n - w - gap)
    sc = np.full(n, -9.0)
    if len(idx):
        bl = _csmean(cl, idx - gap - w, idx - gap); al = _csmean(cl, idx + gap, idx + gap + w)
        br = _csmean(cr, idx - gap - w, idx - gap); ar = _csmean(cr, idx + gap, idx + gap + w)
        s = 0.6 * np.log((al + 1e-6) / (bl + 1e-6)) + 0.4 * np.log((ar + 1e-6) / (br + 1e-6))
        s[ar < np.percentile(rms, 55)] = -9
        sc[idx] = s
    pk, pr = find_peaks(sc, distance=int(6.0 / ft), height=0.35)
    drops = sorted([(float(sc[p]), float(p * ft)) for p in pk], reverse=True)[:5]
    # downbeats: phase of the 4-beat group with most low-band energy
    lb = np.array([low[min(n - 1, int(t / ft))] for t in bt])
    ph = int(np.argmax([lb[i::4].sum() for i in range(4)])) if len(lb) >= 8 else 0
    down = bt[ph::4]
    reg = float(1.0 / (1.0 + np.std(np.diff(bt)) / (np.mean(np.diff(bt)) + 1e-6) * 5)) if len(bt) > 4 else 0.3
    tempo_fit = 1.0 if 78 <= bpm <= 132 else max(0.0, 1 - min(abs(bpm - 78), abs(bpm - 132)) / 40.0)
    wins = []
    # PRE-CHORUS -> CHORUS: the edit's drop is the chorus entry, everything before it in the window is the pre-chorus
    chor = chorus_candidates(y, sr, down, low, rms, ft, dur)
    if cfg.get("chorus_at"):
        chor = [(9.0, float(down[np.argmin(np.abs(down - float(cfg["chorus_at"])))]))]
    bar = float(np.median(np.diff(down))) if len(down) >= 3 else 2.0
    for cs, d in chor:
        nb = max(1, int(round(cfg["drop_frac"] * T / bar)))
        i = int(np.argmin(np.abs(down - d)))
        nb = min(nb, i)
        if nb < 1:
            continue
        ws = float(down[i - nb]); Teff = min(T, dur - ws); frac = (d - ws) / Teff
        if Teff < cfg["min_seconds"] or not (0.38 <= frac <= 0.72):
            continue
        rel = bt[(bt >= ws) & (bt <= ws + Teff)] - ws
        wins.append(dict(ws=ws, T=float(Teff), drop_abs=d, drop_rel=float(d - ws), drop_frac=float(frac), drop_score=float(cs), score=float(2.0 + cs + 0.3 * tempo_fit + 0.2 * reg),
                         section="pre-chorus %.1f-%.1f s -> chorus at %.1f s" % (ws, d, d),
                         beats_rel=[round(float(b), 3) for b in rel], downbeats_rel=[round(float(b - ws), 3) for b in down if ws <= b <= ws + Teff]))
    for dscore, d in ([] if wins else drops):   # fallback only when no chorus entry fits
        d = float(bt[np.argmin(np.abs(bt - d))]) if abs(bt[np.argmin(np.abs(bt - d))] - d) < 0.3 else d
        ws = d - cfg["drop_frac"] * T
        if len(down) >= 3:
            # phrase-aware start: the drop sits a whole number of 2-bar phrases after the cut-in, so the clip opens on a phrase start instead of mid-phrase
            ph2 = 2.0 * float(np.median(np.diff(down))); m = max(1, int(round((d - ws) / ph2)))
            ws = d - m * ph2
            while ws < 0 and m > 1:
                m -= 1; ws = d - m * ph2
        ws = float(bt[np.argmin(np.abs(bt - ws))]) if len(bt) else ws
        ws = max(0.0, ws)
        Teff = min(T, dur - ws)
        if Teff < cfg["min_seconds"]:
            continue
        frac = (d - ws) / Teff
        if not (0.38 <= frac <= 0.86):
            continue
        score = min(2.5, dscore) + 0.3 * tempo_fit + 0.2 * reg + 0.3 * (1 - min(1.0, abs(frac - cfg["drop_frac"]) * 3))
        rel = bt[(bt >= ws) & (bt <= ws + Teff)] - ws
        wins.append(dict(ws=ws, T=float(Teff), drop_abs=d, drop_rel=float(d - ws), drop_frac=float(frac), drop_score=float(dscore), score=float(score),
                         beats_rel=[round(float(b), 3) for b in rel], downbeats_rel=[round(float(b - ws), 3) for b in down if ws <= b <= ws + Teff]))
    wins.sort(key=lambda x: -x["score"])
    return dict(file=os.path.abspath(path), name=os.path.basename(path), duration=float(dur), bpm=bpm, beat_regularity=reg, tempo_fit=tempo_fit,
                n_drops=len(drops), windows=wins[:3])

def lyrics_for(path, ws, T, cfg):
    """optional: word timestamps for the chosen window via faster-whisper (if installed). Returns list of dict(text,t0,t1) relative to window."""
    try:
        from faster_whisper import WhisperModel
    except Exception:
        return None
    tmp = os.path.join(WORK, "song_window.wav")
    run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % ws, "-t", "%.3f" % T, "-i", path, "-ac", "1", "-ar", "16000", tmp])
    try:
        model = WhisperModel("base", device="cpu", compute_type="int8")
        # decode with ffmpeg ourselves (faster-whisper's own decoder needs PyAV, whose newer versions break it)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", tmp, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
        segs, info = model.transcribe(np.frombuffer(raw, np.float32), word_timestamps=True, vad_filter=True)
        words = []
        for s in segs:
            if s.no_speech_prob > 0.6 or s.avg_logprob < -1.2:
                continue
            for wd in (s.words or []):
                words.append(dict(text=wd.word.strip().upper(), t0=float(wd.start), t1=float(wd.end)))
        return words
    except Exception as e:
        log("whisper failed: %s" % e)
        return None

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--seconds", type=float); ap.add_argument("--song"); ap.add_argument("--window", type=int, default=0)
    ap.add_argument("--chorus", type=float, help="force the chorus entry time (seconds in the song)")
    a = ap.parse_args(); cfg = load_config()
    if a.chorus: cfg["chorus_at"] = a.chorus
    T = a.seconds or cfg["target_seconds"]; T = max(cfg["min_seconds"], min(cfg["max_seconds"], T))
    files = list_media(SONGS, AUDIO_EXT)
    if not files:
        write_result("songs", False, ["songs/ is empty"], "copy songs you have rights to into %s then run: python scripts/songs.py" % SONGS); sys.exit(1)
    res = []
    for p in files:
        try:
            r = analyse(p, cfg, T); res.append(r)
            log("song %-40s bpm %.0f  dur %.0fs  windows %d  best %s" % (r["name"][:40], r["bpm"], r["duration"], len(r["windows"]),
                ("score %.2f drop@%.1f(%.0f%%)" % (r["windows"][0]["score"], r["windows"][0]["drop_rel"], 100 * r["windows"][0]["drop_frac"])) if r["windows"] else "none"))
        except Exception as e:
            log("song %s FAILED: %s" % (p, e))
    ok = [r for r in res if r["windows"]]
    ok.sort(key=lambda r: -r["windows"][0]["score"])
    if not ok:
        write_result("songs", False, ["no song has a usable drop window (need a clear build->drop, >= %.0f s)" % cfg["min_seconds"]],
                     "add other songs to songs/ (songs with a clear drop) and rerun"); sys.exit(1)
    pick = ok[(version() - 1) % len(ok)]   # each video of a batch gets the next best song
    if a.song:
        m = [r for r in ok if a.song.lower() in r["name"].lower()]
        if not m:
            write_result("songs", False, ["--song %s matched no usable song" % a.song], "python scripts/songs.py   (see work/songs.json for names)"); sys.exit(1)
        pick = m[0]
    win = pick["windows"][min(a.window or (0 if a.chorus else (version() - 1) // len(ok)), len(pick["windows"]) - 1)]
    words = lyrics_for(pick["file"], win["ws"], win["T"], cfg) if cfg["caption_mode"] in ("auto", "whisper") else None
    choice = dict(file=pick["file"], name=pick["name"], bpm=pick["bpm"], window=win, lyrics=words,
                  reason=(win.get("section", "fallback: strongest energy drop (no chorus entry fits)") + " | ") + "score %.2f: chorus strength %.2f, drop at %.1f s of %.1f s (%.0f%%), bpm %.0f, beat regularity %.2f" % (
                      win["score"], win["drop_score"], win["drop_rel"], win["T"], 100 * win["drop_frac"], pick["bpm"], pick["beat_regularity"]))
    jdump(dict(target=T, songs=ok, rejected=[r["name"] for r in res if not r["windows"]]), os.path.join(WORK, "songs.json"))
    jdump(choice, os.path.join(WORK, "song_choice.json"))
    lines = ["analysed %d song(s); %d usable" % (len(res), len(ok))] + ["#%d %s  bpm %.0f  score %.2f  drop %.0f%%" % (i + 1, r["name"], r["bpm"], r["windows"][0]["score"], 100 * r["windows"][0]["drop_frac"]) for i, r in enumerate(ok[:6])]
    lines += ["CHOSEN: " + pick["name"] + " | " + choice["reason"], "lyrics via whisper: %s" % ("%d words" % len(words) if words else "none (AI writes captions in picks.json)")]
    write_result("songs", True, lines, "python scripts/auto.py")

if __name__ == "__main__":
    main()
