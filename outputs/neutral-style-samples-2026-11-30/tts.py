import json, os, base64, sys, requests
text = sys.argv[1]
r = requests.post('https://api.elevenlabs.io/v1/text-to-speech/EXAVITQu4vr4xnSDxMaL/with-timestamps?output_format=mp3_44100_128',
  headers={'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'},
  json={'text': text, 'model_id': 'eleven_multilingual_v2', 'voice_settings': {'stability': 0.45, 'similarity_boost': 0.75, 'style': 0.3, 'speed': float(sys.argv[2]) if len(sys.argv) > 2 else 1.0}}, timeout=120)
r.raise_for_status(); d = r.json()
open('voice.mp3', 'wb').write(base64.b64decode(d['audio_base64']))
a = d['alignment']; ch, st, en = a['characters'], a['character_start_times_seconds'], a['character_end_times_seconds']
words, cur, s0 = [], '', None
for c, s, e in zip(ch, st, en):
    if c.isspace():
        if cur: words.append([cur, round(s0, 2), round(pe, 2)]); cur = ''
        continue
    if not cur: s0 = s
    cur += c; pe = e
if cur: words.append([cur, round(s0, 2), round(pe, 2)])
json.dump(words, open('words.json', 'w')); print(len(words), words[-1])
