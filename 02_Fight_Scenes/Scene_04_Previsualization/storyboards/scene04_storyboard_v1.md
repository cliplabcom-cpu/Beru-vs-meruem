# Beru vs Meruem: Scene 4 storyboard package (v1, for approval)

Written planning only. Nothing rendered, no Scene 1-3 file changed. Basis: `main` @ 02699ec, project reports, the V5 Scene 3 video stills.
30 s = 720 frames at 24 fps. Frame numbers are Scene 4 output frames and include hit-stops. B = Beru, M = Meruem.
All dialogue is **PROPOSED**.

## 0. Decide before production
| # | Problem | Recommendation |
|---|---|---|
| 1 | Claude cannot draw or animate B or M (established copyrighted characters), so the render needs another maker | Your animator does the characters from this package. Claude can do street damage, car, collapse, effects without characters, and sound. Alternative: switch to two original fighters, which Claude can animate |
| 2 | "Faster aerial combat" conflicts with B's torn wing; Scene 3 shows a failed take-off | No sustained flight. Wall kicks, leaps and 6-frame lopsided wing bursts. The lopsidedness makes him unpredictable. No wing regrowth |
| 3 | The street has one car, not several | Use the one car. Add none |
| 4 | Two Scene 3 versions exist (v5 crater-fix street, legacy V4 street) | Build on v5 |
| 5 | The Scene 3 report and QA review say NOT APPROVED (playback never reviewed) | Confirm you have watched it and approve it |
| 6 | The climax collapses the 5-floor brown building, which changes the approved street | Approve as story-driven damage; the other four buildings stay |

## 1. Storyboard

### Street map (metres)
```
 0       6      11.4 11.7            18.7 19     24   24.4     30
 | B0 4fl |  B1 3fl  |     B2 5fl       | B3 3fl |    B4 4fl   |
     ^hole 4.7  ^lamp 7.4    ^hole 12.3   ^lamp 16.8  ^car 18.8-23.2
 Scene 4 start:  B 4.8 ->   <- M 6.3     severed forearm ~7.4
 Travel:         ==================> fight moves right to B2 / car
```

### Sections
| Section | Frames | Beat | Who is ahead |
|---|---|---|---|
| 1 Breakout | 0-119 | B launches from the wall | B presses, M blocks |
| 2 Wall kick | 120-239 | B attacks from height | M reads him, counters |
| 3 Tail war | 240-359 | Tail attacks and counters | M slams; B lands first clean hit |
| 4 The car | 360-479 | M throws the car | M dictates |
| 5 Up the facade | 480-599 | Vertical exchange | B's best moment |
| 6 The answer | 600-719 | Catch, throw, collapse | M clearly ahead |

## 2. Shot-by-shot choreography
Every attack is listed as anticipation (A), contact (C), follow-through (F), recovery (R). Hit-stop = frames held on contact.

### Shot 1, frames 0-47 (2.0 s): "No more backing up"
- **Positions:** B 4.8 at the wall hole, faces right. M 6.3, faces left.
- **Movement / choreography:** 0-23 B breathes, stump arm held in. 24-40 sinks his weight, plants his claw on the hole rim. 41-47 near wing opens, torn wing twitches. M only shifts weight and moves his tail tip.
- **Camera:** zoom 3, same framing as Scene 3's last frame, still for 24 frames, then follow.
- **Environment:** rim of the hole crumbles under the grip (frame 36).
- **Impact frames:** none.
- **PixelFX:** small dust at the hand.
- **Sound:** Scene 3 heartbeat tail, strained breath, grit, wing stutter at 42.
- **Transition:** continuous into the launch.

### Shot 2, frames 48-119 (3.0 s): Breakout
- **Positions:** B 4.8 to 6.8. M driven 6.3 to 7.8.
- **Claw lunge:** A 48-53 push-off with rubble kicked back; 54 airborne, wing burst rolls him. C 60 (M's good arm guards), hit-stop 3. F B's momentum carries his legs forward. R feeds into the kick.
- **Foot-claw kick:** A 64-70 knees tuck. C 72 on the guard, hit-stop 3. F M skids 0.7 m, tail braced on the road. B rebounds. R 96 lands on all points and coils again at once.
- **Camera:** zoom 3 follow.
- **Environment:** two skid grooves under M's feet; loose rubble scatters.
- **PixelFX:** `hit-spark__beru` (60), `blunt-hit__dust` (72), `heavy-landing__dust` (96, small).
- **Sound:** wing flap, clack, thud, scrape. Drums enter at 54.
- **Transition:** B's coil becomes the jump; cut on it at 120.

### Shot 3, frames 120-167 (2.0 s): Off the wall
- **Positions:** B leaps to the B1 facade (6.0, 3.5 m up). M 7.9, turns his head to track.
- **Choreography:** A 120-123 crouch. 124-133 rise. 134-137 feet compress on the wall. 138 kick off. 144 one wing burst bends his path mid-air. C 152 claw grazes M's shoulder guard, hit-stop 2. F B passes through the arc. R 153-167 lands at 7.2.
- **Camera:** cut at 120 to zoom 2, follow both.
- **Environment:** cracks and brick chips where B pushes off; a window pane breaks.
- **PixelFX:** dust on the wall (134), `hit-spark__beru` (152).
- **Sound:** whoosh, brick crunch, glass, flap with a ragged edge.
- **Transition:** landing flows into the flurry with no idle pose.

### Shot 4, frames 168-239 (3.0 s): Flurry and counter
- **Positions:** B 7.2 to 8.8, M gives ground 8.6 to 9.9.
- **Claw:** A 168-173, C 176 blocked (stop 2), F hand slides off, R 180.
- **Low rake:** A 181-186 drop, C 188 on M's shin (stop 2), F B spins low, R 193.
- **Third strike:** 196-200 B repeats his first rhythm. M has read it.
- **M's counter:** A 202-209 M draws the good arm back, hips turn. C 212 punch to shoulder, stop 4. F B rolls with it, 2 recoil poses. R 224 catches himself on the claw at 7.9; 225-239 eyes on M, shifts stance.
- **Camera:** zoom 2, slow drift right.
- **Environment:** road scratches; lamp light at 7.4 flickers from the shocks.
- **PixelFX:** `hit-spark__beru` (176, 188), `blunt-hit__dust` (212).
- **Sound:** clack, rake, beat of silence 209-211, heavy punch.
- **Transition:** M's hips keep turning into the tail coil.

### Shot 5, frames 240-303 (2.67 s): Tail war
- **Positions:** B 8.2 to 9.6 and up. M 9.9 to 10.4, turns side-on (animate the turn, 8 frames, no flip).
- **High whip:** A 240-251 coil, wave from base. 260 whiffs as B leaps over it. F tail cracks past. R reverses into the sweep.
- **Grab:** A 268-278 return sweep low-to-high. C 280 B hooks the tail with claw and feet, stop 2. F he is dragged through the arc, climbing toward M. R none: M raises him for the slam (292, apex).
- **Camera:** zoom 2 follow. No cut.
- **Environment:** the whip's air pressure lifts dust in an arc.
- **PixelFX:** dust ring at 260, `hit-spark__mer` (280).
- **Sound:** deep whip whoosh, miss crack, grab scrape, rising tension.
- **Transition:** the tail's downward stroke is the next shot's A.

### Shot 6, frames 304-359 (2.33 s): Slam and first blood back
- **Positions:** B slammed at 8.9, rebounds to 10.0-10.6. M pushed 10.5 to 12.0.
- **Slam:** A 293-303. C 304 B's back hits the road, stop 5. F bounce, debris. R 308-315 he does not stay down: claw digs in at once.
- **Flank rake:** A 316-323 low launch, wing burst. C 330 across M's flank, stop 4. F B carries past the hip; M's feet leave two long grooves. R 344-359 both settle. M looks at the wound, then at B.
- **Camera:** zoom 2; shake on 304 and 330; cut at 336 to zoom 3 for M's look.
- **Environment:** crater at 8.9 with radiating cracks; lamp at 7.4 tilts 10 degrees.
- **PixelFX:** `ground-slam__dust` (304), `crit-hit__beru` (330).
- **Sound:** slam boom, ducked ambience, sharp rake, music drops to one low note at 344.
- **Transition:** M's weight goes back for his leap; cut to zoom 2 at 360.
- **Optional line (PROPOSED), 340-357:** M: "Better."

### Shot 7, frames 360-431 (3.0 s): Chase
- **Positions:** M two backward leaps 12.0, 14.4 (2.2 m up at 384), 17.0, 18.2 beside the car. B chases 10.6 to 15.2.
- **Choreography:** M's leaps are long and unhurried: crouch, rise, soft landing. B answers with two low dashes, each a push-off plus a wing burst, landing off-balance on the damaged side. No contact.
- **Camera:** cut at 360 to zoom 2; follow M, B trailing in frame.
- **Environment:** M's landings crack the sidewalk; hydrant at 17.5 shudders.
- **PixelFX:** `heavy-landing__dust` on each M landing.
- **Sound:** footfalls, flaps, drums doubling.
- **Transition:** M's tail slides under the car as he lands (424-431).

### Shot 8, frames 432-479 (2.0 s): The car
- **Positions:** M 18.2. Car from 18.8-23.2, arcs left to about 15, then into B2's ground floor. B slides under it, 15.8 to 17.1.
- **Choreography:** A 432-437 tail strains, springs creak, rear wheels lift first. 438 launch. 444-455 B drops into a slide; apex about 450, car bottom about 1.9 m, B about 0.6 m. 468 car lands on a corner, rolls, 472 hits the facade. C 476 B comes out of the slide clawing upward into M's guard, stop 3. F M's arm is pushed up. R both load their legs.
- **Camera:** zoom 2, fixed for 438-455 so the arc reads against the buildings.
- **Environment:** glass, a wheel and a bumper break off; B2 entrance caves in with the car stuck in it.
- **PixelFX:** metal sparks and glass (468), `ground-slam__dust` (472), `hit-spark__beru` (476).
- **Sound:** metal groan, air rush (music holds its breath), double crash, clack.
- **Transition:** M springs upward; camera follows him.

### Shot 9, frames 480-543 (2.67 s): Up the facade
- **Positions:** both climb B2 from 16-18 m, heights 1 to 5 m.
- **Choreography:** 484-503 M leaps to a balcony; B kicks off the car wreck after him. **Claw:** A 505-511, C 512 on forearm guard (stop 2), F B bounces to the wall, R 516 pushes off. **Tail:** A 520-529 coil against the wall, C 532 into B's flank (stop 4), F B is thrown into the balcony rail and hangs on, R 536-543 he wrenches the balcony loose.
- **Camera:** zoom 2, follow upward. No cut.
- **Environment:** balcony rail bends, bolts pop, the slab tears away at 543; window breaks.
- **PixelFX:** `hit-spark__beru` (512), `crit-hit__mer` (532), brick dust.
- **Sound:** scramble, clack, tail thud, metal tear.
- **Transition:** B rides the falling slab's first frames, then pushes off it upward.

### Shot 10, frames 544-599 (2.33 s): Over the top
- **Positions:** B above M (about 6 m), M about 4.6 m on the facade.
- **Drop kick:** A 544-554 B pushes off the slab to apex, one roll. C 556 heel-claws on M's shoulder, stop 4. F first time M is knocked off a surface; slab smashes below. R 557-599 both fall; M twists and lands feet first at 592; B is still coming down at about 4.6 m.
- **Camera:** zoom 2, follow down.
- **Environment:** balcony slab breaks on the road at 580.
- **PixelFX:** `crit-hit__beru` (556), `ground-slam__dust` (580), `heavy-landing__dust` (592).
- **Sound:** music peak on 556, beru roar (synth placeholder), slab crash, M's heavy landing.
- **Transition:** M's head tilts up without hurry: he is waiting.

### Shot 11, frames 600-639 (1.67 s): Caught
- **Positions:** M 16.8, grounded. B diving from 15.6.
- **Choreography:** A 600-611 B dives, claw first. C 612 M tilts his head past it and catches B's ankle, stop 6. 618-624 held beat. 625-639 M loads hips and swings B back and over (the swing's A).
- **Camera:** cut at 612 to zoom 3 on the catch.
- **Environment:** road dishes under M's feet from the absorbed dive.
- **PixelFX:** `blunt-hit__dust` at feet and grip.
- **Sound:** all music cuts at 612; a single grip crunch.
- **Transition:** cut to zoom 2 at 640 on the release.
- **Lines (PROPOSED), 614-636:** M: "You fight well for a servant." B answers only with a snarl.

### Shot 12, frames 640-719 (3.33 s): Collapse
- **Positions:** B thrown into the wrecked B2 entrance (15.0). M 16.8, hops clear to 19.5.
- **Choreography:** C (release) 640, F M's arm and tail swing through. C 652 B hits the car and facade, stop 6. 660 the weakened ground floor gives way. 668-684 M takes one measured leap out. 696-707 dust thins. 708-719 two eyes light in the dust; B rises on the rubble, claw up.
- **Camera:** zoom 2, pull no further; shake decays through the collapse.
- **Environment:** B2 collapses over about 42 frames (660-702); shockwave rolls both ways; rubble stays.
- **PixelFX:** `crit-hit__mer` (652), `ground-slam__dust` (652, 690), engine plume and debris.
- **Sound:** throw whoosh, impact boom, long collapse rumble, then wind and one low drum at 708.
- **Transition to Scene 5:** end on both standing: B on the rubble, M at 19.5 facing him.

## 3. Character continuity sheet
Designs, proportions and colours: use the approved files as they are (`Revision_v4_Scene02/out/sheets/character_consistency.png` and the Scene 3 video). Scale: M 1.70 m, B 2.00 m, 64 px/m.

| | Beru | Meruem |
|---|---|---|
| Carried in | Right forearm severed (regrowth stuck at 50%); far wing torn; head, torso, shoulder and leg damage, including Scene 3's two new torso marks | Poisoned arm hangs limp; upper-arm and torso slashes; head cut; Scene 3 chest rake |
| Added in Scene 4 | 212 shoulder, 304 back, 532 flank, 652 torso | 330 flank, 556 shoulder |
| Attacks with | Left claw, foot claws, wing bursts | Good arm, tail, legs |
| Never | Right-hand strikes, sustained flight | Use of the poisoned arm, healing |

Severed forearm stays on the road at about 7.4 m. No new powers or energy attacks for either.

## 4. Environment destruction progression
| Frame | Damage (cumulative, all persists) |
|---|---|
| 0 | Scene 1-3 holes, craters, cracks, blood, rubble |
| 36-96 | Wall rim crumbles; skid grooves |
| 134 | B1 wall crack, broken window |
| 304 | New road crater at 8.9 |
| 330 | Long grooves; lamp 7.4 tilted |
| 384-431 | Sidewalk cracks |
| 438-472 | Car leaves its spot, wrecks into B2 entrance |
| 532-580 | B2 balcony torn off and smashed |
| 660-702 | B2 collapses into rubble |

## 5. Camera and PixelFX breakdown
**Camera:** 5 cuts (120, 336, 360, 612, 640), none during a swing. Whole-number zoom only, so no smooth push-ins. Shake only on contacts and the collapse, alternating and decaying.

**Screen direction:** B stays screen-left and M screen-right except where a leap visibly crosses over (shots 3 and 9-10).

**Effects:** reuse the repo's sheets. Lengths in sheet frames (30 fps): hit-spark 16, blunt-hit 28, crit-hit 28, heavy-landing 49, ground-slam 97. Spawn on the contact frame, pivot on the contact point, hold through hit-stop. New work: glass, metal sparks, brick chips. No inverted full-screen flash (Scene 3 QA found it heavy); white flash only on 304 and 652.

## 6. Audio cue plan
| Frames | Music | Key effects |
|---|---|---|
| 0-53 | Heartbeat from Scene 3, low pad | Breath, grit |
| 54-239 | Drums, building | Flaps, clacks, thuds, glass; silence 209-211 |
| 240-343 | Tension rise | Whips, slam 304, rake 330 |
| 344-359 | One low note | Drip, settle |
| 360-479 | Double-time, holds for car flight | Footfalls, metal groan, crash |
| 480-611 | Peak at 556 | Balcony tear and crash |
| 612-639 | Silence | Grip, breath |
| 640-719 | Hit, then fade to wind | Boom, collapse rumble |

Stems: SFX, music, ambience, mix (48 kHz stereo), built from the render's cue log. No voice acting exists. All sound original/synthesized.

## 7. Scene 3 to 4 transition plan
1. Scene 3 ends: B 4.84, M 6.30 (keyframe values), both standing, zoom 3, left edge about 0.65 m.
2. Scene 3 saved no end-state file. Extend the same simulation (the method Scene 3 used on Scene 2), in a new `Revision_v6_Scene04` folder; export exact positions first.
3. Keep B and M still for the first frames; carry breathing, tail motion, dust and heartbeat across.
4. Prove the join: Scene 3's frames must render pixel-identical from the extended run; review last 12 + first 12 frames as a clip.
5. The car is painted into the ground layer. Lift it into its own layer only at frame 432 so earlier scenes do not change.

## 8. Production risks
| Risk | Level | Mitigation |
|---|---|---|
| No character animator confirmed | Blocker | Decision 1 |
| Motion feels mechanical (discrete rig poses, noted in Scene 3) | High | In-between poses; test shots 3-4 (10 s) first and watch at full speed |
| Missing poses: wall crouch, tail ride, slide, ankle catch, animated turn; no back views of B | High | Draw and approve pose sheet before animating |
| Contact looks right in numbers but not in picture | High | Frame-by-frame check of all contacts plus playback |
| Car rotation jagged at pixel scale | Medium | Hand-drawn car at 6-8 angles |
| Collapse code removes a whole building and looks soft | Medium | Break upper floors into chunks; keep both fighters readable |
| Lamp tilt and balcony break are not supported | Medium | Separate sprite layers |
| Too busy for 30 s | Medium | Cut shot 7 short or drop the lamp tilt first |

**Checked:** positions at key frames stay at or under 0.2 m per frame average, listed attacks are within reach, fighters fit the planned zoom. Not checked: limb overlap, motion feel.
