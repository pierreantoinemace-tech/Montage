"""Post-traitement émotionnel de la voix (sans changer le calage) + remixage + remplacement de l'audio des MP4."""
import os, subprocess, sys, importlib.util, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('m3', os.path.join(HERE, 'montage.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
SR = 48000
wt = m.wt

def ff(args):
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args, check=True)

def load(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; return a

def save(p, a):
    w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()

src = os.path.join(HERE, 'voix.wav')
base = load(src)
n = len(base)
# variantes traitées sur toute la piste (même durée), puis fondues par segments
variants = {
    'global': 'acompressor=threshold=-20dB:ratio=3:attack=5:release=120,equalizer=f=110:t=q:w=1:g=4,equalizer=f=3200:t=q:w=1.5:g=2',
    'triste': 'asetrate=48000*0.93,atempo=1.0752688,aresample=48000,lowpass=f=5500,aecho=0.8:0.75:70|140|260:0.35|0.25|0.15,volume=0.85',
    'loin': 'highpass=f=500,lowpass=f=2800,aecho=0.7:0.6:90|180:0.4|0.25,volume=0.7',
    'drama': 'equalizer=f=110:t=q:w=1:g=5,aecho=0.8:0.8:180|360:0.35|0.2',
}
out = {}
for k, flt in variants.items():
    p = os.path.join(HERE, f'_v_{k}.wav')
    ff(['-i', src, '-af', flt, '-ar', str(SR), '-ac', '1', p])
    a = load(p)
    a = np.pad(a, (0, max(0, n - len(a))))[:n]
    out[k] = a
res = out['global'].copy()

def blend(name, t0, t1, fade=0.06):
    i0, i1 = int(t0 * SR), int(t1 * SR)
    f = int(fade * SR)
    env = np.ones(i1 - i0)
    env[:f] = np.linspace(0, 1, f); env[-f:] = np.linspace(1, 0, f)
    res[i0:i1] = res[i0:i1] * (1 - env) + out[name][i0:i1] * env

blend('drama', 0.0, 4.4)                                  # hook
blend('triste', wt("L'UN") - 0.08, wt('PLEURE') + 0.95)   # « L'un d'eux… pleure »
blend('loin', wt("C'EST", 25) - 0.05, wt("C'EST", 25) + 0.45)  # « c'est lui ? »
blend('drama', wt('ARRÊTENT') - 0.3, wt('ARRÊTENT') + 1.6)    # « ils arrêtent tous de bouger »
peak = np.abs(res).max(); res *= 0.97 / peak
save(os.path.join(HERE, 'voix_fx.wav'), res)
for k in variants:
    os.remove(os.path.join(HERE, f'_v_{k}.wav'))

# sanglot de monstre sous « pleure »
sys.path.insert(0, m.SURVIE)
import sfx
t = sfx._t(1.6)
f0 = 330 * np.exp(-t * 0.5) * (1 + 0.06 * np.sin(2 * np.pi * 6 * t))
sob = np.sin(2 * np.pi * np.cumsum(f0) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.2 * t) ** 2)
sob = (sob + 0.4 * sfx._bp(sfx.rng.standard_normal(len(t)), 300, 1800)) * sfx._env(len(t), 0.08, 0.6) * 0.5
ep = m.build()
ev = m.events(ep) + [(wt("L'UN") - 0.2, sob, 0.9), (wt('PLEURE') + 0.6, 'sniff', 0.6)]
long = os.path.join(HERE, 'voix_long.wav')
ff(['-i', os.path.join(HERE, 'voix_fx.wav'), '-af', f'loudnorm=I=-14:TP=-1.5:LRA=11,apad=whole_dur={m.END}', '-t', str(m.END), '-ar', '48000', '-ac', '1', long])
ev = [(ep.cuts[k] - 0.12, 'whoosh', 0.35) for k in range(1, len(ep.plan))] + ev
sfx.mix(long, ev, os.path.join(HERE, 'mix.wav'), level=0.38)
for name in ('imitateurs_p3_4k.mp4', 'imitateurs_p3_1080.mp4'):
    p = os.path.join(HERE, name); tmp = p + '.tmp.mp4'
    ff(['-i', p, '-i', os.path.join(HERE, 'mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
        '-t', str(m.END), '-movflags', '+faststart', tmp])
    os.replace(tmp, p)
print('ok')
