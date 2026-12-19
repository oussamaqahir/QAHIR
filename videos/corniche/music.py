import numpy as np, wave
SR = 44100; BPM = 100; BEAT = 60 / BPM; BAR = 4 * BEAT
NB = 44
N = int(NB * BAR * SR) + SR
L = np.zeros(N); Rr = np.zeros(N)
def note(m): return 440 * 2 ** ((m - 69) / 12)
def lp(x, a):
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
def saw(f, n, det=0.0):
    t = np.arange(n) / SR; return 2 * ((t * f * (1 + det)) % 1) - 1
def put(buf, t, sig, g=1.0):
    i = int(t * SR); e = min(len(buf), i + len(sig)); buf[i:e] += sig[:e - i] * g
# sections (mesures) : intro 0-4, prep 4-10, road 10-17, spot 17-31, night 31-38, outro 38-44
CH = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]   # Am F C G
def section(bar):
    if bar < 4: return 'intro'
    if bar < 10: return 'prep'
    if bar < 17: return 'road'
    if bar < 31: return 'spot'
    if bar < 38: return 'night'
    return 'outro'
rng = np.random.default_rng(1)
kick_n = int(0.35 * SR); tk = np.arange(kick_n) / SR
KICK = np.sin(2 * np.pi * (45 + 90 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 9)
cn = int(0.2 * SR); CLAP = rng.standard_normal(cn) * np.exp(-np.arange(cn) / SR * 25); CLAP = CLAP - lp(CLAP, 0.08)
hn = int(0.05 * SR); HAT = rng.standard_normal(hn) * np.exp(-np.arange(hn) / SR * 90); HAT = HAT - lp(HAT, 0.4)
for bar in range(NB):
    sec = section(bar); t0 = bar * BAR; root, chord = CH[bar % 4]
    n = int(BAR * SR)
    # nappe
    pad = sum(saw(note(m + 12), n, d) for m in chord for d in (-0.004, 0.004)) / 6
    cut = {'intro': 0.03, 'prep': 0.05, 'road': 0.12, 'spot': 0.06, 'night': 0.025, 'outro': 0.04}[sec]
    pad = lp(pad, cut) * np.minimum(1, np.arange(n) / (0.3 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.1 * SR))
    put(L, t0, pad, 0.35); put(Rr, t0, pad, 0.35)
    # basse
    if sec != 'intro':
        for k in range(8):
            bn = int(BEAT / 2 * SR * 0.9); b = lp(saw(note(root - 12), bn), 0.04) * np.exp(-np.arange(bn) / SR * 3)
            g = 0.5 if sec in ('road', 'outro') else 0.3
            put(L, t0 + k * BEAT / 2, b, g); put(Rr, t0 + k * BEAT / 2, b, g)
    # batterie
    if sec in ('prep', 'road', 'spot', 'night', 'outro'):
        kicks = range(4) if sec in ('road', 'outro') or (sec == 'prep' and bar >= 7) else (0, 2)
        for k in kicks: put(L, t0 + k * BEAT, KICK, 0.9); put(Rr, t0 + k * BEAT, KICK, 0.9)
        if sec in ('road', 'outro', 'spot'):
            for k in (1, 3): put(L, t0 + k * BEAT, CLAP, 0.35); put(Rr, t0 + k * BEAT, CLAP, 0.35)
        for k in range(8):
            g = 0.18 if k % 2 else 0.10
            put(L, t0 + k * BEAT / 2, HAT, g); put(Rr, t0 + k * BEAT / 2 + 0.004, HAT, g)
    # arpege en route et en fin
    if sec in ('road', 'outro', 'spot'):
        for k in range(8):
            m = chord[k % 3] + 24; an = int(BEAT / 2 * SR)
            a = lp(saw(note(m), an), 0.15) * np.exp(-np.arange(an) / SR * 8)
            put(L, t0 + k * BEAT / 2, a, 0.12); put(Rr, t0 + k * BEAT / 2 + 0.01, a, 0.12)
# montee (riser) avant le drop (mesure 10) et avant l'outro
for start_bar in (8, 36):
    rn = int(2 * BAR * SR); r = rng.standard_normal(rn); r = r - lp(r, 0.2)
    r *= np.linspace(0, 1, rn) ** 2
    put(L, start_bar * BAR, r, 0.15); put(Rr, start_bar * BAR, r, 0.15)
st = np.stack([L, Rr], 1); st /= np.abs(st).max() * 1.05
with wave.open('/tmp/claude-0/s/068533681997/scratchpad/corn/music.wav', 'w') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print('ok', NB * BAR)
