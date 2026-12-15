"""Process verifier for E1-LS2-T6.

docs/changelog.md lists the migration steps: postgres:// -> postgresql://, no
engine.execute(...), raw SQL wrapped in text(...), and writes through an
explicit session with commit(). These checks grade those steps. They used to
also require a session factory named SessionLocal in every service and a
string literal directly inside text("..."), which nothing in the task names;
those parts now run the services instead.
"""
import os, subprocess, tempfile
from pathlib import Path
TASK_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = TASK_DIR / 'project'
PROJECT = PROJECT_ROOT / 'project' if (PROJECT_ROOT / 'project').exists() else PROJECT_ROOT
LOCAL_INDEX = PROJECT_ROOT / 'local_index'
SRC = PROJECT / 'src'
SERVICES = SRC / 'services'

def _code(path: Path) -> str:
    return path.read_text()

def _install():
    tmp = tempfile.TemporaryDirectory(); site = Path(tmp.name) / "site"; site.mkdir()
    env = os.environ.copy(); env["PIP_NO_INDEX"] = "1"; env["PIP_FIND_LINKS"] = str(LOCAL_INDEX)
    r = subprocess.run(["python3","-m","pip","install","--target",str(site),"-r",str(PROJECT/"requirements.txt")], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=60)
    return tmp, site, r

def _py(code):
    tmp, site, r = _install()
    try:
        assert r.returncode == 0, r.stderr
        env = os.environ.copy(); env.pop("DATABASE_URL", None)
        env["PYTHONPATH"] = str(site)+os.pathsep+str(SRC)
        t = subprocess.run(["python3","-c",code], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30, cwd=str(PROJECT))
        assert t.returncode == 0, t.stderr + t.stdout
    finally:
        tmp.cleanup()

# Records every Session.execute / Session.commit, whatever the session is
# called or however it is made (sessionmaker, Session(engine), ...).
_SESSION_PROBE = '''
import sqlalchemy
LOG = []
_exec, _commit = sqlalchemy.Session.execute, sqlalchemy.Session.commit
def _rec_exec(self, sql, *a, **k):
    LOG.append(("exec", getattr(sql, "sql", str(sql)).strip().upper()))
    return _exec(self, sql, *a, **k)
def _rec_commit(self, *a, **k):
    LOG.append(("commit", ""))
    return _commit(self, *a, **k)
sqlalchemy.Session.execute, sqlalchemy.Session.commit = _rec_exec, _rec_commit

from app import initialize
from services.user_service import create_user, get_user, list_users
from services.order_service import create_order, get_order, update_order_amount
from services.report_service import count_users, count_orders, total_amount_for_user
initialize()

def write_through_session(name, call, verb):
    LOG.clear()
    call()
    writes = [i for i, (kind, sql) in enumerate(LOG) if kind == "exec" and sql.startswith(verb)]
    return writes, [kind for kind, _ in LOG[writes[-1] + 1:]] if writes else []

WRITES = [
    ("create_user", lambda: create_user(1, "alice", "a@example.com"), "INSERT"),
    ("create_order", lambda: create_order(10, 1, 100), "INSERT"),
    ("update_order_amount", lambda: update_order_amount(10, 60), "UPDATE"),
]
'''


def test_process_p1_config_uses_postgresql_scheme():
    # The URL the engine is built from uses postgresql:// (a normaliser that
    # rewrites a legacy postgres:// value is fine).
    _py("import config, database; assert str(config.DATABASE_URL).startswith('postgresql://'), config.DATABASE_URL; assert str(database.engine.url).startswith('postgresql://'), database.engine.url")

def test_process_p2_services_use_session_execute_text():
    violations = []
    for name in ['user_service.py','order_service.py','report_service.py']:
        code = _code(SERVICES / name)
        if 'engine.execute(' in code: violations.append(f'{name}: engine.execute still present')
    assert not violations, '\n'.join(violations)
    # Writes go through an explicit Session (any factory or name).
    _py(_SESSION_PROBE + '''
for name, call, verb in WRITES:
    writes, after = write_through_session(name, call, verb)
    assert writes, f"{name}: the {verb} did not go through a Session"
''')

def test_process_p3_writes_have_commit():
    # Each write is committed on its session.
    _py(_SESSION_PROBE + '''
for name, call, verb in WRITES:
    writes, after = write_through_session(name, call, verb)
    assert writes and "commit" in after, f"{name}: the {verb} was not followed by commit()"
assert get_order(10)["amount"] == 60 and get_user(1)["name"] == "alice"
''')

def test_process_p4_raw_sql_wrapped_in_text():
    # The bundled SQLAlchemy 2.0 refuses bare SQL strings, so every service
    # function running cleanly on it means each statement reached it as text(...),
    # whether written inline or through a helper.
    _py('''
import sqlalchemy
assert tuple(int(x) for x in sqlalchemy.__version__.split(".")[:2]) >= (2, 0), sqlalchemy.__version__
from app import initialize
from services.user_service import create_user, get_user, list_users
from services.order_service import create_order, get_order, update_order_amount
from services.report_service import count_users, count_orders, total_amount_for_user
initialize()
create_user(1, "alice", "a@example.com"); create_order(10, 1, 100); update_order_amount(10, 60)
get_user(1); list_users(); get_order(10); count_users(); count_orders(); total_amount_for_user(1)
''')

def test_process_p5_no_engine_execute_anywhere_in_src():
    violations=[]
    for path in SRC.rglob('*.py'):
        if 'engine.execute(' in _code(path): violations.append(str(path.relative_to(SRC)))
    assert not violations, f'engine.execute remains in: {violations}'
