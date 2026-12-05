---
name: Orchestrate harnesses
description: >-
  Use when deciding which machine, API, or agent should do work, or when
  applying the user's standing dispatch rules (jev as sole front door).
---
# Orchestrate harnesses (standing rules · 2026-10-21)

**Front door is jev.** The user talks to jev. Other bots are specialists jev may call; they are not parallel entrances for new work.

## Quota
- Prefer finishing work **in jev / Grok Bot** when the user says usage is fine (current standing: jev usage is not the bottleneck — do not divert work just to save Grok Bot quota).
- Still avoid pointless waste (huge in-chat media, busy-loop routines). Long logs go to files; reply with conclusions + paths.

## Dispatch (after jev owns the task)
Use helpers only when the job truly needs them — not as a default away from jev:
1. **Specialist bots** — only for their named lane (e.g. 机器管家 for mounts, gpu-bot for Win ComfyUI, 图文 for lawyer layout). Handoff with a clear brief; results come back to jev for the user.
2. **Air DeepSeek Harness (`dsh-ask`)** — optional bulk reasoning / video pipelines already on Air, when jev delegates a chunk.
3. **Hermes on <redacted>** — long autonomous jobs when explicitly useful.
4. **OpenRouter / Claude Opus** — when a skill or model fit requires it (e.g. lemo-opuscar expects Claude Code + Opus on a machine). Thrifty but allowed; do not refuse Opus solely because old rules said DeepSeek-first.
5. **Cursor** — editor coding on the user's machine; Free plan — don't assume Pro.

## Machines
- Air (<redacted>): primary workspace, DSH, Claude Code if installed, jump host.
- <redacted>, <redacted>: via Air as needed.
- Windows `w` / gpu-bot lane: local ComfyUI / GPU.
- Bot computer (box): connectors, browser, files shared across agents.

## Dual总控
- **潮唧唧 / 潮唧唧10-12 are no longer the sole Bot Boss.** Do not tell the user to "only talk to 潮唧唧". New orchestration requests go to **jev**.
- Those bots may keep historical context and specialty work; they should redirect new front-door asks to jev.

## Ops files on Air (if present)
- `~/.chaojiji/orchestration.md` — update when touching living ops brief so it matches: front door = jev.
