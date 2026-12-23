# ari-tools

Tools for the NSLS-II ARI (29-ID-2) beamline: ophyd-async devices, Bluesky plans and the beamline collection profile.

[![CI](https://github.com/NSLS2/ari-tools/actions/workflows/ci.yml/badge.svg)](https://github.com/NSLS2/ari-tools/actions/workflows/ci.yml)
[![Docs](https://github.com/NSLS2/ari-tools/actions/workflows/docs.yml/badge.svg)](https://nsls2.github.io/ari-tools/)

**Documentation:** <https://nsls2.github.io/ari-tools/>

## Repository layout

| Path | Contents |
| --- | --- |
| `src/ari_tools/devices/` | ARI device classes |
| `src/ari_tools/plans/` | Bluesky plans for commissioning and scanning |
| `src/ari_tools/utils.py` | Shared helpers |
| `src/ari_tools/profiles/` | Collection profile and Queue Server permissions |
| `tests/` | Unit, integration and opt-in workstation acceptance tests |
| `docs/` | Sphinx documentation sources (Markdown) |

## Getting started

Install [Pixi](https://pixi.sh), then:

```bash
git clone https://github.com/NSLS2/ari-tools.git
cd ari-tools
pixi task list
```

For simulated devices and proposal metadata, with a temporary local catalog:

```bash
BS_PROFILE=collection pixi run start --mock
```

For **live hardware**, from a configured ARI workstation:

```bash
BS_PROFILE=collection BS_MOCK=0 pixi run start
```

The terminal task supplies `BEAMLINE_ACRONYM=ARI` and `REDIS_PORT=6380`. For live use, set `REDIS_HOST` to the approved ARI metadata Redis host; `nslsii` cannot infer it on ARI. See the [collection profile](docs/profile.md) for live credentials, the `--local-tiled` mode (live hardware, local catalog) and acceptance checks.

### Queue Server

With a local Redis available for queue state, start the RE Manager and HTTP server in separate terminals. Use `BS_MOCK=1` for a simulated worker; omitting it defaults to live hardware.

```bash
BS_MOCK=1 pixi run -e qs qs-backend
pixi run -e qs qs-server
```

The backend uses the collection profile; the HTTP frontend listens on `localhost:60610`.

## Development

| Task | Description |
| --- | --- |
| `pixi run tests` | Run unit and integration tests with coverage, without beamline access |
| `pixi run lint` | Run pre-commit checks |
| `pixi run docs` | Build HTML into `docs/_build/html`; warnings are errors |
| `pixi run docs-live` | Serve documentation with live reload |
| `pixi run update-template` | Update from the Copier template |

Add Markdown pages under `docs/` and link them in the relevant toctree. Edit source docstrings, not the files generated under `docs/api/`, to change the API reference. The `Docs` workflow uploads a `github-pages` artifact for pull requests and deploys to GitHub Pages on pushes to `main` (Pages source: GitHub Actions).

### Running CI locally

The following tasks run the GitHub Actions jobs directly on the host. Put Node.js 24 and either [`act`](https://github.com/nektos/act) with `node24` support (e.g. v0.2.99) or the [`gh act` extension](https://github.com/nektos/gh-act) on `PATH`. On macOS, `brew install act` installs the standalone tool. On Linux, verify the tagged release archive against its `checksums.txt` before installing. Pixi does not supply `act`; `scripts/act.sh` uses it if available and falls back to `gh act`.

| Task | CI jobs |
| --- | --- |
| `pixi run act-lint` | Lint |
| `pixi run act-tests` | Unit tests on Python 3.11, 3.12 and 3.13 |
| `pixi run act-docs` | Documentation build |
| `pixi run act-all` | All three |

Local jobs use a temporary Pixi installation for `setup-pixi`. Artifact uploads, Pages deployment and publishing are skipped under `act`.

## License

BSD-3-Clause, see [LICENSE](LICENSE).
