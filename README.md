# ari-tools

Tools for the NSLS-II ARI (29-ID-2) beamline: ophyd-async devices, Bluesky plans and
the beamline collection profile.

[![CI](https://github.com/NSLS2/ari-tools/actions/workflows/ci.yml/badge.svg)](https://github.com/NSLS2/ari-tools/actions/workflows/ci.yml)
[![Docs](https://github.com/NSLS2/ari-tools/actions/workflows/docs.yml/badge.svg)](https://nsls2.github.io/ari-tools/)

**Documentation:** <https://nsls2.github.io/ari-tools/>

## Repository layout

| Path | Contents |
| --------------------------------- | ---------------------------------------------- |
| `src/ari_tools/devices/` | ophyd-async devices |
| `src/ari_tools/plans/` | Bluesky plans |
| `src/ari_tools/profiles/` | Bluesky profiles (e.g. `collection.py`) |
| `tests/` | Unit tests |
| `docs/` | Sphinx documentation sources |

## Getting started

The environment is managed with [pixi](https://pixi.sh). Install it, clone the
repository and list the available tasks:

```bash
git clone https://github.com/NSLS2/ari-tools.git
cd ari-tools
pixi task list
```

### Start the collection profile

```bash
BS_PROFILE=collection pixi run start
```

Add `--mock` to run with simulated devices and metadata (no beamline access needed):

```bash
BS_PROFILE=collection pixi run start --mock
```

The profile needs `BEAMLINE_ACRONYM` (`ARI`), and outside mock mode `REDIS_HOST` and
`REDIS_PORT`; see the [profile documentation](https://nsls2.github.io/ari-tools/profile.html)
for details.

### Queueserver

```bash
pixi run -e qs qs-backend   # RE Manager
pixi run -e qs qs-server    # HTTP server on localhost:60610
```

## Development

| Task | Description |
| -------------------------- | -------------------------------------------- |
| `pixi run tests` | Run the unit tests with coverage |
| `pixi run lint` | Run all pre-commit checks |
| `pixi run docs` | Build the HTML docs into `docs/_build/html` |
| `pixi run docs-live` | Serve the docs with live reload |
| `pixi run update-template` | Update from the copier template |

### Documentation

The docs are built with Sphinx and published to GitHub Pages by the `Docs` workflow
on every push to `main`. Pull requests build the docs (warnings are errors) and
upload the result as a `docs-html` artifact for inspection.

## License

BSD-3-Clause, see [LICENSE](LICENSE).
