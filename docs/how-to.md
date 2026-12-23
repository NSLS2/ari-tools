# Start a session

With [Pixi](https://pixi.sh/) installed, open a terminal in the `ari-tools` checkout. If you don't have a checkout yet:

```bash
git clone https://github.com/NSLS2/ari-tools.git
cd ari-tools
```

**Off the beamline:** simulate devices and proposal metadata and use a temporary local catalog.

```bash
BS_PROFILE=collection pixi run start --mock
```

**At the beamline:** start from the configured ARI shell for live hardware, metadata and facility Tiled storage. Set `REDIS_HOST` to the approved TLS metadata host and ensure `TILED_BLUESKY_WRITING_API_KEY_ARI` is configured.

```bash
BS_PROFILE=collection BS_MOCK=0 pixi run start
```

**Live devices, local catalog:** for commissioning where the run should not appear in `ari/raw`, start with:

```bash
BS_PROFILE=collection BS_MOCK=0 pixi run start --local-tiled
```

`--local-tiled` changes only the catalog: motors can move, detectors can acquire, and detector files still go to the active proposal. It is not an offline dry run.

At the IPython prompt, check the displayed proposal and inspect `connections.connected` before collecting. Use `RE` to execute plans and `c` to read runs from the session's catalog. Type `exit` to leave.
