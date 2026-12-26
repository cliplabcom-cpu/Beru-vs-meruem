import re
O='/mnt/user-data/outputs/'
s=open(O+'scene04_storyboard_v2.md').read()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
def block(start,end,new):
    global s
    i,j=s.index(start),s.index(end); s=s[:i]+new+s[j:]
sub("# Beru vs Meruem: Scene 4 Storyboard V2","# Beru vs Meruem: Scene 4 Storyboard V2.1")
sub("No animation started, no production file or Scene 1-3 file changed. V1 is kept unchanged.**","No character animation started, no production file or Scene 1-3 file changed. V1 and V2 are kept unchanged.**")
sub("720 frames, 24 fps, 30.000 s.","768 frames, 24 fps, 32.000 s. Companion file: `scene04_v2_1_review_package.md`.")
sub("Holds are inside the 720.","Holds are inside the 768.")
sub("| 13 | 660-695 | Collapse | 1 | - |\n| 14 | 696-719 | Both standing | 2 | M ahead |","| 13 | 660-707 | Collapse | 1 | - |\n| 14 | 708-767 | The rise and the hold | 2 | M ahead |")
block("- **[ENV] Lift:**","- **[FX]** metal sparks and glass 474",
"""- **[ENV] Lift:** 432-437 the tail takes the weight and the rear wheels leave the road, pivoting on the front wheels (about 12°). **Heave 438-449:** the rear keeps rising to 18° while the front stays down; this pause shows the weight.
- **[ANIM]** M braces on both legs, drops his hips and pulls with his back. He stays low 440-462, gives ground to 19.2 by 470, and is upright again by 474.
- **Flight 450-474:** launch 450, centre from x 21.1, height 1.45 m, to x 15.0, height about 2.1 m; low arc; rotation 18° to 45°, rear end leading. **459:** snaps lamp 16.8 at about 3.7 m [APPROVE].
- **[ANIM] Slide:** B drops at 444-451, slides under the car about 452-470 (x 16.4 to 18.0), rises to 17.8 by 478. The clearance is very tight (see test).
- **Strike:** **474** low corner digs into the sidewalk at the shopfront, hold 475-476. Body keeps going into the facade: glass bursts, hole opens. The wreck settles by 481 propped nose-down at about 12°, roof crushed at one corner, rear wheel off and rolling left. It spans about 12.5-16.7.
- **B's attack:** he loads during 470-473. **Contact 478** claw up into M's guard, hold 479-481 (into shot 9). M takes it on the forearm.
""")
block("### Shot 13, 660-695","## 3. Pose and reference requirements",
"""### Shot 13, 660-707: Collapse (full B2, approved)
- **[ENV]** the ground floor fails first. The floors above stay intact and drop as one stack; each floor breaks into separate chunks only when it reaches the pile (tested):

| Part | Breaks | Main impacts | What we see |
|---|---|---|---|
| Ground floor | 660 | 668 | Piers give way, shopfront blows out, dust sideways |
| Floor 2 | 671-677 | 688 | Stack drops; facade cracks at the crush line |
| Floor 3 | 686-688 | 698 | Middle of the facade tears into chunks |
| Floor 4 | 695-697 | 708 | Upper stack still standing on a shrinking base |
| Floor 5 and roof | 702-704 | 712, last 718 | Roof splits and comes down |

- **[ANIM] M's escape:** 660-665 looks up once, loads; 666 leaps back to the right, clears B2's edge about 677, **lands 682 at 19.5**.
- **B:** goes under at 662-674 and is not seen again in this shot.
- **Camera:** cut to zoom 1 (full street width) at 660. The roof is just out of frame until it drops [APPROVE]. Low rumble shake.
- **[ENV] Limits:** pile about 3 m with a hollow at x 15; spill stops before B3 (19.0); B0, B1, B3, B4 unchanged apart from dust.

### Shot 14, 708-767: The rise and the hold
- **[ENV]** 708-718 last impacts; 720-740 dust thins, kept light over x 15; wreck mostly buried, one wheel visible.
- **[ANIM] B, visibly struggling:**
  - 708-714 rubble shifts over him; two eyes light in the dust (712).
  - 714-722 pushes up with the left claw; a block slides off his back.
  - 723-728 **the arm buckles** and he drops half way; antennae and torn wing follow late.
  - 729-740 forces himself up to his feet, stump held in, weight off the worse side.
  - 741-747 raises the claw. **748-767 hold:** only heavy breathing and a torn-wing twitch.
- **[ANIM] M:** at 19.5, relaxed, one hand down, weight even, tail slow. One slight head tilt at 750-754, then still.
- **Camera:** cut to zoom 2 at 708, centred near 17.3, no movement afterwards.
- **To Scene 5:** end on the held look. No line.
- **Hold:** standing from 740, 28 frames (1.2 s); completely settled 748-767.

""")
sub("The V3 report still asks","The V3 report still asks") if False else None
sub("Use the existing designs and scale unchanged: M 1.70 m, B 2.00 m, 64 px per metre [REF: same values in the v2.1, V3, V4 and V5 rig code; the V3 report still asks for the scale to be confirmed].",
    "Use the existing designs unchanged. Working scale: M 1.70 m, B 2.00 m, 64 px per metre. The renders match it, but **the director has not approved these heights** [APPROVE] (review package, part 2).")
sub("| Rise from rubble, slip, stand | B | 14 | New |","| Rise from rubble, arm buckle, stand, raised claw, breathing hold | B | 14 | New |\n| Relaxed watch, slight head tilt | M | 14 | Extend |")
sub("- [ ] 452 lamp head at 16.8 broken [APPROVE]","- [ ] 459 lamp 16.8 snapped at about 3.7 m [APPROVE]")
sub("- [ ] 474-479 car in B2 shopfront; wheel off; glass","- [ ] 474-481 wreck propped in B2 shopfront; rear wheel off; glass")
sub("- [ ] 660-702 B2 full collapse in five stages","- [ ] 660-718 B2 full collapse, ground floor first")
sub("660-695 z1 · 696-719 z2. Seven cuts (120, 336, 360, 625, 640, 660, 696).","660-707 z1 · 708-767 z2. Seven cuts (120, 336, 360, 625, 640, 660, 708).")
sub("| 452 | glass (new) | none | lamp snap | held |","| 459 | glass (new) | none | lamp snap | held |")
block("| 660-702 | plumes","\nNo inverted flash",
"""| 660-707 | plumes, chunks (new) | rumble, peaks 668/688/698 | crack 660, floor breaks 673/687/696/703, heavy thuds 668/688/698 | low swell |
| 708-722 | settling dust | light 708, 712 | last thuds 708/712/718, rubble shift, pebbles | falls away |
| 723-747 | thinning dust | none | arm slip 726, strained breath, one drum at 740 | near silence |
| 748-767 | none | none | wind, two breaths | one held low note |
""")
block("## 6. Risk register","## 7. V1",  "## 6. Risk register\nSee the review package, part 6.\n\n")
block("## 7. V1","## 8. Critical review","## 7. Changes from V2\nSee the review package, part 7.\n\n")
i=s.index("## 8. Critical review"); s=s[:i]+"""## 8. Readiness
Ready for **director review**. **Not ready for production:** no character animator is named, Scene 3 is not approved, and the [APPROVE] items are open.
"""
open(O+'scene04_storyboard_v2_1.md','w').write(s)
# frame ownership check
rows=re.findall(r"^\| (\d+) \| (\d+)-(\d+) \|",s,re.M)
f=[x for n,a,b in rows for x in range(int(a),int(b)+1)]
assert len(rows)==14 and f==list(range(768)),(len(rows),len(f))
print('14 shots own frames 0-767 once each')
for t in ('720','696-719','660-702','452'): print(t,[l[:90] for l in s.splitlines() if re.search(r'\b'+t+r'\b',l)])
