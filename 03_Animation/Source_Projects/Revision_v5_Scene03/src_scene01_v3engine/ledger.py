"""
ledger.py - injury / world continuity ledger, one source of truth for both scenes.
Scene 1 builds its wounds with real t0 frames; Scene 2 starts from S1_END_* (t0 = 0) and adds its own.
The world (craters, blood, wall hole, rubble) is handed over as a saved layer file, not redrawn.
"""

# Beru at the end of Scene 1: crossed-arm block of the beam (scorched forearms) + wall impact (cracks, head cut)
def s1_beru_wounds(t_blast, t_wall):
    return [dict(t0=t_blast, part='fa_a', u=.5, kind='scorch', len=5), dict(t0=t_blast, part='fa_b', u=.55, kind='scorch', len=5),
            dict(t0=t_wall, part='pauld', u=0, kind='crack', ang=35, len=9), dict(t0=t_wall, part='head', u=.55, s=-2, kind='cut', ang=70, len=7, drip=9),
            dict(t0=t_wall, part='torso', u=.6, s=2, kind='crack', ang=25, len=12)]


S1_END_BERU = s1_beru_wounds(0, 0)
S1_END_MERUEM = []          # Meruem is unmarked at the end of Scene 1 (he controlled the exchange)
