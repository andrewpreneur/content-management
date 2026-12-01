# vendor/ — outside code we use, with its license

Each folder keeps the original LICENSE and a README (source URL, exact commit, what we took, what we left out).
Credit the source in the app wherever its style is offered.

## Batch 2 (Nov 30, 2026): short-form styles, editing, audio. Full style list: `docs/short-form-styles.md`
| Repo | License | One line | Here |
|---|---|---|---|
| [nateherkai/herk-edit-kit](https://github.com/nateherkai/herk-edit-kit) | MIT + kit use permission | Nate Herk's HyperFrames kit: measured short-form house style, 406 motion cards (Vox Explainer, Kallaway glass), 2 scene templates, short-form-edit skill | `herk-edit-kit/` |
| [alisadiq-ai/favstash-ai-video-editing-skills](https://github.com/alisadiq-ai/favstash-ai-video-editing-skills) | Apache-2.0 | 16 skills: base editor + 5 on-camera styles, 33 motion effects, 99 film looks, animated explainer, product ads, characters, stream clipper | `favstash-skills/` |
| [browser-use/video-use](https://github.com/browser-use/video-use) | MIT | Filler/dead-air cutting, color-grade presets, 30 ms audio fades, burned subtitles, overlays, self-check | `video-use/` |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Apache-2.0 | HTML → MP4 framework + skills. Updated our copy to upstream `740b389` (CLI 0.10.4): 5 skill docs refreshed; new SFX mp3s not copied | `video-skills/hyperframes/` |
| [remotion-dev/skills](https://github.com/remotion-dev/skills) | **no license file** | Remotion's official agent skills (captions, render, best practices…). Not copied: install at run time with `npx remotion skills add` | — |
| [digitalsamba/agent-video-toolkit](https://github.com/digitalsamba/agent-video-toolkit) | MIT (Remotion needs its own license for companies > 3 people) | Remotion templates, components, transitions, concept-explainer-short | `agent-video-toolkit/` |
| [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | **AGPL-3.0** | Agent video studio, mostly AI-generated/stock output; 5 style playbooks (anime, clean professional, flat motion graphics, minimalist diagram, premium minimalist). Notes only, no code | — |
| [anthropics/skills](https://github.com/anthropics/skills) | Apache-2.0 (per skill) | Anthropic's public skills (docx, pdf, pptx, xlsx, frontend-design, canvas-design, skill-creator…); doc-coauthoring has no license, not copied | `anthropic-skills/` |
| [Rikorose/DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) | MIT / Apache-2.0 | CPU speech cleanup, ~40x real time on a real Andrew mic file; already `tools/clean_audio.py --engine local` | `deepfilternet/` (notes + tested setup) |
| [openfilm/openfilm](https://github.com/openfilm/openfilm) | MIT | Desktop app where agent and human edit the same film live: "point at anything" + hand edits. Ideas for the in-app editor, no code taken | — |
| [Huanshere/VideoLingo](https://github.com/Huanshere/VideoLingo) | Apache-2.0 | Transcribe → translate → subtitle segmentation → dubbing (Streamlit app). Cataloged for later (Spanish pages) | — |

## Earlier
| Folder | What |
|---|---|
| `motion-graphics/` | Bart's motion-graphics skills (motion-broll, explainers, sound-effects, object-separation) |
| `instagram-agent-skill/` | ig-* skills + hook scorer |
| `video-skills/` | ghost-editor, claude-shorts, ffmpeg-skill, HyperFrames (+craft), routing |
| [blader/humanizer](https://github.com/blader/humanizer) | MIT | Writing skill: 26 AI-writing tells + rewrite method. Every caption/post goes through it (engine skill `.claude/skills/humanizer`, app `_shared/humanize.ts`) | `humanizer/` |
| [obra/superpowers](https://github.com/obra/superpowers) | MIT | Coding-process skills for agents (plans, TDD, debugging, verification, reviews, worktrees) | `superpowers/` (+ `.claude/skills/` links) |
