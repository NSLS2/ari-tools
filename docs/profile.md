# Collection profile

`ari_tools.profiles.collection` is the Bluesky profile that starts the RunEngine,
connects the beamline devices (see [](devices.md) for the motorized ones) and sets up
callbacks.

Start it with pixi:

```bash
BS_PROFILE=collection pixi run -e terminal start
```

Add `--mock` to run with simulated devices and metadata, for example on a
development machine or in CI.

The profile reads these environment variables. Set them in the shell or in the
`start` task's `env` table in `pixi.toml`.

| Variable | Purpose |
|---|---|
| `BEAMLINE_ACRONYM` / `ENDSTATION_ACRONYM` | Beamline TLA (required) |
| `REDIS_HOST`, `REDIS_PORT` | Redis server for the RunEngine metadata |
| `BLUESKY_JSON_LOG_DIR` | Directory for JSON logs (defaults to `/var/log/bluesky`) |
| `TILED_BLUESKY_WRITING_API_KEY_<TLA>` | API key for writing runs to Tiled |

Runs are written to the `<tla>/raw` catalog (`ari/raw`) on
`https://tiled.nsls2.bnl.gov`, so starting the profile outside mock mode requires
that catalog and its writing API key. Runs that fail to write are backed up as JSON
Lines under `/nsls2/data/<tla>/shared/config/bluesky/tiled_backup`. In interactive
sessions `c` reads the same catalog. With `--mock`, runs go to a temporary local
Tiled server instead, which `c` reads.
