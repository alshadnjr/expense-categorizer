import pytest


@pytest.fixture(autouse=True)
def isolated_corrections_db(monkeypatch, tmp_path):
    """Keep tests away from the developer's own saved corrections."""
    monkeypatch.setenv("CORRECTIONS_DB", str(tmp_path / "corrections.db"))
