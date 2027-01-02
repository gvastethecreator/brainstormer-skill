# Brainstormer

[Project site](https://brainstormer.gvaste.dev/) · [Español](https://brainstormer.gvaste.dev/es/)

Agent Skill to brainstorm anything: a feature for an app, a way out of a problem, directions for a landing or a brand, a name, a plan. It draws many different ideas on one board, then tries the chosen ones, and shows where each one fails. **It is not an audit, a detail grill, a planner, or an implementation agent.**

The operating skill is written in English. Session files go in `.scratch/brainstorming/`, not inside this package.

## Quick start

```text
npx skills add gvastethecreator/brainstormer-skill
```

Or copy the whole `SKILLS/brainstormer` folder into the skill directory your agent already loads. Do not copy only `SKILL.md`: its references, assets, `scripts/board.py` and `LICENSE` are part of the package. A project location such as `.agents/skills/brainstormer/` works when your host discovers that directory; the package format does not imply universal automatic discovery.

Installing the skill is a different action from running a session. Session results go in `.scratch/brainstorming/` unless the repository requires another artifact path, never inside the skill folder.

The board needs Python 3.10+ and the standard library.

```text
python <skill-root>/scripts/board.py --help
```

One text file holds the session. The script turns it into the board and never changes the text. The format is in [format.md](SKILLS/brainstormer/references/format.md). Sessions made with version 1 can still be read, but they are not converted.

## Example requests

```text
Use brainstormer. I want people to be able to share what they make in this app.
Give me different ways it could work.
```

```text
Brainstorm with me: orders reach the kitchen late.
Find where the time goes first, then show me ways to fix it.
```

```text
Give me six ideas for the landing of this tool. Draw each one as a real first screen.
```

```text
Resume our last brainstormer session. Read the saved ideas and decisions,
show me where we left off, and continue with new options without repeating
discards or turning favorites into tasks.
```

A reply such as "Save I001 and I004; I002 does not fit. Make a variant of I003, then show me more input sources" keeps ideas, records the discard and keeps the exploration open. It does not authorize building anything.

## Package contents

| File                   | Purpose                                                            |
| ---------------------- | ------------------------------------------------------------------ |
| `SKILL.md`             | Operating contract the agent loads.                                |
| `references/format.md` | The text file of a session, its sketches and its looks.            |
| `references/demos.md`  | How to try an idea and show where it fails.                        |
| `scripts/board.py`     | Turns the text file into the board.                                |
| `assets/board/`        | Style, behavior and font of the board.                             |
| `assets/stage/`        | Shared frame of the demos.                                         |
| `tests/test_board.py`  | Unit tests for the script.                                         |
| `evals/evals.json`     | Conversational cases: positive, negative and authorization limits. |
| `LICENSE`              | MIT notice that must accompany the portable copy.                  |

## Evaluating behavior

Run each case in `evals/evals.json` in an isolated session with fixtures or a test repository, and compare behavior with and without the skill. Observe real writes and demos, not only the agent's claim. The unit tests cover the script only; they are not an evaluation of the skill with agents.

Format: [Agent Skills specification](https://agentskills.io/specification).

License: [MIT](LICENSE).
