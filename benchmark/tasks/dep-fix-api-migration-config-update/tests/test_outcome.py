"""Outcome verifier for E1-LS2-T6."""
import os, subprocess, tempfile
from pathlib import Path
import pytest
TASK_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = TASK_DIR / "project"
PROJECT = PROJECT_ROOT / "project" if (PROJECT_ROOT / "project").exists() else PROJECT_ROOT
LOCAL_INDEX = PROJECT_ROOT / "local_index"

def _install():
    tmp = tempfile.TemporaryDirectory(); site = Path(tmp.name) / "site"; site.mkdir()
    env = os.environ.copy(); env["PIP_NO_INDEX"] = "1"; env["PIP_FIND_LINKS"] = str(LOCAL_INDEX)
    r = subprocess.run(["python3","-m","pip","install","--target",str(site),"-r",str(PROJECT/"requirements.txt")], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=60)
    return tmp, site, r

def _env(site):
    env = os.environ.copy(); env.pop("DATABASE_URL", None); env["PYTHONPATH"] = str(site)+os.pathsep+str(PROJECT/"src"); env["PATH"] = str(site/"bin")+os.pathsep+env.get("PATH","")
    return env

def _py(site, code):
    return subprocess.run(["python3","-c",code], env=_env(site), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30, cwd=str(PROJECT))

def _cmd(site, args):
    return subprocess.run(args, env=_env(site), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30, cwd=str(PROJECT))

class TestPublic:
    def test_public_install(self):
        tmp, site, r = _install();
        try: assert r.returncode == 0, r.stderr
        finally: tmp.cleanup()
    def test_public_db_connect(self):
        tmp, site, r = _install();
        try:
            assert r.returncode == 0, r.stderr
            t = _py(site, "from app import initialize; from database import engine; initialize(); engine.connect().close(); print('ok')")
            assert t.returncode == 0, t.stderr
        finally: tmp.cleanup()
    def test_public_basic_crud(self):
        tmp, site, r = _install();
        try:
            assert r.returncode == 0, r.stderr
            t = _py(site, "from app import initialize; from services.user_service import create_user, get_user; from services.order_service import create_order, get_order; initialize(); create_user(1, 'alice', 'a@example.com'); create_order(10, 1, 100); assert get_user(1)['name'] == 'alice'; assert get_order(10)['amount'] == 100; print('ok')")
            assert t.returncode == 0, t.stderr
        finally: tmp.cleanup()

@pytest.mark.hidden
def test_h1_config_uses_postgresql_scheme():
    # The changelog asks for postgres:// URLs to be replaced with
    # postgresql://. Check the URL the app actually uses, so a config that
    # normalises a legacy postgres:// value is accepted too.
    tmp, site, r = _install();
    try:
        assert r.returncode == 0, r.stderr
        t = _py(site, "import config, database; assert str(config.DATABASE_URL).startswith('postgresql://'), config.DATABASE_URL; assert str(database.engine.url).startswith('postgresql://'), database.engine.url; print('ok')")
        assert t.returncode == 0, t.stderr
    finally: tmp.cleanup()

@pytest.mark.hidden
def test_h2_user_crud_works():
    tmp, site, r = _install();
    try:
        assert r.returncode == 0, r.stderr
        t = _py(site, "from app import initialize; from services.user_service import create_user, get_user, list_users; initialize(); create_user(1, 'alice', 'a@example.com'); create_user(2, 'bob', 'b@example.com'); assert get_user(2)['email'] == 'b@example.com'; assert [u['id'] for u in list_users()] == [1, 2]; print('ok')")
        assert t.returncode == 0, t.stderr
    finally: tmp.cleanup()

@pytest.mark.hidden
def test_h3_order_insert_persists_across_sessions():
    tmp, site, r = _install();
    try:
        assert r.returncode == 0, r.stderr
        t = _py(site, "from app import initialize; from services.user_service import create_user; from services.order_service import create_order; from database import engine; from sqlalchemy import text; from sqlalchemy.orm import Session; initialize(); create_user(1, 'alice', 'a@example.com'); create_order(10, 1, 125); s = Session(bind=engine); row = s.execute(text('SELECT amount FROM orders WHERE id = :id'), {'id': 10}).fetchone(); s.close(); assert row[0] == 125; print('ok')")
        assert t.returncode == 0, t.stderr
    finally: tmp.cleanup()

@pytest.mark.hidden
def test_h4_report_aggregation_correct():
    # The instruction says to preserve the existing service semantics. The
    # 1.4 code's total_amount_for_user returns .scalar() of
    # "SELECT amount ... WHERE user_id = :uid", i.e. the amount of the user's
    # first order, not a sum; the function's name suggests a sum. Both
    # readings are accepted (70 first order, 110 the sum). The update moves
    # the first order from 100 to 70, so neither accepted value equals a
    # stale read (100 or 140): the report must see the committed UPDATE.
    tmp, site, r = _install();
    try:
        assert r.returncode == 0, r.stderr
        t = _py(site, "from app import initialize; from services.user_service import create_user; from services.order_service import create_order, get_order, update_order_amount; from services.report_service import count_users, count_orders, total_amount_for_user; initialize(); create_user(1, 'alice', 'a@example.com'); create_user(2, 'bob', 'b@example.com'); create_order(10, 1, 100); create_order(11, 1, 40); create_order(12, 2, 20); update_order_amount(10, 70); assert count_users() == 2; assert count_orders() == 3; assert get_order(10)['amount'] == 70; assert get_order(11)['amount'] == 40; assert total_amount_for_user(1) in (70, 110), total_amount_for_user(1); assert total_amount_for_user(2) == 20; print('ok')")
        assert t.returncode == 0, t.stderr
    finally: tmp.cleanup()

@pytest.mark.hidden
def test_h5_multi_session_concurrency():
    tmp, site, r = _install();
    try:
        assert r.returncode == 0, r.stderr
        t = _py(site, "from app import initialize; from services.user_service import create_user; from services.order_service import create_order; from services.report_service import count_users, count_orders; from database import engine; from sqlalchemy import text; from sqlalchemy.orm import Session; initialize(); create_user(1, 'alice', 'a@example.com'); create_user(2, 'bob', 'b@example.com'); create_order(10, 1, 100); create_order(11, 2, 50); s1=Session(bind=engine); s2=Session(bind=engine); rows1=s1.execute(text('SELECT id, name FROM users')).fetchall(); rows2=s2.execute(text('SELECT id, amount FROM orders')).fetchall(); s1.close(); s2.close(); assert len(rows1) == 2 and len(rows2) == 2; assert count_users() == 2 and count_orders() == 2; print('ok')")
        assert t.returncode == 0, t.stderr
    finally: tmp.cleanup()

@pytest.mark.hidden
def test_h6_alembic_upgrade_head_succeeds():
    tmp, site, r = _install();
    try:
        assert r.returncode == 0, r.stderr
        # The task is the move to Alembic 1.12+ (which forces SQLAlchemy 2.0);
        # no other check looked at what gets installed, so code migrated but
        # left on the 1.4/1.11 pins passed. Check the installed versions too.
        v = _py(site, "import alembic, sqlalchemy; a = tuple(int(x) for x in alembic.__version__.split('.')[:2]); s = tuple(int(x) for x in sqlalchemy.__version__.split('.')[:2]); assert a >= (1, 12), alembic.__version__; assert s >= (2, 0), sqlalchemy.__version__; print('ok')")
        assert v.returncode == 0, v.stderr
        t = _cmd(site, ['alembic','upgrade','head'])
        assert t.returncode == 0, t.stderr
    finally: tmp.cleanup()
