# Revision v4 - Scene 2 (PixelFX recreation) - production report

Branch: `revision/v4-scene2-pixelfx` (based on main = V3 merged). V3 folder and all earlier files are untouched.
Scene 1 was **not** recreated; Scene 2 starts from V3's saved Scene 1 street (`Revision_v3/out/scene01/scene01_world_end.npz`).

## Deliverables (all in `03_Animation/Source_Projects/Revision_v4_Scene02/`)
| What | Where |
|---|---|
| Final dialogue video (+audio) | `out/scene02/scene02_text_audio.mp4` (silent: `scene02_text.mp4`) |
| Final clean video (+audio) | `out/scene02/scene02_clean_audio.mp4` (silent: `scene02_clean.mp4`) |
| Audio stems + mix + sync | `out/scene02/scene02_audio_{sfx,ambience,music,mix}.wav`, `_sync.json` (copy in `04_Audio/Stems_and_Mixes/Revision_v4_Scene02/`) |
| Keyframes / reference sheets | `out/sheets/scene02_keyframes.png`, `character_consistency.png`, `v3_vs_v4_effects.png` |
| QC | `qc/qc_report.md`, `qc/qc_report.json` |
| Source | `src/` (V3 src + edits), `pixelfx_custom/`, `build_pixelfx_sheets.sh` |
| Handoff data | `out/scene02/scene02_stats.json`, `scene02_handoff.json`, `scene02_world_end.npz` |

All videos: H.264, 1920x1080, 24 fps, 720 frames (30.0 s); audio versions have 48 kHz stereo AAC.

## What changed vs V3
- **PixelFX effects tied to contacts.** Every real hit (12) spawns a PixelFX sprite on its own frame: claw rake / clack -> `hit-spark`, stab / tail -> `crit-hit`, punch / catch -> `blunt-hit` dust, wall and road slams -> `ground-slam` dust, landings -> `heavy-landing`. Sheets are rendered by the PixelFX CLI (palette-matched mint for Meruem, violet for Beru) and composited at native pixel scale (no mixed-resolution upscaling).
- **Rage Blast rebuilt** (V3 had a placeholder sphere): a 25-frame gather (aura dragged into a trembling core at Meruem's hand, frames 615-639), then a release on contact at f640: flash, boiling aura ball, hollowing shell, shock rings, road shock wave, dust, debris, world scorch/crater/crack. Both effects are custom PixelFX-toolkit effects in `pixelfx_custom/` adapted from the library's implosion and plasma-explosion (arcs removed; no fire, since neither fighter has fire).
- **Camera:** shake is now alternating and decaying (idea borrowed from Claude Animated Shorts' QA/camera notes; its 3D look is not used). Zoom steps are identical to V3.
- **Audio:** Rage Blast boom/crumble/whoosh/shimmer layer for the release.
- **Added choreography:** Beru's blow-back after f640 (3 key poses: 642, 652, 666) so he reacts to the blast and the camera follows him. This is the only choreography addition; everything before f640 is identical to V3.

## QC (automated + visual)
`qc3.py`: **58 checks, 0 failed, 1 warning.** Includes: format/fps/frames, text-vs-clean difference only in the dialogue band, contact overlap for all 13 contacts, camera smoothness, tail-chain order, wound persistence (Beru 12, Meruem 5), severed forearm stays on the road, wing tear never heals, regen cap 50%, Scene 1 world damage 100% preserved, and **V3 parity**: cues, dialogue, contacts, cuts, flash, frames, visibility identical; camera = V3 + shake (max 1 px) up to the blast.
Warning: Beru "very fast frames" at sim frames 161, 162, 235, 355, 377, 424, 426, 458, 518, 635 - checked as frame strips; they read as speed (smear + speed lines), not pops.
Visual review was by frame strips, one-frame-per-second sheets and V3-vs-v4 side-by-sides. I cannot literally play video, so a human watch at full speed is still needed.

## Canon audit (attacks used in Scene 2)
Only existing V3 choreography attacks are used; **no new attacks were invented.**
- Meruem: tail strikes, strikes/punches, forearm rip (cutting off limbs is canon - he severs Netero's leg and arm), aura-based Rage Blast (project ledger: spherical aura detonation).
- Beru: claw rake, wing/flight speed, healing/regeneration (canon: regrew arm and wings), Paralysis Poison.
Sources: Solo Leveling Fandom "Ant King" page; TV Tropes Hunter x Hunter recap/characters pages.
**Decision (user, 2026-12-13): KEEP the stab as choreographed.** Original note:  the choreography has Beru *stab* poison into Meruem's forearm (f254). In canon the poison is *spat from the mouth*. I did not change the choreography (you asked me not to). Options: (a) keep as is, (b) re-time f252-254 as a spit.
**Not verified:** the canonical visual look of the Rage Blast (kept the project ledger's spherical aura detonation); Photon/tail details were only partly re-confirmed online.

## Known limitations
- No voice performances (no speech tool): on-screen dialogue only; roar/scream are synth placeholders. Dialogue is still **PROPOSED**, not canon.
- SFX/music are numpy-synthesized.
- Rage Blast sheets exceed PixelFX's 480 px lint cap (needed for Meruem's ~109 px scale); the renderer works fine.
- The one audio sync "miss" (slow charge swell at out frame 664) is by design, same as V3.
- Scene 2 needs V3's `scene01_world_end.npz` (kept in the repo under Revision_v3).

## Reproduce
```
bash build_pixelfx_sheets.sh            # needs node + patch-gg/pixelfx
cd src
python3 scene02.py render ../out/scene02
python3 audio3.py scene02 ../out/scene02
python3 qc3.py ../out ../qc/qc_report.md
python3 sheets3.py ../out --all
python3 compare_v3_v4.py ../out
```
## Credits
PixelFX (patch-gg, MIT), including toolkit code by Hugo Duprez / Sprite Fusion (MIT) kept in the custom effect headers. Claude Animated Shorts (mromidev): camera-shake idea only.
