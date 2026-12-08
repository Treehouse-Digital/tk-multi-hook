# tk-multi-hooks tests

Integration tests for `MultiHooksApp` in [app.py](../app.py). They implicitly uses `tk-toolchain` to set up a minimal Toolkit configuration, start a `tk-shell` engine, and check the callbacks the app forwards to its hook.

## Layout

- `conftest.py`: pytest fixtures that build the test pipeline, all resolved from the tk-core that `sgtk` is imported from (as `tank_test` does):
  - `mock_shotgun`: an in-memory mockgun that replaces every network connection.
  - `pipeline_config`: writes a pipeline configuration into a temporary `tank_temp` folder, referencing `fixtures/config` via `source_descriptor`, and registers its Project, PipelineConfiguration, and LocalStorage in mockgun.
  - `tk`: the Toolkit API instance for that configuration.
  - `engine`: a started tk-shell engine that loads this app.
  - An autouse fixture that sandboxes `SHOTGUN_HOME` and resets Toolkit's caches between tests.
- `test_app.py`: checks the hook's lifecycle, file events, and destroy callback.
- `fixtures/config/hooks/recording_hook.py`: a hook that records each callback it receives in `self.calls`.
- `fixtures/config/core/`: the `pick_environment` hook and the roots and templates for the test pipeline.

The mockgun schema is read from the imported tk-core's `tests/fixtures/mockgun/schema*.pickle`, so no network access or credentials are needed.

## Setup

1. Create the virtual environment and install tk-toolchain, which provides `pytest` and `tk-toolchain` to handle the test environment.

   ```bash
   python3.11 -m venv .venv
   .venv/bin/pip install pytest-cov 'git+https://github.com/shotgunsoftware/tk-toolchain.git#egg=tk-toolchain'
   ```

   Or via uv:

   ```bash
   uv venv --python=3.11
   uv pip install pytest-cov 'git+https://github.com/shotgunsoftware/tk-toolchain.git#egg=tk-toolchain'
   ```

2. Clone down the required `tk-*` repos adjacent/as siblings of this repository.

   > ⚠️ Only run these if you don't have those repos already cloned down.

   ```bash
   git clone --depth=1 --recurse-submodules git@github.com:shotgunsoftware/tk-core.git ../tk-core
   git clone --depth=1 --recurse-submodules git@github.com:shotgunsoftware/tk-shell.git ../tk-shell
   ```

   Alternatively these can also be cloned under `.venv/SHOTGUN_REPOS_ROOT` to keep everything
   contained inside `.venv` and setup the `SHOTGUN_REPOS_ROOT` env var to use it.

   ```bash
   mkdir -p .venv/SHOTGUN_REPOS_ROOT
   for TK_NAME in core shell
   do git -C .venv/SHOTGUN_REPOS_ROOT \
     clone --depth=1 --recurse-submodules \
     git@github.com:shotgunsoftware/tk-"$TK_NAME".git
   done
   export SHOTGUN_REPOS_ROOT="$(readlink -e .venv/SHOTGUN_REPOS_ROOT)"
   ```

## Running the tests

From the repository root, run the venv's Python directly (no activation needed):

```bash
.venv/bin/python -m pytest tests
```
