# Company OS: 10-minute demonstration

This directory contains actual outputs from the project's deterministic two-day CLI run, a written walkthrough transcript and its chapter timestamps. All business data and external actions are simulated. No actual customers, revenue, outreach, posting or spending are involved.

## Reproduce the demo

From the repository root, using Python 3.11+:

```bash
bash demo/run_demo.sh demo-output
```

The script runs day 1, simulates approval of the $20 campaign proposal, rejects external outreach, then runs day 2 using the same database. Inspect the generated JSON files; the trace timestamps will differ across runs. The demo database is created in a temporary directory.

## Verified results

| Metric | Day 1 | Day 2 |
| --- | ---: | ---: |
| Completed tasks | 9 | 9 |
| Skills activated | 12 | 12 |
| Trace events (including operator decisions) | 57 | 55 |
| Actual external actions | 0 | 0 |
| Content variants | 1 | 2 |

The system exposes 13 skill metadata entries, but only 12 skill instruction files are activated each day. The alternate market-research-lite skill stays unopened. Marketing's brand instructions are loaded on demand after selecting content-strategy; distribution only becomes eligible after the content artifact exists.

On day one the campaign proposal is simulated-executed and lead outreach is rejected. On day two the new proposals remain pending. Day-two CEO priority and marketing variants change based on the previous day's persisted experiment.

## Files

- `day1-run.json`, `day2-run.json`: original run results.
- `day1-status.json`, `day2-status.json`: status snapshots after the recorded decisions.
- `day1-trace.json`, `day2-trace.json`: audit events including progressive discovery.
- `day1-artifacts.json`, `day2-artifacts.json`: business work products.
- `transcript.md`: written explanation with chapters.
- `chapters.json`: playback timing.
- `run_demo.sh`: reproduces the run.

The silent visual replay demonstrates the tested offline backend. The optional live-model backend and real company integrations are not part of this run.

## Render the silent walkthrough

The [10-minute MP4](Company_OS_10_minute_demo.mp4) is a 720p silent visual replay of the CLI results with no audio track. To regenerate it on Linux, install Python Pillow, FFmpeg with the `libx264` encoder, and DejaVu Sans fonts. Run `python demo/render.py`. The renderer uses `story.py` and the recorded chapter times; no speech synthesizer is needed. It writes temporary frames next to the output; avoid checking those intermediates in. This is a replay, not a live business execution.
