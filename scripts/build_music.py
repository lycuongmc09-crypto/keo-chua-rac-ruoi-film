"""Synthesize three full-length dark ambient score beds (numpy only -> mp3).

bed_ch01  'Hoi uc / Thuc tinh'  : low minor drone, distant heartbeat, cold air
bed_ch02  'Cuong no'            : 100 BPM pulse, sub throb, tritone tension
bed_ch03  'Dai Tuong'           : deep organ/choir pad, slow war drums, awe

Each bed is a seamless loop rendered as a buffer, then tiled over the chapter
duration with equal-power crossfades. Levels are calibrated for a 0.34 clip gain.
"""
import json
import os
import subprocess
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "audio", "music")
TMP = os.path.join(ROOT, ".tmp", "music")
TIMELINE = os.path.join(ROOT, "script", "timeline.json")
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)
SR = 44100


def t_axis(dur):
    return np.arange(int(SR * dur)) / SR


def lp(x, hi, soft=60.0):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    return np.fft.irfft(X / (1 + np.exp((f - hi) / soft)), n)


def hp(x, lo, soft=40.0):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    return np.fft.irfft(X / (1 + np.exp(-(f - lo) / soft)), n)


def env_ar(t, a, r, dur):
    return np.minimum(t / max(a, 1e-4), 1) * np.minimum((dur - t) / max(r, 1e-4), 1)


def drone_layer(t, loop, freqs, rng, detune=0.0035, harm=4, lfo_cycles=(1, 2, 3), amp=1.0):
    """Stereo detuned additive drone; each partial swells with loop-periodic LFOs."""
    outL = np.zeros(len(t))
    outR = np.zeros(len(t))
    for i, (f, a) in enumerate(freqs):
        for ch, arr in ((1, outL), (-1, outR)):
            d = 1 + detune * (1 if ch > 0 else -1) * (0.6 + 0.4 * i)
            ph = 2 * np.pi * f * d * t
            v = np.zeros(len(t))
            for h in range(1, harm + 1):
                v += np.sin(ph * h + rng.random() * 6.28) * (a / (h ** 1.7))
            cyc = lfo_cycles[i % len(lfo_cycles)]
            swell = 0.62 + 0.38 * np.sin(2 * np.pi * (cyc / loop) * t + rng.random() * 6.28 + i)
            arr += v * swell
    return outL * amp, outR * amp


def air_noise(t, loop, lo, hi, rng, amp=0.12, period=9.0, depth=0.55):
    def one():
        n = rng.standard_normal(len(t))
        n = hp(n, lo)
        n = lp(n, hi)
        lfo = 1 - depth + depth * (0.5 + 0.5 * np.sin(2 * np.pi * t / period + rng.random() * 6.28))
        return n * lfo
    return one() * amp, one() * amp


def thump(t, t0, f0=54.0, decay=20.0, amp=1.0, knock=0.12):
    tt = t - t0
    m = tt >= 0
    out = np.zeros(len(t))
    out[m] = np.sin(2 * np.pi * f0 * tt[m]) * np.exp(-tt[m] * decay) * amp
    out[m] += np.sin(2 * np.pi * f0 * 2.02 * tt[m]) * np.exp(-tt[m] * decay * 2.4) * amp * knock
    return out


def tile_loop(buf, total_n, xfade_s=3.0):
    """Tile a loop buffer to total_n samples with equal-power crossfades."""
    n = buf.shape[0]
    xf = int(xfade_s * SR)
    hop = n - xf
    out = np.zeros((total_n, 2))
    norm = np.zeros(total_n)
    pos = 0
    fin = np.sqrt(np.linspace(0, 1, xf))[:, None]
    fout = np.sqrt(np.linspace(1, 0, xf))[:, None]
    while pos < total_n:
        seg = buf.copy()
        if pos > 0:
            seg[:xf] *= fin
        end = min(pos + n, total_n)
        seg = seg[: end - pos]
        if pos + n < total_n and len(seg) > xf:
            seg[-xf:] *= fout
        out[pos:end] += seg
        norm[pos:end] += 1.0 if pos == 0 else 1.0
        pos += hop
    return out


def finalize(name, stereo, total_dur, peak=0.62):
    n = int(total_dur * SR)
    st = stereo[:n].astype(np.float64)
    # gentle fade in/out at the bed edges
    fi = int(1.2 * SR)
    fo = int(2.0 * SR)
    st[:fi] *= np.linspace(0, 1, fi)[:, None]
    st[-fo:] *= np.linspace(1, 0, fo)[:, None]
    m = np.max(np.abs(st)) or 1.0
    st = st / m * peak
    rms = np.sqrt(np.mean(st ** 2))
    pcm = (np.clip(st, -1, 1) * 32767).astype(np.int16)
    wav = os.path.join(TMP, name + ".wav")
    with wave.open(wav, "w") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    mp3 = os.path.join(OUT, name + ".mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libmp3lame", "-b:a", "128k", mp3], check=True)
    print(f"{name}: {total_dur:.1f}s peak={20*np.log10(peak):.1f}dB rms={20*np.log10(rms):.1f}dB  {os.path.getsize(mp3)//1024}KB")
    os.remove(wav)


def bed_ch01(dur):
    loop = 32.0
    t = t_axis(loop)
    rng = np.random.default_rng(101)
    # D minor-ish drone (D2 A2 D3 F3 A3)
    freqs = [(73.42, 1.0), (110.0, 0.62), (146.83, 0.5), (174.61, 0.3), (220.0, 0.32), (293.66, 0.14)]
    l, r = drone_layer(t, loop, freqs, rng, lfo_cycles=(1, 2, 1, 3, 2, 3), amp=0.42)
    n1 = air_noise(t, loop, 180, 900, rng, amp=0.16, period=8.0)
    l += n1[0]
    r += n1[1]
    # distant heartbeat every 4 s
    for t0 in np.arange(0.6, loop - 0.5, 4.0):
        hb = thump(t, t0, 50.0, 15.0, 0.30) + thump(t, t0 + 0.30, 46.0, 17.0, 0.18)
        l += hb
        r += np.roll(hb, 30) * 0.9
    # eerie high shimmer swell
    fsh = 587.33 * (1 + 0.002 * np.sin(2 * np.pi * t / 16.0))
    sh = np.sin(2 * np.pi * np.cumsum(fsh) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * t / loop * 3 - 1.2)) ** 2
    sh *= 0.035
    l += sh
    r += np.roll(sh, 600)
    # sub
    sub = np.sin(2 * np.pi * 36.71 * t) * 0.22
    l += sub
    r += sub
    buf = np.stack([l, r], axis=1)
    total_n = int(dur * SR)
    return tile_loop(buf, total_n, 4.0)


def bed_ch02(dur):
    # 100 BPM, 8 bars of 4/4 = 19.2 s
    bpm = 100.0
    beat = 60.0 / bpm
    loop = 8 * 4 * beat
    t = t_axis(loop)
    rng = np.random.default_rng(202)
    l = np.zeros(len(t))
    r = np.zeros(len(t))
    total_beats = int(round(loop / beat))
    # driving sub pulse on 8ths: D1/D2 root pattern with tritone Ab accent every 8th 8th
    root = 36.71 * 2  # 73.42
    pattern = [1, 0, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1]
    for i in range(total_beats * 2):
        t0 = i * beat / 2
        if pattern[i % len(pattern)] == 0:
            continue
        m = t >= t0
        tt = t[m] - t0
        e = np.minimum(tt / 0.012, 1) * np.exp(-tt * 7.5)
        acc = 1.0 if i % 8 == 0 else (0.78 if i % 2 == 0 else 0.5)
        tone = (np.sin(2 * np.pi * root * tt) + 0.42 * np.sin(2 * np.pi * root * 1.5 * tt)
                + 0.22 * np.sin(2 * np.pi * root * 2 * tt)) * e * acc
        l[m] += tone
        r[m] += tone
    # kick thud on every beat
    for b in range(total_beats):
        ks = thump(t, b * beat, 48.0, 17.0, 0.5 if b % 4 == 0 else 0.36)
        l += ks
        r += np.roll(ks, 12) * 0.92
    # hi noise ticks on off-beat 8ths
    for i in range(total_beats * 2):
        if i % 2 == 1:
            t0 = i * beat / 2
            m = t >= t0
            tt = t[m] - t0
            tk = hp(rng.standard_normal(len(tt)), 4200) * np.exp(-tt * 70) * 0.09
            l[m] += tk
            r[m] += np.roll(tk, 40)
    # dissonant bowed pad (D + Ab + C#) swelling every 4 bars
    padf = [(146.83, 0.36), (207.65, 0.30), (138.59, 0.22), (220.0, 0.2)]
    pl, pr = drone_layer(t, loop, padf, rng, detune=0.005, harm=5, lfo_cycles=(1, 2, 1, 2), amp=0.20)
    sw = 0.65 + 0.35 * np.sin(2 * np.pi * t / (loop / 2) - 1.0)
    l += pl * sw
    r += pr * sw
    # riser noise every 2 bars into bar boundary
    bar = 4 * beat
    for b0 in np.arange(0, loop, bar * 2):
        m = (t >= b0 + bar) & (t < b0 + 2 * bar)
        tt = t[m] - (b0 + bar)
        p = tt / bar
        nz = hp(rng.standard_normal(len(tt)), 500)
        nz = lp(nz, 5000) * (p ** 2.4) * 0.22
        l[m] += nz
        r[m] += np.roll(nz, 60)
    buf = np.stack([l, r], axis=1)
    total_n = int(dur * SR)
    return tile_loop(buf, total_n, 1.6)


def bed_ch03(dur):
    loop = 36.0
    t = t_axis(loop)
    rng = np.random.default_rng(303)
    # deep D minor organ pad (D2 A2 D3 F3 A3 C4 D4)
    freqs = [(73.42, 0.9), (110.0, 0.55), (146.83, 0.5), (174.61, 0.34), (220.0, 0.3), (261.63, 0.2), (293.66, 0.16)]
    l, r = drone_layer(t, loop, freqs, rng, detune=0.0028, lfo_cycles=(1, 1, 2, 1, 2, 3, 2), amp=0.40)
    # choir-like formant air (filtered noise bands)
    def choir(seed):
        rr = np.random.default_rng(seed)
        n = rr.standard_normal(len(t))
        a = lp(hp(n, 380), 720) + 0.6 * lp(hp(rr.standard_normal(len(t)), 1050), 1500)
        lfo = 0.55 + 0.45 * np.sin(2 * np.pi * t / loop * 2 + rr.random() * 6.28)
        return a * lfo * 0.11
    l += choir(1)
    r += choir(2)
    # slow war drums: big doubles every 9 s
    for t0 in np.arange(1.0, loop - 0.5, 9.0):
        d1 = thump(t, t0, 44.0, 6.5, 0.75, knock=0.2)
        d2 = thump(t, t0 + 0.42, 40.0, 8.0, 0.45, knock=0.2)
        nl = lp(rng.standard_normal(len(t)), 260) * np.exp(-((t - t0) * 5) ** 2) * 0.35
        l += d1 + d2 + nl
        r += np.roll(d1, 40) * 0.95 + np.roll(d2, 40) * 0.95 + np.roll(nl, 130)
    # distant high bell tone on D5/A5 with long decay once per loop
    for t0, f, amp in ((4.0, 587.33, 0.07), (20.5, 880.0, 0.045)):
        m = t >= t0
        tt = t[m] - t0
        b = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 0.9) * amp
        l[m] += b
        r[m] += np.roll(b, 500) * 0.85
    sub = np.sin(2 * np.pi * 36.71 * t) * 0.18
    l += sub
    r += sub
    buf = np.stack([l, r], axis=1)
    total_n = int(dur * SR)
    return tile_loop(buf, total_n, 4.5)


def main():
    tl = json.load(open(TIMELINE, encoding="utf-8"))
    durs = {c["id"]: c["duration"] for c in tl["chapters"]}
    finalize("bed_ch01", bed_ch01(durs["ch01"]), durs["ch01"])
    finalize("bed_ch02", bed_ch02(durs["ch02"]), durs["ch02"])
    finalize("bed_ch03", bed_ch03(durs["ch03"]), durs["ch03"])


if __name__ == "__main__":
    main()
