import json, sys
sys.path.insert(0, '/home/user/content-management/tools')
import formats as F
S = json.load(open('/home/user/content-management/outputs/neutral-style-samples-2026-11-30/neutral.json')); c = S['clips'][0]
words = json.load(open('/home/user/work/neutral/bank/neutral-01.words.json'))
spk = json.load(open('/home/user/work/formats/neutral-01/speakers.json'))
Fr = F.Frame(spk); segs = spk['segments']; W = F.flags(words, c['title']); B = F.beats(W, segs, Fr)
nf = 651; cut = []
for b in B:
    if any(it[4] for it in b[3]): cut += [n for n in range(int(b[0] * 30) - 2, int(b[1] * 30) + 3) if 0 <= n < nf and n % 2 == 0]
print(','.join(map(str, sorted(set(cut)))))
