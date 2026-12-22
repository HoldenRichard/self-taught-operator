# Self-Taught Operator

An AI agent that plays [NandGame](https://nandgame.com), a browser game about building logic circuits, and turns each verified solve into a Python skill it can reuse. Delete one of those skills and it can no longer build a circuit that depends on it.

![The five saved skills build circuits in NandGame, ending on the game's message that all Logic Gates levels are completed](docs/demo.gif)

*The five saved skills playing the real site, sped up. Gemini isn't running in this clip. The checkmarks come from the game's own checker.*

> **AI Engineer World's Fair Hackathon 2026** (June 27-28, San Francisco) · Solo: Holden Richard
> **Theme:** Continual Learning · **Prize track:** Best Usage of Gemini 3.5

## Try it

See the saved skills. This needs only Python 3, with no installs and no keys:

```
git clone https://github.com/HoldenRichard/self-taught-operator
cd self-taught-operator
python3 operator/dashboard.py
```

To run them on the real site, set up Google's browser harness (Python 3.11 or newer):

```
git clone https://github.com/google-gemini/computer-use-preview
git -C computer-use-preview checkout -q c93bb2d88b3d19d4170eb0c93817bdf1db843f80
git -C computer-use-preview apply ../harness.patch
python3 -m venv .venv
source .venv/bin/activate
pip install -r computer-use-preview/requirements.txt -r requirements.txt
playwright install chromium
```

| Command | What it does | Keys |
|---|---|---|
| `python operator/replay_skills.py` | Opens a browser and plays the five saved skills. NandGame's own checker prints PASS or FAIL for each. Takes about two minutes. | None |
| `python probe/gate3_proof.py` | Starts with no skills, records a scripted solve, writes a new skill from it and runs that skill. Works in a temporary folder. | None |
| `python probe/demo_dryrun.py` | Builds a half-adder from saved skills, deletes the XOR skill, then puts it back. | `VOYAGE_API_KEY` |
| `python probe/compose_halfadder.py` | Builds the half-adder using the MongoDB Atlas library. | `VOYAGE_API_KEY`, `MONGODB_URI` |
| `python operator/gate2_runner.py` | Gemini solves the inverter live. A verified solve replaces the saved inverter skill. | `GEMINI_API_KEY` |

Put the Voyage and MongoDB values in a `.env` file in this folder. Export `GEMINI_API_KEY` in your shell. For an unattended live run, also set `AUTO_SAFETY=proceed`, which answers yes to Gemini's safety prompts for you.

## How it works

1. **Operate.** Gemini gets a screenshot, a prompt and tools to place a part, list the pins and connect two pins by name. The prompt includes the circuit to build (for example, AND is a NAND followed by a NOT). So this tests operating the game and reusing what worked, not inventing circuits.
2. **Verify.** NandGame's own checker decides PASS or FAIL. No language model is involved in the verdict.
3. **Synthesize.** After a PASS, the recorded actions become a real Python file with named inputs and outputs. It places parts by type and finds pins by name, so it isn't a replay of screen positions.
4. **Bank.** The new file has to pass the checker again, from an empty board, before it's saved. Descriptions are embedded with Voyage AI and stored in MongoDB Atlas Vector Search.
5. **Retrieve and compose.** A half-adder is built from skills found by searching that library. The task says what each output should do ("exclusive-or of the two inputs"), and the search picks the skill.

## Results from the hackathon

| Gate | Model | Checker | Log |
|---|---|---|---|
| NAND from relays | Gemini 3.5 Flash | PASS | `probe/relay_nand_3.5_capture.log` |
| Inverter | Gemini 3.5 Flash | PASS | `probe/gate2_3.5_capture.log` |
| AND | Gemini 2.5 Computer Use | PASS | `probe/agent_gates_2.5.log` |
| OR | Gemini 2.5 Computer Use | PASS | `probe/agent_gates_2.5.log` |
| XOR | Gemini 2.5 Computer Use | PASS | `probe/agent_gates_2.5.log` |

- **Half-adder:** built from the XOR and AND skills. It was never saved as a skill itself.
- **Delete test, three rounds:** with the full library the half-adder passes. Without the XOR skill, the search falls back to OR and the checker says FAIL. With XOR restored it passes again.

## What I built and what I didn't

- **Mine, built June 27-28, 2026:** everything in `operator/` and `probe/`. That covers the checker reader, the skill writer, wiring by name, the skill library, the composer, the delete test and the agent runners.
- **Not mine:** Google's [`computer-use-preview`](https://github.com/google-gemini/computer-use-preview) harness (Apache-2.0), which sends screenshots to the model and performs its actions. It isn't included here. `harness.patch` holds my changes to it: custom tools, a request timeout, longer retries, newer drag argument names, an unattended mode for safety prompts and a faster page load.
- **Cleaned up in December 2026:** paths that only worked on my laptop, the setup steps, `replay_skills.py` and this README. One-off experiment scripts were removed and are still in the git history.

## Layout

- `operator/`: the agent runners, checker, skill writer, library, composer and dashboard, plus the saved `skills/` and the `trajectories/` they came from.
- `probe/`: the proof, the half-adder and delete tests, and the Gemini run logs. `reference_solver.py` is a scripted solver used only by `gate3_proof.py`.

## License

MIT, see [LICENSE](LICENSE). `harness.patch` changes Google's code and is under that project's Apache-2.0 license.
