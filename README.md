# niteCTF 2026 — Challenges & Solver Agent

This repository has two parts:

1. **Challenge collection** — descriptions, downloadable handouts, and supporting files collected from niteCTF 2026, kept as a reference for participants and anyone studying the challenges after the event.
2. **CTF solver agent** (`backend/`) — a multi-model agent swarm that reads the collected challenges, works them inside Docker sandboxes, and submits flags back to CTFd.

## Repository layout

```text
challenges/<challenge-slug>/   # one directory per CTFd challenge
├── metadata.yml               # name, category, description, points, service links
├── distfiles/                 # downloadable challenge attachments, when available
└── handout/                   # extracted or packaged handout material, when available

backend/                       # CTF solver agent (Python package, ctf-agent-two)
├── cli.py                     # ctf-solve and ctf-msg entry points
├── agents/                    # coordinator + solver agents (Claude, Codex, swarm)
├── tools/                     # agent tool wrappers (bash, files, web, vision, flags)
├── sandbox.py                 # async Docker sandbox management (aiodocker)
├── ctfd.py                    # CTFd API client (challenge list, flag submission)
├── models.py                  # model resolution: Bedrock, OpenAI, Google AI Studio
├── cost_tracker.py            # per-agent token/cost accounting
├── config.py                  # Settings, loaded from .env
└── prompts.py                 # solver/coordinator prompts, ChallengeMeta

sandbox/                       # Docker sandbox image
├── Dockerfile.sandbox         # ctf-sandbox image: pwn/rev/crypto/forensics tooling
└── sandbox-tools.txt          # tool inventory copied into the image

work/                          # per-challenge scratch space used while solving
logs/                          # agent run traces (per challenge and model)
qemu/, tools/qemu/             # vendored QEMU binaries/libraries for VM challenges
pull_challenges.py             # downloads challenges from a CTFd instance
get_challenge.py, read_meta.py # small ad-hoc helper scripts
```

Not every challenge has every file or subdirectory. Some descriptions include links to remote challenge instances or external files; those services may no longer be available.

## Finding a challenge

Open a challenge's `metadata.yml` to see its title, category, prompt, author credit, point value, and any connection information. Then inspect its `distfiles/` or `handout/` directory for files provided with the challenge. Handout archives such as `.zip` and `.7z` can be extracted with the appropriate archive utility.

For example:

```bash
cat 'challenges/ant-farm/metadata.yml'
find 'challenges/ant-farm' -maxdepth 3 -type f
```

Challenge folders may contain scripts, binaries, virtual machines, or other untrusted material. Review and run them in an isolated environment — the solver agent runs everything inside its sandbox container for exactly this reason.

## Challenge collection tooling

[`pull_challenges.py`](pull_challenges.py) downloads challenge descriptions and attachments from a CTFd instance. It requires Python and the dependencies declared in [`pyproject.toml`](pyproject.toml):

```bash
uv sync
uv run python pull_challenges.py --help
```

To pull from a CTFd server, provide its URL and either a token or account credentials. Keep tokens and passwords private; do not commit them to the repository.

## Solver agent

The agent solves challenges end to end: it reads `metadata.yml`, spins up one sandbox container per (challenge, model) pair, iterates with bash/file/web/vision tools, and submits candidate flags to CTFd for verification.

### Setup

```bash
uv sync                                              # Python dependencies (requires Python >= 3.14)
cp .env.example .env                                 # then fill in credentials
docker build -f sandbox/Dockerfile.sandbox -t ctf-sandbox .   # sandbox image
```

`.env` needs at minimum the CTFd URL and token (or username/password), plus at least one provider API key (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`). See [.env.example](.env.example) for all options, including Bedrock/Azure settings and infra limits such as `MAX_CONCURRENT_CHALLENGES` and `CONTAINER_MEMORY_LIMIT`.

### Running

Solve a single challenge:

```bash
uv run ctf-solve --challenge challenges/ant-farm
```

Run the full coordinator, which continuously pulls unsolved challenges and dispatches solver swarms (Ctrl+C to stop):

```bash
uv run ctf-solve
```

Useful flags: `--models` (restrict model specs), `--no-submit` (dry run — never submits flags), `--coordinator claude|codex`, `--max-challenges` (concurrency cap), `--image` (sandbox image name). Send a note to a running coordinator with:

```bash
uv run ctf-msg "skip challenges/ant-farm, instance is down"
```

### How it works

- **Swarm per challenge** — `backend/agents/swarm.py` runs one solver per configured model on the same challenge; `backend/agents/coordinator_core.py` and `coordinator_loop.py` drive the fleet-wide loop.
- **Solver backends** — `claude_solver.py` and `codex_solver.py` wrap external CLIs; `solver.py` uses Pydantic AI with models resolved by `backend/models.py` (Bedrock, OpenAI, Google AI Studio).
- **Sandbox** — every command the agent runs executes in a `ctf-sandbox` container (`backend/sandbox.py`, aiodocker), with per-challenge scratch under `work/`. The image ships common CTF tooling: gdb/binwalk/sleuthkit, SageMath, RsaCtfTool, CADO-NFS, PyTorch, and more (see `sandbox/sandbox-tools.txt`).
- **Flag submission** — `backend/tools/flag.py` verifies flags against CTFd before the agent reports success.
- **Cost accounting** — token usage and cost per agent are tracked by `backend/cost_tracker.py` and printed at the end of a run.
- **Traces** — per-run logs land in `logs/` as `trace-<challenge>-<model>-*.jsonl`.

The solver executes untrusted challenge material in containers by design, but the containers are not a hard security boundary. Run this on a machine you are comfortable exposing to challenge files and network services.

## Credits

Challenge authors are credited in the individual challenge descriptions. CTFd interaction and HTML conversion helpers in `pull_challenges.py` are based on [Eruditus](https://github.com/es3n1n/Eruditus).
# niteCTF26
# niteCTF26
# niteCTF26
