"""Hermetic Toolkit fixtures for the integration tests, namely the ``hook`` fixture.

A pipeline configuration is written to a temporary folder and its entities are
registered in an in-memory mockgun Shotgun, so no live site is needed. Like
tank_test, everything is resolved from the tk-core that ``sgtk`` is imported from.
"""

import json
import threading
from pathlib import Path

import pytest

# Toolkit is imported inside the fixtures: pytest loads this conftest before the
# pytest_tank_test plugin has put tk-core on sys.path.

FIXTURES_CONFIG = Path(__file__).resolve().parent / "fixtures" / "config"
PROJECT_TANK_NAME = "unit_test_project"
PIPELINE_CONFIG_CODE = "Primary"
STORAGE_ROOT_NAME = "unit_tests"
MOCK_SG_URL = "http://unit_test_mock_sg"


def _tk_core_root():
    """Root of the tk-core repo that ``sgtk`` was imported from."""
    import sgtk

    return Path(sgtk.__file__).resolve().parents[2]


def _schema_paths():
    """Return the (schema, schema_entity) pickles shipped with that tk-core's tests."""
    mockgun_dir = _tk_core_root() / "tests" / "fixtures" / "mockgun"
    return mockgun_dir / "schema.pickle", mockgun_dir / "schema_entity.pickle"


@pytest.fixture(autouse=True)
def _toolkit_state(tmp_path, monkeypatch):
    """Sandbox Toolkit's user state and process-wide caches for each test."""
    import tank.context
    import tank.util.shotgun.connection
    from tank.util.user_settings import UserSettings

    shotgun_home = tmp_path / "shotgun_home"
    shotgun_home.mkdir()
    monkeypatch.setenv("SHOTGUN_HOME", str(shotgun_home))
    UserSettings.clear_singleton()
    try:
        yield
    finally:
        UserSettings.clear_singleton()
        # Connections are cached per thread, so a previous test's mock would leak otherwise.
        tank.util.shotgun.connection._g_sg_cached_connections = threading.local()
        tank.context._flowam_fields_cache.clear()


@pytest.fixture
def mock_shotgun(monkeypatch):
    """An in-memory Shotgun that replaces every connection Toolkit opens."""
    from tank_vendor.shotgun_api3.lib import mockgun

    schema_path, schema_entity_path = _schema_paths()
    if not (schema_path.exists() and schema_entity_path.exists()):
        raise RuntimeError(f"mockgun schema not found under {schema_path.parent}")
    mockgun.Shotgun.set_schema_paths(str(schema_path), str(schema_entity_path))

    sg = mockgun.Shotgun(MOCK_SG_URL)
    sg.server_info = {"version": (7, 0, 0)}

    for target in (
        "tank.util.shotgun.connection.create_sg_connection",
        "tank.util.shotgun.create_sg_connection",
    ):
        monkeypatch.setattr(target, lambda *args, **kwargs: sg)
    for target in (
        "tank.util.shotgun.connection.get_associated_sg_base_url",
        "tank.util.shotgun.get_associated_sg_base_url",
    ):
        monkeypatch.setattr(target, lambda *args, **kwargs: MOCK_SG_URL)
    return sg


@pytest.fixture
def pipeline_config(tmp_path, mock_shotgun, monkeypatch):
    """Build a pipeline configuration the way tank_test does for a simple config.

    The configuration is referenced from the fixtures folder via ``source_descriptor``
    rather than copied, and the project and storage share one ``tank_temp`` folder.
    The tk-shell engine is resolved from the sibling of the tk-core under test.

    Returns the pipeline configuration root folder.
    """
    tank_temp = tmp_path / "tank_temp"
    tank_temp.mkdir()
    monkeypatch.setenv("SHOTGUN_REPOS_ROOT", str(_tk_core_root().parent))

    project = mock_shotgun.create(
        "Project",
        {
            "name": PROJECT_TANK_NAME,
            "tank_name": PROJECT_TANK_NAME,
            "archived": False,
            "is_template": False,
        },
    )
    (tank_temp / PROJECT_TANK_NAME).mkdir()

    pc_root = tank_temp / f"{PROJECT_TANK_NAME}_pipeline_configuration"
    (pc_root / "cache").mkdir(parents=True)
    # Toolkit checks for this file to tell that the install has been localized.
    (pc_root / "install" / "core").mkdir(parents=True)
    (pc_root / "install" / "core" / "_core_upgrader.py").write_text("foo bar")

    pc_entity = mock_shotgun.create(
        "PipelineConfiguration",
        {
            "code": PIPELINE_CONFIG_CODE,
            "project": project,
            "windows_path": str(pc_root),
            "linux_path": str(pc_root),
            "mac_path": str(pc_root),
        },
    )
    storage_paths = {
        "windows_path": str(tank_temp),
        "linux_path": str(tank_temp),
        "mac_path": str(tank_temp),
    }
    mock_shotgun.create("LocalStorage", {"code": STORAGE_ROOT_NAME, **storage_paths})

    # JSON is valid YAML, so json.dumps keeps these files dependency-free.
    config_core = pc_root / "config" / "core"
    config_core.mkdir(parents=True)
    (config_core / "pipeline_configuration.yml").write_text(
        json.dumps(
            {
                "project_name": PROJECT_TANK_NAME,
                "use_shotgun_path_cache": True,
                "pc_id": pc_entity["id"],
                "project_id": project["id"],
                "pc_name": PIPELINE_CONFIG_CODE,
                "source_descriptor": {"type": "path", "path": str(FIXTURES_CONFIG)},
            }
        )
    )
    (config_core / "roots.yml").write_text(
        json.dumps({STORAGE_ROOT_NAME: storage_paths})
    )
    (config_core / "install_location.yml").write_text(
        json.dumps(
            {
                key.removesuffix("_path").capitalize(): value
                for key, value in pc_entity.items()
                if key.endswith("_path")
            }
        )
    )
    return pc_root


@pytest.fixture
def tk(pipeline_config):
    """The Toolkit API instance for the test pipeline configuration."""
    import sgtk

    return sgtk.sgtk_from_path(str(pipeline_config))


@pytest.fixture
def engine(tk):
    """A started tk-shell engine, which loads the apps from the test configuration."""
    import sgtk

    engine = sgtk.platform.start_engine("tk-shell", tk, sgtk.Context(tk))
    try:
        yield engine
    finally:
        # Tests may destroy the engine themselves, so only tear it down if still current.
        if sgtk.platform.current_engine() is engine:
            engine.destroy()
