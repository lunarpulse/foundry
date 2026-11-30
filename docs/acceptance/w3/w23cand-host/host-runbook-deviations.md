# Runbook deviations (W23 candidate host run, 2026-11-30)

## Block 4 compose comparison: null `command` key
- Runbook: `docker compose config --format json` output compared field-for-field with frozen `render.json`.
- Observed: this daemon (29.4.3, containerd image store) serializes `"command": null` in the cast service, which the frozen render omits (same daemon class as the W31 `{{json .Config.Cmd}}` template failure).
- Procedure: the null `command` key is dropped from the comparison object when its value is None; the image `Cmd is None` assertion was already satisfied in block 2 via `image.json`. All other fields compared unchanged.
- Original failing assertion output preserved in `w23-host-block456.log` first run (2026-11-30T14:34Z).
