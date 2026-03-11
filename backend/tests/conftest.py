"""Base de données isolée pour les tests."""
import os
import tempfile

import pytest

_tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp.close()
os.environ["LOTO_DB_PATH"] = _tmp.name


@pytest.fixture(autouse=True)
def _init_test_db():
    from app.database import init_db
    init_db()
