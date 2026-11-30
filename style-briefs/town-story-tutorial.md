# Style brief: "Town Story" Claude-skill tutorial (TikTok, 40.3 s, 9:16)

Source: https://vm.tiktok.com/ZGd4NU5HB/ (@dbyta1, video 7713180579293924614).
The breakdown comes from an AI watch of the video at about 1 to 5 s resolution. It is not a pixel-measured track. Hex values are estimates.

## 1. Key frame breakdown

| # | Time | What's on screen | Motion | Voiceover |
|---|---|---|---|---|
| 1 | 0.0–5.0 s | **Hook.** A rainy street in blocky 3D (toy-like avatars, yellow umbrella, clock tower, wet asphalt, falling rain streaks), then a cut to a classroom | Hard cuts every 1–1.5 s, medium ↔ wide, slight pans | Rain SFX + "In this town you never share your umbrella…" |
| 2 | 6–9 s | Isometric grid of floating phone-feed tiles with play buttons | Slow zoom out, tiles float on a soft spring, audio visualizer appears at the bottom | Whoosh + "Seen videos like this? They're everywhere on Shorts right now." |
| 3 | 10–14 s | Dashed blueprint phone outline, then a `.md` file card ("Town Story") drops in | Pop-in with a small overshoot bounce, static camera | "…what if I told you you can make one yourself, on free Claude" |
| 4 | 15–18 s | **STEP 1** pill, the file card drags into a dashed "Skills" box, then a ✓ | Drag-in on a spring, then the checkmark pops (scale 0 → 1.15 → 1) | "Step 1: upload the skill, takes like ten seconds" |
| 5 | 19–23 s | **STEP 2** prompt bar types "Ideas", a glowing send button, then cards 1–5 cascade down and one gets highlighted | Typewriter, staggered drop (~60 ms apart), highlight slides | "Step 2: type 'Ideas'… pick one and it writes the whole script" |
| 6 | 24–28 s | **STEP 3** mic circle pulses, morphs into a `voice.mp3` waveform pill, then a "Voiceover ready" button | Pulse loop, then a shape morph (circle → pill → button) | "Step 3: record it in your own voice, type 'Voiceover ready'" |
| 7 | 29–33 s | Timeline editor with Voice / Scenes / Music / SFX tracks, keyframe diamonds, playhead | Playhead sweeps **linearly** left to right, tracks fill in one after another | "Claude matches every scene to your voice, adds music and SFX…" |
| 8 | 34–36 s | Vertical video player card with a progress bar and an `MP4 • 1080×1920 • 30 FPS` badge, punchline flash | Spring scale-up, text flash | "…gives you a real MP4. Not prompts. An actual video." |
| 9 | 37–40 s | Full-screen CTA: huge glowing **TOWN** | Snap zoom in, visualizer bounces | "Comment TOWN and I'll send you the full tutorial." |

## 2. Style tokens

- **Background:** near-black navy gradient, `#020617` to `#0B132B`, with a faint grid or blueprint lines
- **Accents:** cyan `#00E5FF` or `#38BDF8` (primary), mint `#10B981` (success), violet `#8B5CF6` and amber `#F59E0B` (timeline tracks), coral `#F87171` (sparingly)
- **Text:** `#E0F2FE` or white, bold geometric sans (Inter / Satoshi weight 700–800), caps for STEP pills and the CTA, monospace for file specs
- **Glow:** outer glow on every accent element (`box-shadow: 0 0 24px <accent>66`)
- **Persistent element:** an audio visualizer bar at the bottom that reacts to the voiceover the whole time (from 6 s on)
- **Captions:** bottom-center, bold, white or yellow with a dark outline. Only in the 3D hook, the UI section uses on-screen labels instead
- **Motion:** springs on everything that appears (pop-ins about `stiffness 400, damping 22`, small overshoot), linear only for the playhead, morphs between states instead of cuts
- **Rhythm:** a new visual beat every 1.5–2.5 s, each beat lands on a VO word. Structure: hook clip → "seen these?" → 3 numbered steps → proof (MP4) → one-word CTA

## 3. Copy-paste prompt: copy the style or make it better

```
Make a 9:16, 1080×1920, 30 fps vertical video (35–40 s) in this exact style:

HOOK (0–3 s): open on 2–3 s of the finished product itself, a dramatic blocky-3D
cartoon story moment (rain, one character in trouble, a strong mystery line in VO),
with bold outlined captions, bottom-center. Cut fast (1–1.5 s shots).

PIVOT (3–6 s): whoosh into a dark-navy (#020617 → #0B132B) motion-graphics world.
Isometric grid of floating phone tiles, slow zoom out. VO: "Seen videos like this?"

STEPS (6–30 s): three numbered STEP pills (caps, cyan glow). Each step is ONE UI object
that morphs into the next, never a hard cut:
  1. file card springs into a dashed "Skills" box, checkmark pops (0 → 1.15 → 1)
  2. prompt bar types the command, 5 idea cards cascade in 60 ms apart, one is highlighted
  3. pulsing mic circle morphs into a waveform pill, then a "ready" button
Then a timeline with Voice/Scenes/Music/SFX tracks filling in under a linear playhead.

PROOF (30–35 s): rendered video card scales up on a spring, monospace spec badge
"MP4 • 1080×1920 • 30 FPS", punchline flash: "Not prompts. An actual video."

CTA (35–40 s): snap zoom on one giant glowing keyword. "Comment <WORD>."

Always: cyan #00E5FF primary, mint #10B981 success, violet/amber for tracks, white
bold geometric sans, soft outer glow on accents, an audio visualizer at the bottom
reacting to the VO, a new beat every 1.5–2.5 s synced to VO words, springy pop-ins
(stiffness ~400, damping ~22), linear motion only for the playhead.

MAKE IT BETTER than the reference:
- Hook: show the payoff in frame 1 (the most dramatic shot), not a slow establishing
  shot, and put a text hook on screen at 0.0 s ("This whole video was made by AI").
- Add an on-screen progress tracker (Step 1 · 2 · 3) so viewers know how close the end is.
- Cut the dead air between steps to ≤150 ms. Every morph should overlap the next VO line.
- Show a real 1-second clip of the output playing inside the PROOF card, not a static frame.
- Loop: the last frame should match the first shot, so the replay feels seamless.
- Sound: a soft UI tick on every pop-in, a riser into the CTA, and ducked music under the VO.
```

## 4. Running it through MotionClone

MotionClone fits springs to **UI animation** clips, so it fits steps 2–8 (the dark UI motion section), not the 3D hook. Export a 1–4 s clip of one beat (for example the 15–18 s drag-in and checkmark pop) and upload it in the Studio. The fitted springs then replace the `stiffness 400 / damping 22` guesses above.
