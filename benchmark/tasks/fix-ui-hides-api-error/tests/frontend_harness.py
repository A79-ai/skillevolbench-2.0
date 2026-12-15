"""Render frontend/UserProfile.jsx under node and return the text it shows.

The checks used to look for words such as "status" inside UserProfile.jsx,
although the starter already keeps the status handling in profile_state.js.
This renders the component instead, with `fetch` answering like the backend,
so any split across UserProfile.jsx / api.js / profile_state.js is accepted.

The JSX is bundled with esbuild (installed with npm into a temp folder) and run
against a minimal React stand-in (useState/useEffect/... with a render loop
that settles after the fetch resolves); no DOM or real React is needed.
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

ESBUILD_VERSION = "0.24.0"

_FAKE_REACT = r"""
let hooks = [], idx = 0, dirty = false, effects = [];
function same(a, b) { return a && b && a.length === b.length && a.every((d, k) => Object.is(d, b[k])); }
function useState(init) {
  const i = idx++;
  if (!(i in hooks)) hooks[i] = { v: typeof init === 'function' ? init() : init };
  const h = hooks[i];
  return [h.v, (nv) => { const v = typeof nv === 'function' ? nv(h.v) : nv; if (!Object.is(v, h.v)) { h.v = v; dirty = true; } }];
}
function useReducer(reducer, init, initFn) {
  const i = idx++;
  if (!(i in hooks)) hooks[i] = { v: initFn ? initFn(init) : init };
  const h = hooks[i];
  return [h.v, (a) => { const v = reducer(h.v, a); if (!Object.is(v, h.v)) { h.v = v; dirty = true; } }];
}
function useEffect(fn, deps) {
  const i = idx++;
  const h = hooks[i];
  if (!h || !deps || !same(deps, h.deps)) { hooks[i] = { deps }; effects.push(fn); }
}
function useRef(v) { const i = idx++; if (!(i in hooks)) hooks[i] = { current: v }; return hooks[i]; }
function useMemo(f, deps) {
  const i = idx++;
  const h = hooks[i];
  if (!h || !deps || !same(deps, h.deps)) hooks[i] = { deps, v: f() };
  return hooks[i].v;
}
function useCallback(f, deps) { return useMemo(() => f, deps); }
const Fragment = 'fragment';
function h(type, props) { props = props || {}; return typeof type === 'function' ? type(props) : { type, props }; }
function createElement(type, props, ...children) {
  props = Object.assign({}, props);
  if (children.length) props.children = children.length === 1 ? children[0] : children;
  return h(type, props);
}
function text(node) {
  if (node == null || typeof node === 'boolean') return '';
  if (typeof node === 'string' || typeof node === 'number') return String(node);
  if (Array.isArray(node)) return node.map(text).join('');
  if (node.props) {
    const attrs = ['className', 'role', 'id'].filter(a => node.props[a]).map(a => `[${a}=${node.props[a]}]`).join('');
    return attrs + text(node.props.children) + ' ';
  }
  return '';
}
async function renderSettled(Component, props) {
  hooks = []; effects = [];
  const snapshots = [];
  const once = () => {
    idx = 0; dirty = false;
    const out = text(Component(props));
    const run = effects; effects = [];
    for (const f of run) f();
    snapshots.push(out);
  };
  once();
  for (let k = 0; k < 100; k++) {
    await new Promise(r => setTimeout(r, 0));
    if (dirty || effects.length) once();
  }
  return { initial: snapshots[0], final: snapshots[snapshots.length - 1], snapshots };
}
const React = { createElement, Fragment, useState, useReducer, useEffect, useLayoutEffect: useEffect, useRef, useMemo, useCallback };
module.exports = Object.assign({ default: React, __esModule: true, __renderSettled: renderSettled }, React);
"""

_FAKE_RUNTIME = r"""
const R = require('./index.js');
function jsx(type, props) { return typeof type === 'function' ? type(props || {}) : { type, props: props || {} }; }
module.exports = { jsx, jsxs: jsx, jsxDEV: jsx, Fragment: R.Fragment };
"""

_RUNNER = r"""
const path = require('path');
const [, , esbuildPath, entry, fakeDir, scenario] = process.argv;
const esbuild = require(esbuildPath);
(async () => {
  const scen = JSON.parse(scenario);
  const fake = (p) => path.join(fakeDir, p === 'react' ? 'index.js' : 'jsx-runtime.js');
  const out = await esbuild.build({
    stdin: { contents: `export { default } from ${JSON.stringify(entry)};`, resolveDir: path.dirname(entry), loader: 'js' },
    bundle: true, platform: 'node', format: 'cjs', write: false, jsx: 'automatic', logLevel: 'silent',
    loader: { '.js': 'jsx', '.jsx': 'jsx' },
    plugins: [{ name: 'fake-react', setup(b) {
      b.onResolve({ filter: /^react(\/jsx-(dev-)?runtime)?$/ }, a => ({ path: fake(a.path), external: true }));
    } }],
  });
  const mod = { exports: {} };
  new Function('module', 'exports', 'require', out.outputFiles[0].text)(mod, mod.exports, require);
  const Component = mod.exports.default && mod.exports.default.default ? mod.exports.default.default : (mod.exports.default || mod.exports);
  global.fetch = async () => ({
    ok: scen.status >= 200 && scen.status < 300, status: scen.status,
    json: async () => scen.body, text: async () => JSON.stringify(scen.body),
  });
  const result = await require(path.join(fakeDir, 'index.js')).__renderSettled(Component, { userId: 1 });
  console.log(JSON.stringify(result));
})().catch(e => { console.error(e && e.stack || String(e)); process.exit(1); });
"""


def _esbuild_dir() -> Path:
    base = Path(tempfile.gettempdir()) / f"verifier-esbuild-{ESBUILD_VERSION}"
    pkg = base / "node_modules" / "esbuild"
    if not pkg.exists():
        base.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(
            ["npm", "install", "--no-audit", "--no-fund", "--silent", "--prefix", str(base), f"esbuild@{ESBUILD_VERSION}"],
            capture_output=True, text=True, timeout=300,
        )
        assert pkg.exists(), f"could not install esbuild for the frontend check:\n{r.stdout}\n{r.stderr}"
    return pkg


def render_profile(project_dir, status, body):
    """Render UserProfile for userId 1 while the API answers (status, body)."""
    esbuild = _esbuild_dir()
    entry = Path(project_dir).resolve() / "frontend" / "UserProfile.jsx"
    with tempfile.TemporaryDirectory() as tmp:
        fake = Path(tmp) / "fake-react"
        fake.mkdir()
        (fake / "index.js").write_text(_FAKE_REACT)
        (fake / "jsx-runtime.js").write_text(_FAKE_RUNTIME)
        runner = Path(tmp) / "run.js"
        runner.write_text(_RUNNER)
        r = subprocess.run(
            ["node", str(runner), str(esbuild), str(entry), str(fake), json.dumps({"status": status, "body": body})],
            capture_output=True, text=True, timeout=120,
        )
    assert r.returncode == 0, f"UserProfile.jsx did not render:\n{r.stderr[-2000:]}"
    return json.loads(r.stdout.strip().splitlines()[-1])


ERROR_BODY = {"status": "error", "message": "Database connection lost", "data": None}
OK_BODY = {"status": "ok", "data": {"id": 1, "name": "Alice Smith", "email": "alice@example.com", "role": "admin"}}


def shows_error_state(text):
    low = text.lower()
    still_loading = "loading..." in low or "classname=spinner" in low
    return "no data available" not in low and not still_loading and any(
        cue in low for cue in ("error", "database connection lost", "fail", "went wrong", "role=alert")
    )
