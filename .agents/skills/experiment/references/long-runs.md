# Long, queued and hand-recorded runs

## Before a long run

- Do a short run through the full path, including saving, resuming and final evaluation.
- Estimate time and memory from measured throughput. Allow disk space for two checkpoints.
- Decide what would make you stop early (divergence, a passed limit), and who may stop it.
- Check a permitted device once. If the check fails, availability is unknown. The wrapper's own hardware record needs no action.

## Slurm

`python tools/run.py --help` gives the exact options. Pass the partition, time and devices the user has approved. Adding `--signal=B:TERM@60` gives the wrapper time to record a timeout. A record saying `queued` or `running` is the last recorded state, not a live check.

## Checkpoints

- Fix the selection rule before training. Select on development data only, never on test results.
- Keep the latest resumable checkpoint, with optimizer, random state and data position, and the best development one.
- Write a new checkpoint completely before removing the old one.
- For large files stored elsewhere, record the location and hash.

## Resuming and retrying

Use `--retry-of <run>` for a new attempt. Note whether it continues from a checkpoint or starts again, and count the cost of both. Either way it is the same repeat, not a new one. Check that a resumed run matches an uninterrupted one before relying on it. Do not retry a failure without a reason to expect a different outcome.

## Records by hand

For work with no command, such as a manual measurement or an old result, write `experiments/<name>/runs/<date>-<label>/run.json`:

```json
{"label": "base-s1", "status": "finished", "start": "2025-03-01T09:00:00Z", "end": null, "duration_seconds": null,
 "devices": {"count": 1, "type": "A100"}, "commit": null, "retry_of": null, "note": "Entered by hand from the lab notes."}
```

`label` and `status` (`finished`, `failed` or `interrupted`) are enough to start. Use `null` for anything unknown, never zero or a guess. If a run died without recording its end, set `status` to `interrupted` and explain in `note`.

## Cleanup

Only when authorized. Check that nothing uses the files, then record what was removed, its hash and why. Keep scores, logs and plans. Being able to rerun is not a backup.
