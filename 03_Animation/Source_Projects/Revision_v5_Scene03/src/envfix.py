"""
envfix.py - v5 environment-damage fixes, switchable so the approved V4 look can still be reproduced for a join test.

  crater_x   World.crater() takes PIXELS. V3/V4 passed metres (x / 64.0), so every crater landed ~10 px from the left edge.
  scorch_y   the Rage Blast scorch was painted at the aura's height (over a shop window); it belongs on the road under the blast.

LEGACY_ENV=1 restores both faults (used ONLY to prove the Scene 2 -> 3 join against the approved V4 Scene 2 render).
"""
import os

LEGACY = bool(os.environ.get('LEGACY_ENV'))


def crater_x(x_px):
    return x_px / 64.0 if LEGACY else x_px
