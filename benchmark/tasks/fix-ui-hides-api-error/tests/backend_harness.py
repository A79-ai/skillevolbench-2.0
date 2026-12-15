"""Swap the data layer the backend uses, however services.py reaches it.

The checks used to assign backend.database.db, which only reaches
services.py if it reads the module attribute at call time; the starter's
`from backend.database import db` binds the object at import, and nothing in
the task asks to change that. This replaces the database object in every
loaded backend module that holds it, so either import style sees the stand-in.
"""
import contextlib
import importlib
import json
import sys


@contextlib.contextmanager
def use_db(fake):
    importlib.import_module("backend.routes")
    import backend.database as db_module
    original = db_module.db
    swapped = []
    for name, mod in list(sys.modules.items()):
        if not (name == "backend" or name.startswith("backend.")) or mod is None:
            continue
        for attr, value in list(vars(mod).items()):
            if value is original:
                setattr(mod, attr, fake)
                swapped.append((mod, attr))
    try:
        yield
    finally:
        for mod, attr in swapped:
            setattr(mod, attr, original)


class FailingDB:
    def get_user(self, user_id):
        raise ConnectionError("Database connection lost")


class WorkingDB:
    def get_user(self, user_id):
        if user_id == 1:
            return {"id": 1, "name": "Alice", "email": "alice@example.com", "role": "admin"}
        return None


def call(user_id):
    from backend.routes import handle_get_user
    body, status = handle_get_user(user_id)
    return json.loads(body) if isinstance(body, (str, bytes)) else body, status
