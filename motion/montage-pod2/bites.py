"""Pod2 (Blake Coker, Task Engine) montage: the moments, picked by hand from the transcript (Dec 1). Each bite = exact words."""
import json
W = [w for s in json.load(open('/home/user/work/pod2/tx/transcript.json'))['segments'] for w in s['words']]
norm = lambda x: ''.join(c for c in x.lower() if c.isalnum() or c == "'")
def find(phrase, near):
    p = [norm(x) for x in phrase.split()]
    best = None
    for i in range(len(W) - len(p) + 1):
        if all(norm(W[i + j]['w']) == p[j] for j in range(len(p))):
            d = abs(W[i]['s'] - near)
            if best is None or d < best[0]: best = (d, i)
    if best is None: raise SystemExit(f'not found: {phrase}')
    i = best[1]; ws = W[i:i + len(p)]
    return {'t0': ws[0]['s'], 't1': ws[-1]['e'], 'words': [[w['w'], w['s'], w['e']] for w in ws]}
# who: A = Andrew (left seat), B = Blake (right seat). frame: tight | medium | wide. em = words in colour. slam = full-screen words.
BITES = [
  dict(who='A', near=174.7, frame='medium', text="that's probably one of the biggest headaches that I've dealt with.", em=['biggest', 'headaches']),
  dict(who='B', near=52.0, frame='tight', text="people were asking for a better task management system that they could use so they didn't have to use a third party.", em=['task', 'management', 'third', 'party.'], lower=('Blake Coker', 'Founder, Task Engine')),
  dict(who='B', near=58.7, frame='medium', text="So that's when Task Engine came to mind and we started building it", em=['Task', 'Engine']),
  dict(who='B', near=334.5, frame='tight', text="Not looking desperate.", em=['desperate.'], slam='NOT LOOKING DESPERATE'),
  dict(who='B', near=350.1, frame='medium', text="I just walked in with a little notepad and I just kept my mouth shut", em=['notepad', 'mouth', 'shut']),
  dict(who='B', near=365.6, frame='tight', text="they'll tell you if you'll just sit there and listen long enough.", em=['listen']),
  dict(who='B', near=444.8, frame='medium', text="Everybody talks about speed to lead and speed, but I think about speed to support.", em=['support.'], slam_at='support.', slam='SPEED TO SUPPORT'),
  dict(who='B', near=493.4, frame='tight', text="When you first log into task engine, it literally has an AI set up for you", em=['AI']),
  dict(who='B', near=501.9, frame='medium', text="and it will go in and set up your workspace, your first few spaces, your list, and task immediately.", em=['immediately.']),
  dict(who='A', near=539.7, frame='tight', text="we have a new client, set it up, and then it'll be set up immediately.", em=['new', 'client,'], lower=('Andrew George', 'Host')),
  dict(who='A', near=543.0, frame='medium', text="I think if people aren't preparing for that right now, they're gonna get left behind.", em=['left', 'behind.'], slam_at='left', slam='LEFT BEHIND', drop=True),
  dict(who='B', near=602.9, frame='tight', text="find one thing that you can offer someone and don't try to do too much.", em=['one', 'thing']),
]
out = []
for b in BITES:
    f = find(b['text'], b['near']); out.append({**{k: v for k, v in b.items() if k not in ('near',)}, **f})
json.dump(out, open('bites.json', 'w'), indent=1)
tot = sum(x['t1'] - x['t0'] for x in out)
for x in out: print(f"{x['who']} {x['t0']:7.2f}-{x['t1']:7.2f} ({x['t1']-x['t0']:4.1f}s) {x['text'][:70]}")
print(f'{tot:.1f} s of speech in {len(out)} bites')
