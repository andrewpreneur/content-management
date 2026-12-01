"""bites.json → plan.json: where every bite sits in the montage, the music offset (drop lands on 'left behind'), the title card."""
import json
B = json.load(open('bites.json'))
W = [w for s in json.load(open('/home/user/work/pod2/tx/transcript.json'))['segments'] for w in s['words']]
starts = sorted(w['s'] for w in W); ends = sorted(w['e'] for w in W)
def prev_end(t): return max([e for e in ends if e <= t + 1e-3] or [0])
def next_start(t): return min([s for s in starts if s >= t - 1e-3] or [t + 1])
DROP, LIFT = 41.2, 51.5          # track 871: the drop and the big lift
G = 0.16
t = 0.0; plan = []
for i, b in enumerate(B):
    pe = prev_end(b['t0'] - 0.01); ns = next_start(b['t1'] + 0.01)
    a = max(b['t0'] - 0.07, (pe + b['t0']) / 2) if pe < b['t0'] else b['t0'] - 0.02
    z = min(b['t1'] + 0.12, (b['t1'] + ns) / 2) if ns > b['t1'] else b['t1'] + 0.02
    seg = {**b, 'src': [round(a, 3), round(z, 3)], 'at': round(t, 3), 'dur': round(z - a, 3)}
    seg['words'] = [[w, round(s - a + t, 3), round(e - a + t, 3)] for w, s, e in b['words']]
    plan.append(seg); t += z - a + G
end = t - G
drop_bite = next(p for p in plan if p.get('drop'))
t_left = next(s for w, s, e in drop_bite['words'] if w.lower().startswith(drop_bite['slam_at']))
music_off = DROP - t_left                     # music time = montage time + music_off
t_slam = LIFT - music_off
title0 = end + 0.2
print(f'end of bites {end:.2f}s, "left" at {t_left:.2f}s, music offset {music_off:+.2f}s, title slam at {t_slam:.2f}s (title starts {title0:.2f})')
total = round(max(t_slam, title0 + 1.4) + 2.6, 2)
json.dump({'bites': plan, 'end': round(end, 3), 'musicOff': round(music_off, 3), 'title0': round(title0, 3), 'slam': round(max(t_slam, title0 + 1.4), 3), 'total': total}, open('plan.json', 'w'), indent=1)
print('total', total)
