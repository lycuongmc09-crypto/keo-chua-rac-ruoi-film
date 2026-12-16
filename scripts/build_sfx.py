"""Synthesize the film's SFX library (deterministic, numpy only -> mp3)."""
import os
import subprocess
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "audio", "sfx")
TMP = os.path.join(ROOT, ".tmp", "sfx")
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)
SR = 44100
rng = np.random.default_rng(2307)


def t_axis(dur):
    return np.arange(int(SR * dur)) / SR


def bp(x, lo, hi, soft=40.0):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    mask = 1 / (1 + np.exp(-(f - lo) / soft)) * 1 / (1 + np.exp((f - hi) / soft))
    return np.fft.irfft(X * mask, n)


def normalize(x, peak=0.85):
    m = np.max(np.abs(x)) or 1.0
    return x / m * peak


def write(name, left, right=None, peak=0.85, drive=1.0):
    left = np.asarray(left, dtype=np.float64)
    right = left if right is None else np.asarray(right, dtype=np.float64)
    n = min(len(left), len(right))
    st = np.stack([left[:n], right[:n]], axis=1)
    st = normalize(st, 1.0)
    if drive != 1.0:
        st = np.tanh(st * drive) / np.tanh(drive)
    st = st * peak
    st = (st * 32767).astype(np.int16)
    wav_path = os.path.join(TMP, name + ".wav")
    with wave.open(wav_path, "w") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(st.tobytes())
    mp3 = os.path.join(OUT, name + ".mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav_path, "-c:a", "libmp3lame", "-b:a", "192k", mp3], check=True)
    print(f"{name}: {n/SR:.2f}s  {os.path.getsize(mp3)//1024}KB")


def env_ad(t, a, d):
    return np.minimum(t / max(a, 1e-4), 1.0) * np.exp(-np.maximum(t - a, 0) / d)


def low_sine(freq_env):
    ph = 2 * np.pi * np.cumsum(freq_env) / SR
    return np.sin(ph)


def make_sub_boom():
    t = t_axis(2.6)
    f = 30 + 46 * np.exp(-t * 3.2)
    body = low_sine(f) * env_ad(t, 0.01, 0.7)
    body += 0.4 * low_sine(f * 2.01) * env_ad(t, 0.008, 0.35)
    n = rng.standard_normal(len(t))
    noise = bp(n, 40, 260) * env_ad(t, 0.004, 0.12) * 1.4
    l = body + noise
    r = body + np.roll(noise, 40) * 0.9
    write("sub_boom", l, r, peak=0.92, drive=1.6)


def make_riser():
    dur = 2.8
    t = t_axis(dur)
    p = t / dur
    f = 140 * (10 ** p)  # 140 -> 1400
    tone = low_sine(f) * (p ** 2.2) * 0.5
    tone += 0.25 * low_sine(f * 2.0) * (p ** 3)
    n = rng.standard_normal(len(t))
    nz = bp(n, 600, 7000) * (p ** 3.4) * 0.9
    l = tone + nz
    r = tone + bp(rng.standard_normal(len(t)), 600, 7000) * (p ** 3.4) * 0.9
    cut = int(SR * 0.02)
    l[-cut:] *= np.linspace(1, 0, cut)
    r[-cut:] *= np.linspace(1, 0, cut)
    write("riser", l, r, peak=0.7)


def heartbeat_once(t0, len_t):
    t = t_axis(len_t)
    out = np.zeros(len(t))
    for dt, amp in ((0.0, 1.0), (0.27, 0.72)):
        tt = t - (t0 + dt)
        m = tt >= 0
        th = np.sin(2 * np.pi * 52 * tt[m]) * np.exp(-tt[m] * 22) * amp
        th += 0.35 * np.sin(2 * np.pi * 98 * tt[m]) * np.exp(-tt[m] * 40) * amp
        out[m] += th
    n = rng.standard_normal(len(t))
    out += bp(n, 30, 140) * np.exp(-((t - t0) * 16) ** 2) * 0.18
    return out


def make_heartbeat():
    t = t_axis(1.15)
    out = np.zeros(len(t))
    for cyc in (0.0, 1.1):
        if cyc > 1.0:
            continue
        for dt, amp in ((0.0, 1.0), (0.24, 0.7)):
            tt = t - (cyc * 0 + dt)
            m = tt >= 0
            th = np.sin(2 * np.pi * 54 * tt[m]) * np.exp(-tt[m] * 24) * amp
            th += 0.4 * np.sin(2 * np.pi * 102 * tt[m]) * np.exp(-tt[m] * 42) * amp
            out[m] += th
    write("heartbeat", out, out, peak=0.85)


def make_whoosh():
    dur = 1.35
    t = t_axis(dur)
    p = t / dur
    bell = np.sin(np.pi * p) ** 2.2
    l = bp(rng.standard_normal(len(t)), 160, 1400) * bell
    r = bp(rng.standard_normal(len(t)), 220, 1800) * bell
    write("whoosh", l, r, peak=0.6)


def make_alarm():
    dur = 3.4
    t = t_axis(dur)
    out = np.zeros(len(t))
    seg = 0.34
    for i in range(int(dur / seg) + 1):
        f = 760 if i % 2 == 0 else 570
        t0 = i * seg
        m = (t >= t0) & (t < t0 + seg * 0.92)
        tt = t[m] - t0
        vib = 1 + 0.01 * np.sin(2 * np.pi * 7 * tt)
        ph = 2 * np.pi * f * tt * vib
        w = np.tanh(3.0 * (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)))
        e = np.minimum(tt / 0.02, 1) * np.minimum((seg * 0.92 - tt) / 0.05, 1)
        out[m] += w * e * 0.5
    n = rng.standard_normal(len(t))
    out += bp(n, 500, 3000) * 0.06
    # echoes
    e1 = np.concatenate([np.zeros(int(0.11 * SR)), out])[:len(t)] * 0.35
    e2 = np.concatenate([np.zeros(int(0.23 * SR)), out])[:len(t)] * 0.2
    l = out + e1
    r = out + e2
    write("alarm_klaxon", l, r, peak=0.62)


def make_glass_pressure():
    dur = 6.0
    t = t_axis(dur)
    hum = 0.5 * np.sin(2 * np.pi * 55 * t) + 0.3 * np.sin(2 * np.pi * 110.3 * t) + 0.18 * np.sin(2 * np.pi * 165 * t)
    trem = 0.75 + 0.25 * np.sin(2 * np.pi * 0.7 * t)
    hum *= trem
    shim = bp(rng.standard_normal(len(t)), 1500, 5200) * (0.12 + 0.1 * np.sin(2 * np.pi * 0.31 * t))
    whine_f = 300 + 220 * (t / dur) ** 2
    whine = low_sine(whine_f) * 0.12 * (t / dur) ** 2
    env = np.minimum(t / 0.6, 1) * np.minimum((dur - t) / 0.8, 1)
    l = (hum + shim + whine) * env
    r = (hum + np.roll(shim, 500) * 0.9 + whine * 0.9) * env
    write("glass_pressure", l, r, peak=0.55)


def make_claw_slash():
    dur = 0.6
    t = t_axis(dur)
    n = bp(rng.standard_normal(len(t)), 1600, 9000) * np.exp(-t * 16)
    ring = np.sin(2 * np.pi * 3100 * t) * np.exp(-t * 20) * 0.25 + np.sin(2 * np.pi * 4300 * t) * np.exp(-t * 26) * 0.15
    low = np.sin(2 * np.pi * 90 * t) * np.exp(-t * 30) * 0.4
    l = n + ring + low
    r = np.roll(n, 18) * 0.95 + ring + low
    write("claw_slash", l, r, peak=0.85, drive=1.3)


def make_bone_crack():
    dur = 1.15
    t = t_axis(dur)
    out = np.zeros(len(t))
    times = [0.02, 0.11, 0.19, 0.36, 0.44, 0.62, 0.69, 0.92]
    for tc in times:
        m = t >= tc
        tt = t[m] - tc
        click = bp(rng.standard_normal(len(tt)), 1100, 5200) * np.exp(-tt * 110)
        out[m] += click * (0.5 + 0.5 * rng.random())
    # thuds
    for tc, amp in ((0.3, 0.8), (0.74, 0.6)):
        m = t >= tc
        tt = t[m] - tc
        out[m] += np.sin(2 * np.pi * 82 * tt) * np.exp(-tt * 26) * amp
    write("bone_crack", out, np.roll(out, 12), peak=0.8, drive=1.2)


def make_beast_screech():
    dur = 1.7
    t = t_axis(dur)
    p = t / dur
    f = 1250 - 850 * p + 60 * np.sin(2 * np.pi * 27 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1.0) - 1
    tone = saw + 0.5 * np.sin(ph * 0.5) + 0.35 * np.sin(ph * 1.5)
    tone = np.tanh(tone * 5.0)
    nz = bp(rng.standard_normal(len(t)), 700, 5200) * 0.6
    env = np.minimum(t / 0.05, 1) * np.exp(-np.maximum(t - 0.3, 0) * 1.9)
    raw = (tone * 0.55 + nz) * env
    raw = bp(raw, 350, 4800)
    echo = np.concatenate([np.zeros(int(0.14 * SR)), raw])[:len(t)] * 0.35
    l = raw + echo
    r = raw + np.concatenate([np.zeros(int(0.19 * SR)), raw])[:len(t)] * 0.35
    write("beast_screech", l, r, peak=0.8, drive=1.8)


def make_stinger():
    dur = 5.2
    t = t_axis(dur)
    env = np.minimum(t / 0.04, 1) * np.exp(-np.maximum(t - 0.5, 0) / 1.9)
    def braam(seed_off):
        r = np.random.default_rng(7 + seed_off)
        out = np.zeros(len(t))
        for f0, amp in ((41.2, 1.0), (61.7, 0.55), (82.4, 0.45), (123.5, 0.22)):
            for k in (-0.006, 0.0, 0.007):
                ff = f0 * (1 + k)
                ph = 2 * np.pi * ff * t + r.random() * 6
                saw = 2 * ((ph / (2 * np.pi)) % 1.0) - 1
                out += amp * saw / 3
        out = np.tanh(out * 2.2)
        return out
    l = braam(0) * env
    r = braam(1) * env
    nz = bp(rng.standard_normal(len(t)), 80, 600) * env * 0.18
    l += nz
    r += np.roll(nz, 300)
    # tail
    tail = np.minimum((dur - t) / 0.9, 1)
    write("stinger_title", l * tail, r * tail, peak=0.82, drive=1.2)


def make_wind():
    dur = 12.0
    t = t_axis(dur)
    def layer(seed):
        r = np.random.default_rng(seed)
        n = r.standard_normal(len(t))
        n = bp(n, 120, 700)
        lfo = 0.55 + 0.25 * np.sin(2 * np.pi * 0.11 * t + r.random() * 6) + 0.2 * np.sin(2 * np.pi * 0.27 * t + r.random() * 6)
        return n * lfo
    l = layer(1)
    r = layer(2)
    fade = np.minimum(t / 0.8, 1) * np.minimum((dur - t) / 1.2, 1)
    write("wind_loop", l * fade, r * fade, peak=0.5)


def make_whisper_air():
    dur = 4.0
    t = t_axis(dur)
    flutter = 0.5 + 0.5 * np.sin(2 * np.pi * 8.5 * t) * np.sin(2 * np.pi * 0.9 * t + 1)
    n = bp(rng.standard_normal(len(t)), 900, 4200) * flutter
    env = np.minimum(t / 0.5, 1) * np.minimum((dur - t) / 0.8, 1)
    e1 = np.concatenate([np.zeros(int(0.17 * SR)), n])[:len(t)] * 0.45
    e2 = np.concatenate([np.zeros(int(0.31 * SR)), n])[:len(t)] * 0.3
    l = (n + e1) * env
    r = (n + e2) * env
    write("whisper_air", l, r, peak=0.45)


def make_ui_beep():
    dur = 0.62
    t = t_axis(dur)
    out = np.zeros(len(t))
    for t0, f in ((0.0, 880.0), (0.16, 1174.7), (0.32, 1568.0)):
        m = (t >= t0) & (t < t0 + 0.11)
        tt = t[m] - t0
        out[m] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2 * tt)) * np.exp(-tt * 34) * 0.5
    write("ui_beep", out, np.roll(out, 30), peak=0.6)


def make_stamp():
    dur = 0.65
    t = t_axis(dur)
    thud = np.sin(2 * np.pi * (74 - 30 * t) * t) * np.exp(-t * 30)
    slap = bp(rng.standard_normal(len(t)), 500, 3200) * np.exp(-t * 55) * 0.6
    click = np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 140) * 0.25
    l = thud + slap + click
    write("stamp", l, np.roll(l, 16), peak=0.85, drive=1.25)


def make_rumble_crack():
    dur = 5.8
    t = t_axis(dur)
    p = t / dur
    noise = bp(rng.standard_normal(len(t)), 22, 110)
    env = (p ** 2.0) * np.minimum((dur - t) / 0.4, 1)
    rum = noise * env * 3.2
    crack = np.zeros(len(t))
    for tc in (1.4, 2.3, 3.1, 3.55, 4.0, 4.32, 4.6, 4.85, 5.05):
        m = t >= tc
        tt = t[m] - tc
        crack[m] += bp(rng.standard_normal(len(tt)), 900, 6500) * np.exp(-tt * 85) * (0.25 + 0.5 * rng.random())
    whine_f = 180 + 620 * p ** 2.2
    whine = low_sine(whine_f) * 0.16 * (p ** 3) * np.minimum((dur - t) / 0.25, 1)
    l = rum + crack + whine
    r = np.roll(rum, 220) * 0.95 + np.roll(crack, 30) * 0.9 + np.roll(whine, 90)
    write("rumble_crack", l, r, peak=0.85, drive=1.3)


def make_body_thud():
    dur = 0.6
    t = t_axis(dur)
    f = 46 + 34 * np.exp(-t * 18)
    th = low_sine(f) * np.exp(-t * 16)
    slap = bp(rng.standard_normal(len(t)), 180, 1500) * np.exp(-t * 60) * 0.55
    l = th + slap
    write("body_thud", l, np.roll(l, 20), peak=0.85, drive=1.3)


def make_gong():
    dur = 7.5
    t = t_axis(dur)
    out = np.zeros(len(t))
    for f0, amp, dec in ((73.4, 1.0, 0.55), (110.5, 0.5, 0.75), (154.3, 0.42, 0.9), (219.6, 0.3, 1.2),
                         (297.1, 0.2, 1.5), (412.0, 0.14, 1.9), (588.0, 0.09, 2.4)):
        for det in (-0.004, 0.0, 0.005):
            f = f0 * (1 + det)
            out += amp / 3 * np.sin(2 * np.pi * f * t + 0.4 * np.sin(2 * np.pi * 0.7 * t)) * np.exp(-t * dec)
    bloom = np.minimum(t / 0.045, 1)
    out = np.tanh(out * 1.8) * bloom
    out *= np.minimum((dur - t) / 1.2, 1)
    write("gong", out, np.roll(out, 170), peak=0.82)


def make_glass_hit():
    dur = 0.9
    t = t_axis(dur)
    out = np.zeros(len(t))
    for f, amp, dec in ((1740, 0.5, 9), (2810, 0.4, 12), (3980, 0.3, 16), (5230, 0.22, 22)):
        out += amp * np.sin(2 * np.pi * f * t) * np.exp(-t * dec)
    out += bp(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t * 70) * 0.6
    write("glass_hit", out, np.roll(out, 60) * 0.92, peak=0.75)


if __name__ == "__main__":
    make_sub_boom()
    make_riser()
    make_heartbeat()
    make_whoosh()
    make_alarm()
    make_glass_pressure()
    make_claw_slash()
    make_bone_crack()
    make_beast_screech()
    make_stinger()
    make_wind()
    make_whisper_air()
    make_ui_beep()
    make_stamp()
    make_rumble_crack()
    make_body_thud()
    make_gong()
    make_glass_hit()
