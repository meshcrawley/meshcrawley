@AGENTS.md

## Delegating to subagents (Claude only)

Everything in AGENTS.md applies. This section is for Claude, because it names Claude models. Follow it whenever you hand work to a subagent.

### Models and effort

Never use Haiku.

| Task | Model | Effort |
|---|---|---|
| Most work: writing or updating content, new pages, UI and CSS changes | Opus | high |
| Demanding work: redesigns, hard logic (like the mesh animation), anything touching many pages or rules at once | Opus | xhigh |
| Reviewing a finished change | Opus | xhigh |
| Less demanding work: searching the repo, mechanical edits (a link, a value, a typo) | Sonnet | medium |

If unsure, use Opus at high.

### When to delegate

- **Delegate parallel or independent work:** several pages to review or update at once, or a review that should start from fresh context, not from the reasoning that produced the change.
- **Do small jobs yourself.** A change that takes a few tool calls costs more to brief than to make.

### Briefing a subagent

- **It only knows what the brief tells it.** Tell it to read `AGENTS.md` and the files in `docs/` that apply to its task before changing anything, and name the files it should work on.
- For a review, give it the diff or the changed files and the rules to check them against, not your own conclusions.

### After delegated work

- Check what the subagent changed: its report can miss things.
- Run `python3 tools/test.py` yourself (and `--render` when AGENTS.md says so). It must say `all good` before the change is finished.
