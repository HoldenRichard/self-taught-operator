"""Replay the five saved skills on the real nandgame.com and let the game's own checker judge each one.

No API keys: Gemini is not called. Each skill is the Python file the operator wrote after a verified solve.

Run:  python operator/replay_skills.py
"""
import os
import sys

from nandgame_env import ZoomSnapComputer, advance_to_next_level, clear_canvas, dismiss_popup
import synth

LADDER = ["RELAY_NAND", "INV", "AND", "OR", "XOR"]   # each PASS unlocks the next level


def main():
    # The default zoom helps Gemini see the pins, but NandGame draws the wires in the wrong place when zoomed.
    with ZoomSnapComputer(zoom=1.0, viewport=(2600, 1400)) as env:
        page = env._page
        page.on("dialog", lambda d: d.accept())
        page.wait_for_timeout(2000)
        dismiss_popup(page)
        for name in LADDER:
            clear_canvas(page)
            verdict = synth.run_skill(os.path.join(synth.SKILLS_DIR, f"skill_{name}.py"), env)
            print(f"skill_{name:<11} -> {verdict.status}", flush=True)
            if not verdict.passed:
                sys.exit(1)
            advance_to_next_level(page)
            dismiss_popup(page)
            env.apply_zoom()


if __name__ == "__main__":
    main()
