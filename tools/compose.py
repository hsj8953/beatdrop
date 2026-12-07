"""Original test songs for the rhythm game + charts derived from the composition events."""
import numpy as np, json, random, subprocess, os
from scipy.signal import butter, lfilter

SR = 44100
OUT = os.path.join(os.path.dirname(__file__), '..')
os.makedirs(os.path.join(OUT, 'songs'), exist_ok=True)

def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)

def lp(x, fc, order=2):
    b, a = butter(order, min(fc, SR/2-100) / (SR/2), 'low'); return lfilter(b, a, x)
def hp(x, fc, order=2):
    b, a = butter(order, fc / (SR/2), 'high'); return lfilter(b, a, x)

def env(n, a=0.005, d=0.1, s=0.6, r=0.05, dur=None):
    t = np.arange(n) / SR
    e = np.ones(n) * s
    an = int(a*SR); dn = int(d*SR)
    e[:an] = np.linspace(0, 1, an) if an else 1
    if dn: e[an:an+dn] = np.linspace(1, s, len(e[an:an+dn]))
    if dur is not None:
        rs = int(dur*SR)
        if rs < n:
            tail = n - rs
            e[rs:] = e[min(rs, n-1)] * np.linspace(1, 0, tail)
    return e

# ---------- instruments ----------
def kick(punch=1.0):
    n = int(0.35*SR); t = np.arange(n)/SR
    f = 50 + 120*np.exp(-t*35)
    ph = 2*np.pi*np.cumsum(f)/SR
    x = np.sin(ph) * np.exp(-t*9) * punch
    x[:200] += np.random.randn(200)*0.3*np.linspace(1,0,200)
    return np.tanh(x*1.6)

def snare():
    n = int(0.22*SR); t = np.arange(n)/SR
    noise = hp(np.random.randn(n), 1200) * np.exp(-t*18)
    tone = np.sin(2*np.pi*190*t) * np.exp(-t*30)
    return (noise*0.55 + tone*0.5)

def clap():
    n = int(0.2*SR); t = np.arange(n)/SR
    x = hp(np.random.randn(n), 900)
    e = np.zeros(n)
    for o in (0, 0.01, 0.02):
        i = int(o*SR); e[i:] += np.exp(-(t[:n-i])*40)
    return x*e*0.35

def hat(open_=False):
    n = int((0.25 if open_ else 0.05)*SR); t = np.arange(n)/SR
    x = hp(np.random.randn(n), 7000, 3)
    return x * np.exp(-t*(10 if open_ else 70)) * 0.28

def saw(f, n, detune=0.0):
    t = np.arange(n)/SR
    x = 2*((t*f) % 1) - 1
    if detune:
        x = 0.5*x + 0.5*(2*((t*f*(1+detune)) % 1) - 1)
    return x

def sq(f, n, pw=0.5):
    t = np.arange(n)/SR
    return np.where((t*f) % 1 < pw, 1.0, -1.0)

def bass_note(m, dur, kind='saw'):
    n = int((dur+0.05)*SR)
    f = mtof(m)
    x = saw(f, n) if kind == 'saw' else np.sin(2*np.pi*f*np.arange(n)/SR)
    x = lp(x, 500 if kind == 'saw' else 2000)
    x += 0.6*np.sin(2*np.pi*f*np.arange(n)/SR)
    return x * env(n, 0.005, 0.15, 0.7, dur=dur) * 0.45

def lead_note(m, dur, timbre):
    n = int((dur+0.15)*SR)
    f = mtof(m)
    t = np.arange(n)/SR
    vib = 1 + 0.004*np.sin(2*np.pi*5.5*t)*np.clip((t-0.15)*4, 0, 1)
    if timbre == 'square':
        ph = np.cumsum(f*vib)/SR
        x = np.where(ph % 1 < 0.5, 1.0, -1.0); x = lp(x, 3500)
    elif timbre == 'pluck':
        x = saw(f, n, 0.006); x = lp(x, 2800) * np.exp(-t*5)
    elif timbre == 'bell':
        x = np.sin(2*np.pi*f*t + 1.8*np.sin(2*np.pi*f*3.5*t)*np.exp(-t*4))
    else:  # supersaw
        ph = np.cumsum(f*vib)/SR
        x = sum(2*((ph*(1+d)) % 1)-1 for d in (-0.012, -0.005, 0, 0.005, 0.012))/5
        x = lp(x, 4500)
    return x * env(n, 0.008, 0.12, 0.65, dur=dur) * 0.30

def pad_chord(ms, dur):
    n = int((dur+0.3)*SR)
    x = sum(saw(mtof(m), n, 0.008) for m in ms) / len(ms)
    x = lp(x, 1400)
    return x * env(n, 0.25, 0.3, 0.8, dur=dur) * 0.16

# ---------- composition ----------
SCALES = {'minor': [0, 2, 3, 5, 7, 8, 10], 'major': [0, 2, 4, 5, 7, 9, 11]}

def chord_tones(root, quality):
    return [root, root + (3 if quality == 'm' else 4), root + 7]

def make_motif(rng, scale_notes, chord, bars=2, density=0.6):
    """returns list of (start16, len16, midi) over `bars` bars"""
    notes = []
    patterns = [
        [0, 3, 6, 8, 10, 12, 14], [0, 2, 4, 6, 8, 11, 14], [0, 3, 6, 10, 12],
        [0, 4, 6, 8, 12, 14], [0, 2, 3, 6, 8, 10, 12, 13], [0, 6, 8, 12],
    ]
    cur = rng.choice(chord) + 12
    for b in range(bars):
        pat = rng.choice(patterns)
        if density < 0.5: pat = [p for p in pat if p % 4 == 0 or rng.random() < 0.3]
        for i, p in enumerate(pat):
            nxt = pat[i+1] if i+1 < len(pat) else 16
            ln = nxt - p
            strong = p % 4 == 0
            cands = [m for m in scale_notes if abs(m - cur) <= 5 and m != cur] or scale_notes
            if strong:
                ct = [m for m in cands if (m % 12) in [c % 12 for c in chord]]
                cands = ct or cands
            cur = rng.choice(cands)
            notes.append((b*16 + p, ln, cur))
    return notes

class Song:
    def __init__(self, sid, title, bpm, root, mode, prog, timbre, sections, seed, hat16=False):
        self.sid, self.title, self.bpm = sid, title, bpm
        self.root, self.mode, self.prog = root, mode, prog
        self.timbre, self.sections, self.hat16 = timbre, sections, hat16
        self.rng = random.Random(seed); np.random.seed(seed)
        self.s16 = 60 / bpm / 4
        self.events = []  # (time, kind, midi or None, dur)

    def render(self):
        rng = self.rng
        lead_start = 0.6
        total_bars = sum(b for _, b in self.sections)
        dur = total_bars * 16 * self.s16 + 2.5
        L = np.zeros(int(dur*SR) + SR); R = np.zeros_like(L)
        def add(x, t, pan=0.0, g=1.0):
            i = int((t + lead_start) * SR)
            j = min(i + len(x), len(L))
            L[i:j] += x[:j-i] * g * (1 - max(pan, 0))
            R[i:j] += x[:j-i] * g * (1 + min(pan, 0))
        scale = SCALES[self.mode]
        scale_notes = [self.root + 60 + o + 12*k for k in (-1, 0, 1) for o in scale]
        scale_notes = [m for m in scale_notes if 62 <= m <= 86]
        # motifs per chord pair
        motifs = {}
        bar = 0
        K, S, H = kick(), snare(), hat()
        OH, C = hat(True), clap()
        for sec, nb in self.sections:
            for b in range(nb):
                cidx = (bar) % len(self.prog)
                croot, q = self.prog[cidx]
                chord = [self.root + 48 + c for c in chord_tones(croot, q)]
                t0 = bar * 16 * self.s16
                beat = 4 * self.s16
                # pad
                if sec in ('intro', 'verse', 'break', 'build', 'drop', 'outro'):
                    add(pad_chord([c + 12 for c in chord], 16*self.s16), t0, 0, 1.0 if sec in ('break', 'intro', 'outro') else 0.7)
                # drums
                if sec in ('verse', 'drop', 'build'):
                    for bt in range(4):
                        t = t0 + bt*beat
                        if sec == 'build':
                            continue
                        add(K, t, 0, 0.9); self.events.append((t, 'kick', None, 0))
                        if bt in (1, 3):
                            add(S if sec == 'drop' else C, t, 0, 0.8); self.events.append((t, 'snare', None, 0))
                    if sec == 'build':
                        steps = 4 if b < nb//2 else (8 if b < nb-1 else 16)
                        for k in range(steps):
                            t = t0 + k*(16//steps)*self.s16
                            add(S, t, 0, 0.35 + 0.5*(b*steps+k)/(nb*steps)); self.events.append((t, 'snare', None, 0))
                    # hats
                    hs = 16 if (self.hat16 and sec == 'drop') else 8
                    for k in range(hs):
                        t = t0 + k*(16//hs)*self.s16
                        off = (k*(16//hs)) % 4 == 2
                        if sec == 'build': continue
                        add(OH if (off and sec == 'drop' and not self.hat16) else H, t, 0.3 if k % 2 else -0.3, 0.9)
                        self.events.append((t, 'hat', None, 0))
                    # bass
                    if sec != 'build':
                        for k in range(0, 16, 2 if sec == 'drop' else 4):
                            t = t0 + k*self.s16
                            m = chord[0] - 12 + (12 if (sec == 'drop' and k % 4 == 2) else 0)
                            add(bass_note(m, (2 if sec == 'drop' else 4)*self.s16*0.9), t, 0, 1.0)
                            self.events.append((t, 'bass', m, 0))
                elif sec in ('intro', 'outro', 'break'):
                    for bt in range(0, 4, 2 if sec == 'break' else 1):
                        t = t0 + bt*beat
                        if sec == 'intro' and b < nb//2: continue
                        add(H, t, 0.2, 0.8); self.events.append((t, 'hat', None, 0))
                    if sec != 'break':
                        add(bass_note(chord[0]-12, 14*self.s16, 'sine'), t0, 0, 0.6)
                        self.events.append((t0, 'bass', chord[0]-12, 0))
                # lead melody
                if sec in ('verse', 'drop', 'break'):
                    key = (sec, cidx // 2)
                    if b % 2 == 0:
                        if key not in motifs:
                            motifs[key] = make_motif(rng, scale_notes, [c+12 for c in chord], 2,
                                                     0.4 if sec == 'break' else (0.9 if sec == 'drop' else 0.6))
                        cur_m = motifs[key]
                    for (st, ln, m) in cur_m:
                        if st // 16 != b % 2: continue
                        t = t0 + (st % 16) * self.s16
                        d = ln * self.s16 * (0.95 if ln >= 4 else 0.8)
                        tim = self.timbre if sec != 'break' else 'bell'
                        mm = m + (12 if (sec == 'drop' and self.timbre == 'pluck') else 0)
                        add(lead_note(mm, d, tim), t, 0.15, 1.0 if sec == 'drop' else 0.85)
                        if sec == 'drop':
                            add(lead_note(m - 12, d, tim), t, -0.15, 0.45)
                        self.events.append((t, 'lead', m, ln*self.s16))
                bar += 1
        mix = np.stack([L, R], 1)
        # simple bus compression-ish + normalize
        mix = np.tanh(mix * 1.1)
        mix /= np.max(np.abs(mix)) * 1.08
        end = int((dur + lead_start) * SR)
        mix = mix[:end]
        fade = int(1.5*SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
        self.duration = len(mix) / SR
        self.offset = lead_start
        wav = os.path.join('/tmp', self.sid + '.wav')
        import scipy.io.wavfile as wf
        wf.write(wav, SR, (mix * 32767).astype(np.int16))
        if not os.environ.get('CHARTS_ONLY'):
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-b:a', '160k',
                            os.path.join(OUT, 'songs', self.sid + '.mp3')], check=True)
        self.events.sort(key=lambda e: e[0])
        return self

# ---------- charting ----------
def build_chart(song, keys, diff):
    s16 = song.s16
    ev = song.events
    q = lambda t: round(t / s16)
    lead = [(q(t), m, d) for t, k, m, d in ev if k == 'lead']
    kicks = sorted({q(t) for t, k, *_ in ev if k == 'kick'})
    snares = sorted({q(t) for t, k, *_ in ev if k == 'snare'})
    hats = sorted({q(t) for t, k, *_ in ev if k == 'hat'})
    basses = sorted({q(t) for t, k, *_ in ev if k == 'bass'})
    notes = {}  # step -> list of (lane, holdlen_steps)
    used = {}
    def put(step, lane, hold=0):
        notes.setdefault(step, [])
        if any(l == lane for l, _ in notes[step]): return False
        # avoid overlapping a hold on same lane
        for st, lst in notes.items():
            for l, h in lst:
                if l == lane and h and st < step <= st + h + 1: return False
        notes[step].append((lane, hold)); return True

    rng = random.Random(hash((song.sid, keys, diff)) & 0xffff)
    mid = (keys - 1) / 2
    if diff == 'EASY':
        # melody on quarter grid + kicks on downbeats when no melody
        prev = None; last_lane = None
        for st, m, d in lead:
            if st % 4 and (st % 2 or rng.random() < 0.7): continue
            if prev is not None and st - prev < 3: continue
            lane = lane_for(m, last_lane, prev_m, keys) if last_lane is not None else int(mid)
            put(st, lane); prev, last_lane, prev_m = st, lane, m
        mel_steps = set(notes)
        for st in kicks:
            if st % 16 == 0 and not any(abs(st - s) < 4 for s in mel_steps):
                put(st, rng.choice([0, keys-1]))
    else:
        hard = diff in ('HARD', 'EXPERT'); expert = diff == 'EXPERT'
        last_lane, prev_m = None, None
        for st, m, d in lead:
            hold = 0
            dsteps = round(d / s16)
            if dsteps >= (3 if expert else 4 if hard else 6): hold = dsteps - 1
            lane = lane_for(m, last_lane, prev_m, keys) if last_lane is not None else int(mid)
            put(st, lane, hold); last_lane, prev_m = lane, m
        side = [0, keys - 1] if keys == 4 else [0, 1, keys - 2, keys - 1]
        lead_steps = {st for st, _, _ in lead}
        for st in kicks:
            if hard or st % 8 == 0:
                cand = [l for l in side if not any(x == l for x, _ in notes.get(st, []))]
                busy = notes.get(st, [])
                if cand and (hard or st not in lead_steps):
                    # place far from melody lane
                    if busy: cand.sort(key=lambda l: -abs(l - busy[0][0]))
                    put(st, cand[0])
        if hard:
            for st in snares:
                busy = notes.get(st, [])
                if len(busy) < (3 if expert else 2):
                    free = [l for l in range(keys) if all(l != x for x, _ in busy)]
                    free.sort(key=lambda l: abs(l - (keys - 1 - (busy[0][0] if busy else 0))))
                    put(st, free[0])
            # 16th hats → fill gaps in drops only where nothing nearby
            for st in hats:
                if st in notes or (not expert and ((st-1) in notes or (st+1) in notes)): continue
                if expert or rng.random() < 0.55:
                    put(st, rng.randrange(keys))
            if expert:
                for st, m, d in lead:
                    if st % 4 == 0 and st in notes and len(notes[st]) == 1:
                        l0 = notes[st][0][0]; put(st, keys - 1 - l0 if keys - 1 - l0 != l0 else (l0 + 1) % keys)
                for st in basses:
                    if st in notes or (st-1) in notes or (st+1) in notes: continue
                    put(st, rng.choice([0, keys - 1]))
        else:
            for st in snares:
                if st % 8 == 4 and st not in notes and (st-1) not in notes and rng.random() < 0.6:
                    put(st, keys - 1 - (notes[max(s for s in notes if s < st)][0][0] if any(s < st for s in notes) else 0))
    out = []
    for st in sorted(notes):
        for lane, hold in notes[st]:
            t = round(st * s16 + song.offset, 4)
            out.append([t, lane, round(hold * s16, 4)])
    return out

def lane_for(m, last_lane, prev_m, keys):
    if prev_m is None: return keys // 2
    dm = m - prev_m
    if dm == 0: step = 0
    else: step = int(np.sign(dm)) * (1 if abs(dm) <= 3 else 2)
    lane = last_lane + step
    if lane < 0: lane = 1 if keys > 1 else 0
    if lane >= keys: lane = keys - 2
    if dm != 0 and lane == last_lane: lane = (lane + 1) % keys
    return lane

SONGS = [
    Song('neon-run', 'Neon Run', 128, 9, 'minor', [(0, 'm'), (8, ''), (3, ''), (10, '')], 'supersaw',
         [('intro', 4), ('verse', 8), ('build', 4), ('drop', 8), ('break', 4), ('build', 2), ('drop', 8), ('outro', 2)], 11),
    Song('sakura-drift', 'Sakura Drift', 112, 2, 'major', [(0, ''), (7, ''), (9, 'm'), (5, '')], 'pluck',
         [('intro', 4), ('verse', 8), ('break', 4), ('build', 2), ('drop', 8), ('verse', 4), ('drop', 8), ('outro', 2)], 7),
    Song('overclock', 'Overclock', 160, 4, 'minor', [(0, 'm'), (5, 'm'), (10, ''), (7, '')], 'square',
         [('intro', 4), ('verse', 8), ('build', 4), ('drop', 12), ('break', 4), ('build', 2), ('drop', 12), ('outro', 2)], 23, hat16=True),
]

LEVELS = {'neon-run': (3, 7, 10, 12), 'sakura-drift': (2, 5, 8, 10), 'overclock': (4, 9, 13, 15)}
if os.environ.get('CHARTS_ONLY'):
    old = {x['id']: x for x in json.load(open(os.path.join(OUT, 'songs.json')))}
    for s_ in SONGS:
        s_.render()
        o = old[s_.sid]
        for k in (4, 6): o['charts'][str(k)]['EXPERT'] = build_chart(s_, k, 'EXPERT')
        o['levels']['EXPERT'] = LEVELS[s_.sid][3]
        print(s_.sid, {k: {d: len(v) for d, v in o['charts'][k].items()} for k in ('4', '6')})
    json.dump(list(old.values()), open(os.path.join(OUT, 'songs.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    raise SystemExit
meta = []
for s in SONGS:
    s.render()
    charts = {}
    for k in (4, 6):
        charts[str(k)] = {d: build_chart(s, k, d) for d in ('EASY', 'NORMAL', 'HARD')}
    lv = LEVELS[s.sid]
    for k in (4, 6): charts[str(k)]['EXPERT'] = build_chart(s, k, 'EXPERT')
    info = {'id': s.sid, 'title': s.title, 'artist': 'Claude (오리지널 테스트 곡)', 'bpm': s.bpm,
            'duration': round(s.duration, 2), 'file': f'songs/{s.sid}.mp3',
            'levels': {'EASY': lv[0], 'NORMAL': lv[1], 'HARD': lv[2], 'EXPERT': lv[3]}, 'charts': charts}
    meta.append(info)
    print(s.sid, round(s.duration, 1), {k: {d: len(v) for d, v in c.items()} for k, c in charts.items()})
json.dump(meta, open(os.path.join(OUT, 'songs.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
