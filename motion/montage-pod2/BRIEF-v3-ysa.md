Remake the montage intro for the Blake Coker podcast (Pod2, "How Blake Coker Built Task Engine: Managing Tasks in HighLevel").

What Andrew said about the last version:
- The pacing and the clip picks are great. Keep them almost exactly as they are.
- The music is too dramatic. Use something calmer with a steady beat (chill electronic or lo-fi tech, not cinematic drums, not spooky).
- Drop the big flashing word slams (like "SPEED TO SUPPORT"). In their place, add a 5 to 10 second animated explainer moment that shows what that part of the montage is talking about. Think simple animated diagrams: a support request turning into a task, tasks moving across a board, a referral leading to a bank client. Clean shapes and icons, smooth motion, the clip's audio keeps playing under it.
- Captions stay white. A few words can get a colour for emphasis. No purple, no brand colours, no logos we don't own (no hand-drawn GoHighLevel logo).
- End on the title card: "MANAGING TASKS IN GHL" with "Andrew George + Blake Coker · Podcast".

What you have:
- input.toolkit = montage-intro-kit.tar.gz. montage-pod2/ is the last version's code: bites.json (12 clips, word timings, face positions), plan.py, base.py (4K crops), overlay.html + render_overlay.mjs (captions, slams, title card), audio.py (mix). Its paths point at /dev/shm/pod2 and a local Drive helper; change them for your machines. tools/explainer_render.mjs renders an HTML page to MP4 and splits across machines (--slice I/N, --join). skills/ has our explainer skills.
- The episode: Drive file 19oDJJJ-NDbI9FCOE6XBZTuyPGvXiEln0 (Pod2.mp4, 4K, about 11 minutes). Use input.drive to download it.
- The last intro for reference: Drive file 1fQzx5z94Bd3vrGPHwnedNmdZzLyiBZz- (the first 52.6 seconds are the intro).
- Music: pick from Mixkit (free, no attribution), e.g. https://assets.mixkit.co/music/167/167.mp3, /140/140.mp3, /175/175.mp3, /1168/1168.mp3. Listen for a calm but moving track, duck it under the voices, and land the title card on a natural beat. Voices at about -14 LUFS, true peak under -1 dB.

How to run it:
1. Show a quick preview first (one explainer moment plus 10 seconds of montage) and wait for Andrew's OK before the full render.
2. Render the intro only (about 50 to 70 seconds, 1920x1080, 30 fps). Split the rendering across machines.
3. Upload it to Drive folder "Edited" as "Pod2 Blake Coker - montage intro v3.mp4" and report it as an output.
4. Report data.project (docs/sops/14-video-projects.md) so the intro opens in the editor with its layers (picture, voice, music, captions).
5. Don't upload anything to YouTube. Andrew wants to go back and forth with you in this chat first.
