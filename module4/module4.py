"""Module 4: integrated working implementation.
Datasets, checkpoints and saved results remain in their existing folders.
Sections retain component prefixes to preserve existing imports and model files.
"""
from __future__ import annotations
from pathlib import Path as _BootstrapPath
import sys as _bootstrap_sys
_root = _BootstrapPath(__file__).resolve().parents[1]
if str(_root) not in _bootstrap_sys.path: _bootstrap_sys.path.insert(0, str(_root))
import argparse
import ast
import importlib
import importlib.abc
import importlib.util
import json
from pathlib import Path
import sys
import types
ROOT = _root
_MAP = None
_PUBLISHED = {}

def mapping():
    global _MAP
    if _MAP is None:
        _MAP = json.loads((ROOT / 'artifacts/refactor_four_files/component_map.json').read_text(encoding='utf-8'))
    return _MAP

class Component(types.ModuleType):

    def __getattr__(self, name):
        canonical = self.__dict__['_canonical']
        meta = mapping()['components'][canonical]
        namespace = _PUBLISHED.get(canonical)
        if namespace is None:
            ensure_group(meta['group'])
            namespace = _PUBLISHED[canonical]
        if name == '__all__':
            return [k for k in meta['exports'] if not k.startswith('_')]
        target = meta['exports'].get(name)
        if target is not None and target in namespace:
            return namespace[target]
        raise AttributeError(f'{canonical} has no attribute {name}')

    def __setattr__(self, name, value):
        canonical = self.__dict__.get('_canonical')
        if canonical and canonical in _PUBLISHED:
            target = mapping()['components'][canonical]['exports'].get(name)
            if target:
                _PUBLISHED[canonical][target] = value
                return
        super().__setattr__(name, value)

    def __delattr__(self, name):
        canonical = self.__dict__.get('_canonical')
        target = mapping()['components'][canonical].get('exports', {}).get(name) if canonical else None
        if target and canonical in _PUBLISHED:
            del _PUBLISHED[canonical][target]
            return
        super().__delattr__(name)

class Loader(importlib.abc.Loader):

    def __init__(self, canonical):
        self.canonical = canonical

    def create_module(self, spec):
        meta = mapping()['components'][self.canonical]
        if 'archived' in meta:
            return None
        module = Component(spec.name)
        module._canonical = self.canonical
        return module

    def exec_module(self, module):
        meta = mapping()['components'][self.canonical]
        module.__file__ = str(ROOT / meta['source'])
        module.__package__ = self.canonical.rpartition('.')[0]
        if 'archived' in meta:
            exec(self.get_code(module.__name__), module.__dict__)
        else:
            ensure_group(meta['group'])

    def get_code(self, fullname):
        meta = mapping()['components'][self.canonical]
        if 'archived' in meta:
            tree = ast.parse((ROOT / meta['archived']).read_text(encoding='utf-8-sig'))

            class Receipts(ast.NodeTransformer):

                def visit_Constant(self, node):
                    if isinstance(node.value, str):
                        node.value = node.value.replace('module4/dashboard.py', 'module4/module4.py')
                    return node

                def visit_Call(self, node):
                    node = self.generic_visit(node)
                    if isinstance(node.func, ast.Attribute) and node.func.attr in {'read_bytes', 'read_text'}:
                        node = ast.copy_location(ast.Call(func=ast.Attribute(value=ast.Name(id='_archive_compat', ctx=ast.Load()), attr=node.func.attr, ctx=ast.Load()), args=[node.func.value, *node.args], keywords=node.keywords), node)
                    elif isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and (node.func.value.id == 'subprocess') and node.args:
                        node.args[0] = ast.Call(func=ast.Attribute(value=ast.Name(id='_archive_compat', ctx=ast.Load()), attr='command', ctx=ast.Load()), args=[node.args[0]], keywords=[])
                    return node
            tree = Receipts().visit(tree)
            at = 1 if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Constant) else 0
            while at < len(tree.body) and isinstance(tree.body[at], ast.ImportFrom) and (tree.body[at].module == '__future__'):
                at += 1
            tree.body.insert(at, ast.Import(names=[ast.alias(name='compatibility_runtime', asname='_archive_compat')]))
            return compile(ast.fix_missing_locations(tree), str(ROOT / meta['source']), 'exec')
        return compile('from compatibility_runtime import run_component\nrun_component(' + repr(self.canonical) + ')', str(ROOT / meta['source']), 'exec')

class Finder(importlib.abc.MetaPathFinder):

    def find_spec(self, fullname, path=None, target=None):
        canonical = mapping()['aliases'].get(fullname)
        if canonical:
            meta = mapping()['components'][canonical]
            if meta.get('native'):
                return None
            return importlib.util.spec_from_loader(fullname, Loader(canonical))
        return None

def install():
    if not any((isinstance(f, Finder) for f in sys.meta_path)):
        sys.meta_path.insert(0, Finder())
    for number in range(1,5):
        name='module'+str(number)
        if name not in sys.modules:
            package=types.ModuleType(name);package.__path__=[str(ROOT/name)];sys.modules[name]=package
    if 'smartport_m2' not in sys.modules:
        package=types.ModuleType('smartport_m2');package.__path__=[str(ROOT/'datasets/mod2/module2/module2/smartport_m2')];sys.modules['smartport_m2']=package
    if str(ROOT) not in sys.path:sys.path.append(str(ROOT))

def publish(canonical, namespace):
    _PUBLISHED[canonical] = namespace

def ensure_group(name):
    module = importlib.import_module(name)
    load = getattr(module, '__load_components__', None)
    if load is not None:
        load()
    return module

def source_path(path):
    path = Path(path)
    if path.exists():
        return path
    try:
        relative = str(path.resolve().relative_to(ROOT)).replace('\\', '/')
    except ValueError:
        return path
    for meta in mapping()['components'].values():
        if meta['source'].replace('\\', '/') == relative:
            return ROOT / (meta['archived'] if 'archived' in meta else meta['group'].replace('.', '/') + '.py')
    return path

def read_bytes(path):
    return source_path(path).read_bytes()

def read_text(path, *args, **kwargs):
    value = source_path(path).read_text(*args, **kwargs)
    original = 'C:\\Users\\SALVIO\\Desktop\\porttrafficoptimization'
    return value.replace(original.replace(chr(92), '/'), str(ROOT).replace(chr(92), '/')).replace(original.replace(chr(92), chr(92)*2), str(ROOT).replace(chr(92), chr(92)*2)).replace(original, str(ROOT))

def command(arguments):
    """Route historical subprocess script paths to consolidated CLI components."""
    arguments = list(arguments)
    if len(arguments) > 1:
        candidate = Path(str(arguments[1]))
        if candidate.suffix == '.py' and (not candidate.exists()):
            try:
                relative = str(candidate.resolve().relative_to(ROOT)).replace('\\', '/')
            except ValueError:
                return arguments
            for canonical, meta in mapping()['components'].items():
                if meta['source'].replace('\\', '/') == relative:
                    return [arguments[0], str(ROOT / 'compatibility_runtime.py'), '--component', canonical, *arguments[2:]]
    return arguments

def run_component(name, arguments=None):
    install()
    canonical = mapping()['aliases'].get(name, name)
    meta = mapping()['components'][canonical]
    previous = sys.argv
    sys.argv = [meta['source'], *(previous[1:] if arguments is None else arguments)]
    try:
        if 'archived' in meta:
            namespace = {'__name__': '__main__', '__file__': str(ROOT / meta['source']), '__package__': canonical.rpartition('.')[0]}
            exec(Loader(canonical).get_code(canonical), namespace)
        else:
            ensure_group(meta['group'])
            if meta['cli']:
                return _PUBLISHED[canonical][meta['cli']]()
    finally:
        sys.argv = previous

def component_main(group=None):
    install()
    defaults = {'module1': 'module1.predict_rta', 'module2': 'smartport_m2.handling_model', 'module3': 'module3.run_paired_gate', 'module4': 'module4.api'}
    parser = argparse.ArgumentParser(description='Consolidated application; source lives in four files per module.')
    parser.add_argument('--component', default=defaults.get(group))
    parser.add_argument('--list', action='store_true')
    args, extra = parser.parse_known_args()
    if args.list:
        for name, meta in mapping()['components'].items():
            if not meta.get('archived') and (group is None or meta['group'].startswith(group + '.')):
                print(name, '->', meta['group'])
        return
    if not args.component:
        parser.error('--component is required')
    return run_component(args.component, extra)
_compat = sys.modules[__name__]
if __name__ != '__main__':sys.modules['compatibility_runtime']=_compat
if __name__ != '__main__': install()

def _application_definitions():
    global adapters__Path, adapters__hashlib, adapters__json, adapters__research_gate_event, adapters__text, adapters__utc, api__BaseHTTPRequestHandler, api__Config, api__Handler, api__Path, api__Store, api__ThreadingHTTPServer, api__argparse, api__cli, api__json, api__optimize, api__parse_qs, api__server, api__sqlite3, api__unquote, api__urlparse, api__uuid, audit_closed_loop__Path, audit_closed_loop__argparse, audit_closed_loop__audit, audit_closed_loop__audit_case, audit_closed_loop__cli, audit_closed_loop__digest, audit_closed_loop__json, audit_closed_loop__near, audit_closed_loop__overlap, audit_closed_loop__sqlite3, audit_closed_loop__utc, audit_demo__Path, audit_demo__argparse, audit_demo__audit, audit_demo__cli, audit_demo__json, audit_demo__overlap, audit_demo__utc, audit_replay__Path, audit_replay__argparse, audit_replay__audit, audit_replay__check_schedule, audit_replay__cli, audit_replay__digest, audit_replay__json, audit_replay__overlap, audit_replay__sqlite3, audit_replay__timedelta, audit_replay__utc, benchmark_history__DATABASE, benchmark_history__Path, benchmark_history__ROOT, benchmark_history__closing, benchmark_history__comparison_rows, benchmark_history__connect, benchmark_history__datetime, benchmark_history__delete, benchmark_history__entries, benchmark_history__json, benchmark_history__render, benchmark_history__save, benchmark_history__sqlite3, benchmark_history__st, benchmark_history__timezone, closed_loop__ClosedLoop, closed_loop__Config, closed_loop__LoopConfig, closed_loop__Path, closed_loop__asdict, closed_loop__dataclass, closed_loop__heapq, closed_loop__json, closed_loop__number, closed_loop__optimize, closed_loop__replace, closed_loop__sqlite3, closed_loop__timedelta, closed_loop__utc, closed_loop__validate, closed_loop_v2__ClosedLoop, closed_loop_v2__ImprovedClosedLoop, closed_loop_v2__asdict, closed_loop_v2__json, closed_loop_v2__optimize, closed_loop_v2__timedelta, closed_loop_v2__utc, command_center__A, command_center__C, command_center__G, command_center__LABELS, command_center__M, command_center__Path, command_center__STATUSES, command_center__benchmark_dialog, command_center__box, command_center__case_choices, command_center__comparison_rows, command_center__crane_svg, command_center__esc, command_center__events_through, command_center__format_metric, command_center__frame_times, command_center__gate_panel, command_center__go, command_center__heading, command_center__html, command_center__json, command_center__render, command_center__run_benchmark, command_center__run_timed_benchmark, command_center__ship_svg, command_center__st, command_center__state_at, command_center__time, command_center__utc, command_center__water_panel, command_center__yard_panel, dashboard_benchmark__ClosedLoop, dashboard_benchmark__Config, dashboard_benchmark__ImprovedClosedLoop, dashboard_benchmark__LoopConfig, dashboard_benchmark__Path, dashboard_benchmark__comparison_rows, dashboard_benchmark__digest, dashboard_benchmark__fields, dashboard_benchmark__json, dashboard_benchmark__read_json, dashboard_benchmark__run_benchmark, dashboard_benchmark__run_timed_benchmark, dashboard_benchmark__time, dashboard_benchmark__uuid, dashboard_data__Path, dashboard_data__closing, dashboard_data__events_through, dashboard_data__json, dashboard_data__sqlite3, dashboard_data__state_at, dashboard_data__utc, dashboard_view__LABELS, dashboard_view__Path, dashboard_view__STATUSES, dashboard_view__case_choices, dashboard_view__closing, dashboard_view__completed_rows, dashboard_view__datetime, dashboard_view__experiments, dashboard_view__frame_times, dashboard_view__gate_rows, dashboard_view__json, dashboard_view__read_json, dashboard_view__sqlite3, dashboard_view__timeline_rows, dashboard_view__utc, dashboard_view__vessel_rows, demo__Config, demo__Path, demo__ROOT, demo__Store, demo__argparse, demo__cli, demo__datetime, demo__hashlib, demo__json, demo__optimize, demo__run, demo__sys, demo__timedelta, demo__timezone, demo__uuid, gate_inspection__Image, gate_inspection__LABELS, gate_inspection__Path, gate_inspection__ROOT, gate_inspection__datetime, gate_inspection__hashlib, gate_inspection__json, gate_inspection__render_review, gate_inspection__render_saved, gate_inspection__render_summary, gate_inspection__run_inspection, gate_inspection__show_crop, gate_inspection__st, gate_inspection__subprocess, gate_inspection__sys, gate_inspection__timezone, gate_recognition_view__Path, gate_recognition_view__ROOT, gate_recognition_view__datetime, gate_recognition_view__json, gate_recognition_view__render, gate_recognition_view__st, gate_recognition_view__subprocess, gate_recognition_view__sys, gate_recognition_view__timezone, gate_recognition_view__uuid4, handling_bridge__MODULE2, handling_bridge__Path, handling_bridge__ROOT, handling_bridge__digest, handling_bridge__hashlib, handling_bridge__json, handling_bridge__synthetic_handling_events, handling_bridge__sys, handling_bridge__train_predictor, ingest__Path, ingest__Store, ingest__argparse, ingest__cli, ingest__json, ingest__main, ingest__research_gate_event, optimizer__Config, optimizer__asdict, optimizer__calendars, optimizer__dataclass, optimizer__decode, optimizer__field, optimizer__math, optimizer__number, optimizer__optimize, optimizer__overlap, optimizer__random, optimizer__timedelta, optimizer__utc, optimizer__validate, optimizer_v2__Config, optimizer_v2__asdict, optimizer_v2__calendars, optimizer_v2__decode, optimizer_v2__number, optimizer_v2__optimize, optimizer_v2__overlap, optimizer_v2__random, optimizer_v2__timedelta, optimizer_v2__utc, optimizer_v2__validate, run_closed_loop__ARRIVALS, run_closed_loop__ClosedLoop, run_closed_loop__Config, run_closed_loop__LoopConfig, run_closed_loop__MODELS, run_closed_loop__MODULE2, run_closed_loop__Path, run_closed_loop__REPLAY, run_closed_loop__ROOT, run_closed_loop__argparse, run_closed_loop__asdict, run_closed_loop__cli, run_closed_loop__csv, run_closed_loop__datetime, run_closed_loop__digest, run_closed_loop__json, run_closed_loop__prepare_inputs, run_closed_loop__run, run_closed_loop__shutil, run_closed_loop__sqlite3, run_closed_loop__sys, run_closed_loop__timedelta, run_closed_loop__timezone, run_closed_loop__utc, run_closed_loop__version, run_closed_loop__write, run_revised_replay__ClosedLoop, run_revised_replay__Config, run_revised_replay__ImprovedClosedLoop, run_revised_replay__LoopConfig, run_revised_replay__Path, run_revised_replay__ROOT, run_revised_replay__audit, run_revised_replay__cli, run_revised_replay__digest, run_revised_replay__json, run_revised_replay__run, run_revised_replay__shutil, run_revised_replay__write, store__Path, store__Store, store__csv, store__datetime, store__hashlib, store__json, store__math, store__number, store__sqlite3, store__text, store__timedelta, store__timezone, store__utc
    import csv as store__csv
    import hashlib as store__hashlib
    import json as store__json
    import math as store__math
    from pathlib import Path as store__Path
    import sqlite3 as store__sqlite3
    from datetime import datetime as store__datetime, timezone as store__timezone, timedelta as store__timedelta

    def store__utc(value):
        value = store__datetime.fromisoformat(str(value).replace('Z', '+00:00'))
        if value.tzinfo is None:
            raise ValueError('Timezone-aware timestamp required')
        return value.astimezone(store__timezone.utc)

    def store__number(value, positive=False):
        if isinstance(value, bool):
            raise ValueError('Boolean is not a numeric measurement')
        result = float(value)
        if not store__math.isfinite(result) or result < 0 or (positive and result == 0):
            raise ValueError('Invalid numeric value')
        return result

    def store__text(value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError('Nonempty identifier required')
        return value

    class store__Store:

        def __init__(self, path):
            store__Path(path).parent.mkdir(parents=True, exist_ok=True)
            self.db = store__sqlite3.connect(path)
            self.db.row_factory = store__sqlite3.Row
            self.db.execute('PRAGMA foreign_keys=ON')
            self.db.executescript('\n        CREATE TABLE IF NOT EXISTS source_events(\n          module TEXT NOT NULL,event_id TEXT NOT NULL,observed_utc TEXT NOT NULL,\n          received_utc TEXT NOT NULL,payload_json TEXT NOT NULL,payload_sha256 TEXT NOT NULL,\n          PRIMARY KEY(module,event_id));\n        CREATE TABLE IF NOT EXISTS vessels(vessel_id TEXT PRIMARY KEY,mmsi TEXT);\n        CREATE TABLE IF NOT EXISTS voyages(voyage_id TEXT PRIMARY KEY,\n          vessel_id TEXT NOT NULL REFERENCES vessels(vessel_id));\n        CREATE TABLE IF NOT EXISTS vessel_predictions(\n          event_id TEXT PRIMARY KEY,voyage_id TEXT REFERENCES voyages(voyage_id),\n          model TEXT NOT NULL,observed_utc TEXT NOT NULL,eta_utc TEXT NOT NULL,rta_min REAL NOT NULL,\n          evidence_status TEXT NOT NULL);\n        CREATE TABLE IF NOT EXISTS handling_predictions(\n          event_id TEXT PRIMARY KEY,voyage_id TEXT REFERENCES voyages(voyage_id),\n          observed_utc TEXT NOT NULL,model TEXT NOT NULL,handling_json TEXT NOT NULL,\n          demurrage_rate REAL NOT NULL,compatible_berths_json TEXT NOT NULL,evidence_status TEXT NOT NULL);\n        CREATE TABLE IF NOT EXISTS containers(container_id TEXT PRIMARY KEY,\n          voyage_id TEXT NOT NULL REFERENCES voyages(voyage_id),manifest_status TEXT NOT NULL);\n        CREATE TABLE IF NOT EXISTS gate_events(\n          event_id TEXT PRIMARY KEY,container_id TEXT REFERENCES containers(container_id),\n          observed_utc TEXT NOT NULL,decision TEXT NOT NULL,payload_json TEXT NOT NULL);\n        CREATE TABLE IF NOT EXISTS optimization_runs(\n          run_id TEXT PRIMARY KEY,as_of_utc TEXT NOT NULL,input_sha256 TEXT NOT NULL,\n          snapshot_json TEXT NOT NULL,result_json TEXT NOT NULL);\n        CREATE TABLE IF NOT EXISTS berth_assignments(\n          run_id TEXT REFERENCES optimization_runs(run_id),voyage_id TEXT REFERENCES voyages(voyage_id),\n          berth_id INTEGER NOT NULL,start_utc TEXT NOT NULL,end_utc TEXT NOT NULL,\n          crane_ids_json TEXT NOT NULL,PRIMARY KEY(run_id,voyage_id));\n        ')

        def close(self):
            self.db.close()

        def _source(self, module, event_id, observed, payload):
            canonical = store__json.dumps(payload, sort_keys=True, allow_nan=False, separators=(',', ':'))
            digest = store__hashlib.sha256(canonical.encode()).hexdigest()
            existing = self.db.execute('SELECT payload_sha256 FROM source_events WHERE module=? AND event_id=?', (module, event_id)).fetchone()
            if existing:
                if existing[0] != digest:
                    raise ValueError('Conflicting reuse of source event ID')
                return False
            self.db.execute('INSERT INTO source_events VALUES(?,?,?,?,?,?)', (module, event_id, store__utc(observed).isoformat(), store__datetime.now(store__timezone.utc).isoformat(), canonical, digest))
            return True

        def _voyage(self, payload):
            vessel = store__text(payload['vessel_id'])
            voyage = store__text(payload['voyage_id'])
            mmsi = payload.get('mmsi')
            if mmsi is not None and (not isinstance(mmsi, str) or len(mmsi) != 9 or (not mmsi.isdigit())):
                raise ValueError('MMSI must be a nine-digit string')
            existing = self.db.execute('SELECT vessel_id FROM voyages WHERE voyage_id=?', (voyage,)).fetchone()
            if existing and existing[0] != vessel:
                raise ValueError('Voyage belongs to another vessel')
            row = self.db.execute('SELECT mmsi FROM vessels WHERE vessel_id=?', (vessel,)).fetchone()
            if row and row[0] and mmsi and (row[0] != mmsi):
                raise ValueError('Conflicting vessel MMSI')
            self.db.execute('INSERT OR IGNORE INTO vessels VALUES(?,?)', (vessel, mmsi))
            self.db.execute('INSERT OR IGNORE INTO voyages VALUES(?,?)', (voyage, vessel))

        def prediction(self, p):
            observed = store__utc(p['observed_utc'])
            eta = store__utc(p['eta_utc'])
            rta = store__number(p['rta_min'])
            if abs((eta - observed).total_seconds() - rta * 60) > 1:
                raise ValueError('RTA/ETA timestamp mismatch')
            for key in ['event_id', 'model', 'evidence_status']:
                store__text(p[key])
            with self.db:
                if not self._source('module1', p['event_id'], observed, p):
                    return False
                self._voyage(p)
                self.db.execute('INSERT INTO vessel_predictions VALUES(?,?,?,?,?,?,?)', (p['event_id'], p['voyage_id'], p['model'], observed.isoformat(), eta.isoformat(), rta, p['evidence_status']))
            return True

        def handling(self, p):
            observed = store__utc(p['observed_utc'])
            durations = {str(int(k)): store__number(v, True) for k, v in p['handling_h_by_cranes'].items()}
            if set(durations) != {'2', '3', '4'}:
                raise ValueError('Expected handling estimates for 2, 3 and 4 cranes')
            rate = store__number(p['demurrage_usd_per_h'])
            berths = p['compatible_berths']
            if not isinstance(berths, list) or not berths or any((type(b) != int or b < 1 for b in berths)):
                raise ValueError('Invalid berth compatibility')
            for key in ['event_id', 'model', 'evidence_status']:
                store__text(p[key])
            with self.db:
                if not self._source('module2', p['event_id'], observed, p):
                    return False
                self._voyage(p)
                self.db.execute('INSERT INTO handling_predictions VALUES(?,?,?,?,?,?,?,?)', (p['event_id'], p['voyage_id'], observed.isoformat(), p['model'], store__json.dumps(durations), rate, store__json.dumps(berths), p['evidence_status']))
            return True

        def manifest(self, container_id, voyage_id, status):
            store__text(container_id)
            store__text(voyage_id)
            if status not in {'synthetic', 'unverified', 'verified_external'}:
                raise ValueError('Unknown manifest evidence status')
            with self.db:
                existing = self.db.execute('SELECT voyage_id,manifest_status FROM containers WHERE container_id=?', (container_id,)).fetchone()
                if existing and tuple(existing) != (voyage_id, status):
                    raise ValueError('Conflicting container/voyage mapping')
                self.db.execute('INSERT OR IGNORE INTO containers VALUES(?,?,?)', (container_id, voyage_id, status))

        def gate(self, p):
            event = store__text(p['gate_event_id'])
            stamp = store__utc(p['gate_event_timestamp_utc'])
            decision = store__text(p['decision'])
            container = p.get('container_id')
            if decision not in {'manual_review_required', 'rejected', 'verified_external', 'synthetic_authorized'}:
                raise ValueError('Unknown gate decision')
            if decision == 'verified_external' and (not (container and p.get('manifest_authority_verified') is True and (p.get('physical_association_verified') is True))):
                raise ValueError('External verification needs trusted manifest and physical association')
            with self.db:
                if not self._source('module3', event, stamp, p):
                    return False
                if container and (not self.db.execute('SELECT 1 FROM containers WHERE container_id=?', (container,)).fetchone()):
                    raise ValueError('Confirmed container requires an explicit manifest mapping')
                if decision == 'synthetic_authorized':
                    row = self.db.execute('SELECT manifest_status FROM containers WHERE container_id=?', (container,)).fetchone()
                    if not row or row[0] != 'synthetic' or p.get('evidence_status') != 'synthetic':
                        raise ValueError('Synthetic gate fixture requires synthetic manifest')
                self.db.execute('INSERT INTO gate_events VALUES(?,?,?,?,?)', (event, container, stamp.isoformat(), decision, store__json.dumps(p)))
            return True

        def snapshot(self, as_of, model='iTransformer', max_age_min=30, handling_max_age_h=24):
            now = store__utc(as_of)
            max_age_min = store__number(max_age_min)
            handling_max_age_h = store__number(handling_max_age_h)
            cutoff = (now - store__timedelta(minutes=max_age_min)).isoformat()
            now_s = now.isoformat()
            jobs = []
            alerts = []
            voyages = self.db.execute('SELECT v.* FROM voyages v WHERE\n            EXISTS(SELECT 1 FROM vessel_predictions p WHERE p.voyage_id=v.voyage_id AND p.observed_utc<=?) OR\n            EXISTS(SELECT 1 FROM handling_predictions h WHERE h.voyage_id=v.voyage_id AND h.observed_utc<=?) OR\n            EXISTS(SELECT 1 FROM containers c JOIN gate_events g ON g.container_id=c.container_id\n                   WHERE c.voyage_id=v.voyage_id AND g.observed_utc<=?)\n            ORDER BY v.voyage_id', (now_s, now_s, now_s)).fetchall()
            for voyage in voyages:
                v = voyage['voyage_id']
                pred = self.db.execute('SELECT * FROM vessel_predictions WHERE voyage_id=? AND model=? AND observed_utc<=? ORDER BY observed_utc DESC,event_id DESC LIMIT 1', (v, model, now_s)).fetchone()
                handle = self.db.execute('SELECT * FROM handling_predictions WHERE voyage_id=? AND observed_utc<=? ORDER BY observed_utc DESC,event_id DESC LIMIT 1', (v, now_s)).fetchone()
                if not pred or pred['observed_utc'] < cutoff:
                    alerts.append(dict(voyage_id=v, reason='missing_or_stale_arrival_prediction'))
                    continue
                if not handle or store__utc(handle['observed_utc']) < now - store__timedelta(hours=handling_max_age_h):
                    alerts.append(dict(voyage_id=v, reason='missing_or_stale_handling_prediction'))
                    continue
                jobs.append(dict(voyage_id=v, vessel_id=voyage['vessel_id'], arrival_utc=pred['eta_utc'], handling_h_by_cranes=store__json.loads(handle['handling_json']), demurrage_usd_per_h=handle['demurrage_rate'], compatible_berths=store__json.loads(handle['compatible_berths_json']), prediction_event_id=pred['event_id'], handling_event_id=handle['event_id'], evidence_status=[pred['evidence_status'], handle['evidence_status']]))
            gates = []
            latest_gates = {}
            for g in self.db.execute('SELECT g.*,c.voyage_id FROM gate_events g LEFT JOIN containers c ON c.container_id=g.container_id WHERE g.observed_utc<=? ORDER BY g.observed_utc,g.event_id', (now_s,)):
                latest_gates[g['container_id'] or 'unlinked:' + g['event_id']] = g
            for g in latest_gates.values():
                p = store__json.loads(g['payload_json'])
                if store__utc(g['observed_utc']) < now - store__timedelta(minutes=max_age_min):
                    alerts.append(dict(gate_event_id=g['event_id'], reason='stale_gate_event'))
                    continue
                if g['decision'] in {'synthetic_authorized', 'verified_external'} and g['voyage_id']:
                    gates.append(dict(event_id=g['event_id'], voyage_id=g['voyage_id'], requested_utc=g['observed_utc'], evidence_status=p.get('evidence_status', 'external_verification')))
                else:
                    alerts.append(dict(gate_event_id=g['event_id'], reason='gate_requires_review_or_rejected'))
            return dict(as_of_utc=now_s, jobs=jobs, gate_demands=gates, alerts=alerts, prediction_model=model, freshness_minutes=max_age_min, handling_freshness_hours=handling_max_age_h, actual_arrival_labels_used=False, automatic_gate_clearance=False)

        def save_run(self, run_id, snapshot, result):
            payload = store__json.dumps(snapshot, sort_keys=True, allow_nan=False)
            with self.db:
                self.db.execute('INSERT INTO optimization_runs VALUES(?,?,?,?,?)', (run_id, snapshot['as_of_utc'], store__hashlib.sha256(payload.encode()).hexdigest(), payload, store__json.dumps(result, allow_nan=False)))
                if result['status'] == 'feasible_research_recommendation':
                    for r in result['recommended']['schedule']:
                        self.db.execute('INSERT INTO berth_assignments VALUES(?,?,?,?,?,?)', (run_id, r['voyage_id'], r['berth_id'], r['start_utc'], r['end_utc'], store__json.dumps(r['crane_ids'])))

        def import_module1_csv(self, path):
            digest = store__hashlib.sha256(_compat.read_bytes(store__Path(path))).hexdigest()
            inserted = 0
            with store__Path(path).open(newline='', encoding='utf-8-sig') as f:
                for r in store__csv.DictReader(f):
                    event = f'{r['model']}:{r['event_id']}:{r['observation_utc']}'
                    inserted += self.prediction(dict(event_id=event, voyage_id='AIS:' + r['event_id'], vessel_id='MMSI:' + r['MMSI'], mmsi=r['MMSI'], observed_utc=r['observation_utc'], eta_utc=r['predicted_ETA_utc'], rta_min=r['predicted_RTA_min'], model=r['model'], evidence_status=r['research_status'], source_sha256=digest, source_path=str(store__Path(path).resolve())))
            return inserted
    _compat.publish('module4.store', globals())
    import hashlib as adapters__hashlib
    import json as adapters__json
    from pathlib import Path as adapters__Path
    from module4.store import utc as adapters__utc, text as adapters__text

    def adapters__research_gate_event(path, event_utc, gate_id):
        path = adapters__Path(path)
        stamp = adapters__utc(event_utc).isoformat()
        adapters__text(gate_id)
        raw = _compat.read_bytes(path)
        record = adapters__json.loads(raw)
        if record.get('status') != 'complete' or record.get('annotations_used') is not False:
            raise ValueError('Require complete image-only research OCR output')
        if record.get('container_id') is not None or record.get('automatic_clearance') is not False:
            raise ValueError('Research adapter never accepts an identity/clearance claim')
        suggestions = record['unconfirmed_suggestions']
        if not isinstance(suggestions, list) or any((not isinstance(c, str) for c in suggestions)):
            raise ValueError('Invalid OCR suggestion list')
        digest = adapters__hashlib.sha256(raw).hexdigest()
        event_id = adapters__hashlib.sha256(adapters__json.dumps([digest, stamp, gate_id]).encode()).hexdigest()
        return dict(schema_version=1, module='gate_verification', gate_event_id='research-' + event_id, gate_event_timestamp_utc=stamp, timestamp_source='operator_supplied_replay_time', gate_id=gate_id, container_id=None, container_id_candidates=suggestions, unconfirmed_suggestions=suggestions, decision='manual_review_required', gate_clearance='not_evaluated', manifest_authorization='not_checked', confidence_calibrated=False, automatic_clearance=False, evidence_status='TRUDI_research_inference', source_ocr_path=str(path.resolve()), source_ocr_sha256=digest, image_sha256=record['image_sha256'])
    _compat.publish('module4.adapters', globals())
    from dataclasses import dataclass as optimizer__dataclass, field as optimizer__field, asdict as optimizer__asdict
    from datetime import timedelta as optimizer__timedelta
    import math as optimizer__math
    import random as optimizer__random
    from module4.store import utc as optimizer__utc, number as optimizer__number

    @optimizer__dataclass
    class optimizer__Config:
        berths: int = 2
        cranes: int = 6
        gate_lanes: int = 2
        gate_service_h: float = 0.25
        max_wait_h: float = 48.0
        weights: dict = optimizer__field(default_factory=lambda: dict(wait=1.0, demurrage=1.0, idle=0.1, gate=1.0))
        population: int = 32
        generations: int = 40
        seed: int = 42
        occupied_berths: dict = optimizer__field(default_factory=dict)
        occupied_cranes: dict = optimizer__field(default_factory=dict)

    def optimizer__overlap(a, b, c, d):
        return a < d - 1e-09 and c < b - 1e-09

    def optimizer__calendars(config, kind, count, now):
        result = {i: [] for i in range(1, count + 1)}
        for key, intervals in getattr(config, kind).items():
            key = int(key)
            if key not in result:
                raise ValueError('Unknown occupied resource')
            for start, end in intervals:
                start = (optimizer__utc(start) - now).total_seconds() / 3600
                end = (optimizer__utc(end) - now).total_seconds() / 3600
                if end <= start:
                    raise ValueError('Invalid occupied interval')
                if end > 0:
                    interval = (max(0.0, start), end)
                    if any((optimizer__overlap(*interval, *other) for other in result[key])):
                        raise ValueError('Occupied intervals overlap on one resource')
                    result[key].append(interval)
        return result

    def optimizer__validate(snapshot, config):
        if any((type(x) != int or x < 1 for x in [config.berths, config.cranes, config.gate_lanes])):
            raise ValueError('Invalid resource count')
        if config.population < 4 or config.generations < 1:
            raise ValueError('Invalid GA budget')
        optimizer__number(config.gate_service_h, True)
        optimizer__number(config.max_wait_h)
        if set(config.weights) != {'wait', 'demurrage', 'idle', 'gate'}:
            raise ValueError('Unknown objective weight')
        if not any((optimizer__number(v) > 0 for v in config.weights.values())):
            raise ValueError('At least one objective weight must be positive')
        ids = [j['voyage_id'] for j in snapshot['jobs']]
        if len(ids) != len(set(ids)):
            raise ValueError('Duplicate voyage in scheduling snapshot')
        for j in snapshot['jobs']:
            optimizer__utc(j['arrival_utc'])
            optimizer__number(j['demurrage_usd_per_h'])
            if not j['compatible_berths'] or any((type(b) != int or not 1 <= b <= config.berths for b in j['compatible_berths'])):
                raise ValueError('Incompatible or unknown berth')
            for key, duration in j['handling_h_by_cranes'].items():
                if str(int(key)) != str(key) or not 1 <= int(key) <= config.cranes:
                    raise ValueError('Invalid crane choice')
                optimizer__number(duration, True)
            if not j['handling_h_by_cranes']:
                raise ValueError('No handling estimates')

    def optimizer__decode(snapshot, order, allocations, config):
        now = optimizer__utc(snapshot['as_of_utc'])
        jobs = snapshot['jobs']
        berth = optimizer__calendars(config, 'occupied_berths', config.berths, now)
        cranes = optimizer__calendars(config, 'occupied_cranes', config.cranes, now)
        schedule = []
        for i in order:
            job = jobs[i]
            k = allocations[i]
            duration = optimizer__number(job['handling_h_by_cranes'][str(k)], True)
            arrival = (optimizer__utc(job['arrival_utc']) - now).total_seconds() / 3600
            ready = max(0.0, arrival)
            starts = {ready}
            starts.update((end for intervals in list(berth.values()) + list(cranes.values()) for _, end in intervals if end >= ready))
            placed = None
            for start in sorted(starts):
                end = start + duration
                free_cranes = [c for c, intervals in cranes.items() if not any((optimizer__overlap(start, end, a, b) for a, b in intervals))]
                if len(free_cranes) < k:
                    continue
                free_berths = [b for b in sorted(job['compatible_berths']) if not any((optimizer__overlap(start, end, a, z) for a, z in berth[b]))]
                if free_berths:
                    placed = (start, end, free_berths[0], free_cranes[:k])
                    break
            if placed is None:
                raise RuntimeError('Finite calendar should always have a future feasible slot')
            start, end, b, cs = placed
            berth[b].append((start, end))
            for c in cs:
                cranes[c].append((start, end))
            schedule.append(dict(voyage_id=job['voyage_id'], vessel_id=job['vessel_id'], berth_id=b, crane_ids=cs, start_utc=(now + optimizer__timedelta(hours=start)).isoformat(), end_utc=(now + optimizer__timedelta(hours=end)).isoformat(), arrival_h=arrival, start_h=start, end_h=end, waiting_h=start - arrival, handling_h=duration, demurrage_usd=(start - arrival) * job['demurrage_usd_per_h']))
        horizon = max((r['end_h'] for r in schedule), default=0.0)
        busy = sum((len(r['crane_ids']) * r['handling_h'] for r in schedule))
        unavailable = sum((max(0.0, min(horizon, b) - max(0.0, a)) for intervals in optimizer__calendars(config, 'occupied_cranes', config.cranes, now).values() for a, b in intervals))
        capacity = max(0.0, horizon * config.cranes - unavailable)
        by_voyage = {r['voyage_id']: r for r in schedule}
        gate_rows = []
        lanes = [0.0] * config.gate_lanes
        blocked = []
        demands = []
        for g in snapshot.get('gate_demands', []):
            if g['voyage_id'] not in by_voyage:
                blocked.append(dict(event_id=g['event_id'], reason='no_fresh_schedulable_voyage'))
                continue
            requested = (optimizer__utc(g['requested_utc']) - now).total_seconds() / 3600
            cargo_ready = by_voyage[g['voyage_id']]['end_h']
            demands.append((max(0.0, requested, cargo_ready), g['event_id'], requested, g))
        for ready, _, requested, g in sorted(demands, key=lambda r: r[:2]):
            lane = min(range(len(lanes)), key=lambda i: lanes[i])
            start = max(ready, lanes[lane])
            end = start + config.gate_service_h
            lanes[lane] = end
            gate_rows.append(dict(event_id=g['event_id'], voyage_id=g['voyage_id'], lane_id=lane + 1, requested_h=requested, start_h=start, end_h=end, waiting_h=start - requested, evidence_status=g['evidence_status'], recommendation_only=True))
        metrics = dict(mean_vessel_wait_h=sum((r['waiting_h'] for r in schedule)) / max(1, len(schedule)), maximum_vessel_wait_h=max((r['waiting_h'] for r in schedule), default=0.0), demurrage_usd=sum((r['demurrage_usd'] for r in schedule)), crane_busy_h=busy, crane_idle_h=max(0.0, capacity - busy), crane_utilization=busy / capacity if capacity else 0.0, mean_gate_wait_h=sum((r['waiting_h'] for r in gate_rows)) / max(1, len(gate_rows)), mean_turnaround_h=sum((r['end_h'] - r['arrival_h'] for r in schedule)) / max(1, len(schedule)), makespan_h=horizon)
        violations = [dict(voyage_id=r['voyage_id'], excess_wait_h=r['waiting_h'] - config.max_wait_h) for r in schedule if r['waiting_h'] > config.max_wait_h + 1e-09]
        w = config.weights
        fitness = w['wait'] * metrics['mean_vessel_wait_h'] + w['demurrage'] * metrics['demurrage_usd'] / 1000 + w['idle'] * metrics['crane_idle_h'] / config.cranes + w['gate'] * metrics['mean_gate_wait_h']
        fitness += 1000000.0 * (len(violations) + sum((v['excess_wait_h'] for v in violations)))
        return dict(schedule=schedule, gate_schedule=gate_rows, blocked_gate_demands=blocked, metrics=metrics, wait_limit_violations=violations, fitness=fitness, feasible=not violations)

    def optimizer__optimize(snapshot, config=None):
        config = config or optimizer__Config()
        optimizer__validate(snapshot, config)
        jobs = snapshot['jobs']
        n = len(jobs)
        if not n:
            return dict(status='no_schedulable_voyages', alerts=snapshot.get('alerts', []), automatic_gate_clearance=False)
        choices = [sorted((int(k) for k in j['handling_h_by_cranes'])) for j in jobs]
        fifo = tuple(sorted(range(n), key=lambda i: (optimizer__utc(jobs[i]['arrival_utc']), jobs[i]['voyage_id'])))
        equal = tuple((min(c, key=lambda k: abs(k - 3)) for c in choices))
        seed = (fifo, equal)
        rng = optimizer__random.Random(config.seed)
        population = [seed]
        while len(population) < config.population:
            order = list(range(n))
            rng.shuffle(order)
            population.append((tuple(order), tuple((rng.choice(c) for c in choices))))
        cache = {}

        def score(chromosome):
            if chromosome not in cache:
                cache[chromosome] = optimizer__decode(snapshot, *chromosome, config)
            return cache[chromosome]['fitness']
        for _ in range(config.generations):
            population.sort(key=score)
            next_population = population[:2]
            while len(next_population) < config.population:
                a = min(rng.sample(population, 3), key=score)
                b = min(rng.sample(population, 3), key=score)
                cut = rng.randrange(n + 1)
                order = list(a[0][:cut]) + [i for i in b[0] if i not in a[0][:cut]]
                alloc = [rng.choice((a[1][i], b[1][i])) for i in range(n)]
                if n > 1 and rng.random() < 0.4:
                    x, y = rng.sample(range(n), 2)
                    order[x], order[y] = (order[y], order[x])
                if rng.random() < 0.4:
                    i = rng.randrange(n)
                    alloc[i] = rng.choice(choices[i])
                next_population.append((tuple(order), tuple(alloc)))
            population = next_population
        best = min(population, key=score)
        recommended = cache[best]
        baseline = cache[seed]
        return dict(status='feasible_research_recommendation' if recommended['feasible'] else 'infeasible_wait_limit', recommended=recommended, fifo_baseline=baseline, config=optimizer__asdict(config), evaluated_candidates=len(cache), predicted_metric_difference_vs_fifo={k: recommended['metrics'][k] - baseline['metrics'][k] for k in baseline['metrics']}, alerts=snapshot.get('alerts', []), automatic_gate_clearance=False, real_port_efficiency_validated=False, objective_units='wait/gate hours; demurrage per $1000; idle crane-hours divided by crane count', starvation_scope='Maximum predicted wait checked on finite snapshot only; no infinite-stream guarantee', baseline_note='FIFO/equal allocation is included in GA population; fitness improvement is expected by construction')
    _compat.publish('module4.optimizer', globals())
    import argparse as api__argparse
    from http.server import BaseHTTPRequestHandler as api__BaseHTTPRequestHandler, ThreadingHTTPServer as api__ThreadingHTTPServer
    import json as api__json
    from pathlib import Path as api__Path
    import sqlite3 as api__sqlite3
    from urllib.parse import urlparse as api__urlparse, parse_qs as api__parse_qs, unquote as api__unquote
    import uuid as api__uuid
    from module4.store import Store as api__Store
    from module4.optimizer import Config as api__Config, optimize as api__optimize

    class api__Handler(api__BaseHTTPRequestHandler):

        def log_message(self, *args):
            pass

        def reply(self, status, payload):
            body = api__json.dumps(payload, allow_nan=False).encode()
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            parsed = api__urlparse(self.path)
            store = api__Store(self.server.database)
            try:
                if parsed.path == '/health':
                    return self.reply(200, dict(status='ok', mode='local_research_prototype'))
                if parsed.path == '/v1/state':
                    args = api__parse_qs(parsed.query)
                    return self.reply(200, store.snapshot(args['as_of_utc'][0], model=args.get('model', ['iTransformer'])[0]))
                if parsed.path == '/v1/runs':
                    limit = int(api__parse_qs(parsed.query).get('limit', ['20'])[0])
                    if not 1 <= limit <= 200:
                        raise ValueError('Limit must be between 1 and 200')
                    rows = store.db.execute('SELECT * FROM optimization_runs ORDER BY as_of_utc DESC,run_id LIMIT ?', (limit,)).fetchall()
                    summaries = []
                    for row in rows:
                        snapshot = api__json.loads(row['snapshot_json'])
                        result = api__json.loads(row['result_json'])
                        summaries.append(dict(run_id=row['run_id'], as_of_utc=row['as_of_utc'], prediction_model=snapshot['prediction_model'], voyages=len(snapshot['jobs']), status=result['status'], recommended_metrics=result.get('recommended', {}).get('metrics'), fifo_metrics=result.get('fifo_baseline', {}).get('metrics')))
                    return self.reply(200, dict(runs=summaries))
                if parsed.path.startswith('/v1/runs/'):
                    row = store.db.execute('SELECT * FROM optimization_runs WHERE run_id=?', (api__unquote(parsed.path.split('/')[-1]),)).fetchone()
                    return self.reply(200, dict(row)) if row else self.reply(404, dict(error='Unknown run'))
                self.reply(404, dict(error='Unknown endpoint'))
            except (ValueError, KeyError, TypeError) as error:
                self.reply(400, dict(error=str(error)))
            finally:
                store.close()

        def do_POST(self):
            store = api__Store(self.server.database)
            try:
                length = int(self.headers.get('Content-Length', '0'))
                if not 0 < length <= 1024 * 1024:
                    raise ValueError('JSON body must be between 1 byte and 1 MiB')
                payload = api__json.loads(self.rfile.read(length), parse_constant=lambda x: (_ for _ in ()).throw(ValueError('Nonfinite JSON constant')))
                if not isinstance(payload, dict):
                    raise ValueError('Expected JSON object')
                path = api__urlparse(self.path).path
                methods = {'/v1/ingest/module1': store.prediction, '/v1/ingest/module2': store.handling, '/v1/ingest/module3': store.gate}
                if path in methods:
                    return self.reply(200, dict(inserted=methods[path](payload)))
                if path == '/v1/manifest':
                    store.manifest(payload['container_id'], payload['voyage_id'], payload['manifest_status'])
                    return self.reply(200, dict(status='stored_explicit_mapping'))
                if path == '/v1/optimize':
                    snapshot = store.snapshot(payload['as_of_utc'], model=payload.get('model', 'iTransformer'), max_age_min=payload.get('max_age_min', 30), handling_max_age_h=payload.get('handling_max_age_h', 24))
                    result = api__optimize(snapshot, api__Config(**payload.get('config', {})))
                    run_id = str(api__uuid.uuid4())
                    store.save_run(run_id, snapshot, result)
                    return self.reply(200, dict(run_id=run_id, result=result))
                self.reply(404, dict(error='Unknown endpoint'))
            except api__sqlite3.IntegrityError as error:
                self.reply(409, dict(error=str(error)))
            except (ValueError, KeyError, TypeError) as error:
                self.reply(400, dict(error=str(error)))
            finally:
                store.close()

    def api__server(database, port=8764):
        with_store = api__Store(database)
        with_store.close()
        instance = api__ThreadingHTTPServer(('127.0.0.1', port), api__Handler)
        instance.database = api__Path(database)
        return instance

    def api__cli():
        api__parser = api__argparse.ArgumentParser()
        api__parser.add_argument('--db', type=api__Path, default=api__Path(str(_root / 'module4\\api.py')).parent / 'outputs/local/port.db')
        api__parser.add_argument('--port', type=int, default=8764)
        api__args = api__parser.parse_args()
        api__app = api__server(api__args.db, api__args.port)
        print(f'Local Module 4 API: http://127.0.0.1:{api__app.server_port}', flush=True)
        try:
            api__app.serve_forever()
        finally:
            api__app.server_close()
    _compat.publish('module4.api', globals())
    import hashlib as handling_bridge__hashlib
    import json as handling_bridge__json
    from pathlib import Path as handling_bridge__Path
    import sys as handling_bridge__sys
    handling_bridge__ROOT = handling_bridge__Path(str(_root / 'module4\\handling_bridge.py')).resolve().parents[1]
    handling_bridge__MODULE2 = handling_bridge__ROOT / 'datasets/mod2/module2/module2'

    def handling_bridge__digest(path):
        return handling_bridge__hashlib.sha256(_compat.read_bytes(handling_bridge__Path(path))).hexdigest()

    def handling_bridge__train_predictor(out):
        """Use precisely the documented original Module 2 training partition."""
        handling_bridge__sys.path.insert(0, str(handling_bridge__MODULE2)) if str(handling_bridge__MODULE2) not in handling_bridge__sys.path else None
        import joblib
        import pandas as pd
        from sklearn.model_selection import train_test_split
        from smartport_m2.handling_model import HandlingTimeModel
        from smartport_m2.generate_workload import TARGET, FEATURES
        path = handling_bridge__MODULE2 / 'outputs/data/vessel_calls_synthetic.csv'
        if not path.exists():
            path = handling_bridge__MODULE2 / 'data/vessel_calls_synthetic.csv'
        frame = pd.read_csv(path)
        train, _ = train_test_split(frame.index, test_size=0.3, random_state=42)
        model = HandlingTimeModel().fit(frame.loc[train], frame.loc[train, TARGET])
        out = handling_bridge__Path(out)
        out.mkdir(parents=True, exist_ok=True)
        target = out / 'handling_model.joblib'
        joblib.dump(model, target)
        provenance = dict(training_source=str(path.resolve()), training_source_sha256=handling_bridge__digest(path), training_rows=len(train), total_source_rows=len(frame), training_split_seed=42, backend=model.backend, features=FEATURES, model_path=str(target.resolve()), model_sha256=handling_bridge__digest(target), evidence_status='synthetic_training', held_out_training_rows_used=False)
        (out / 'handling_model_provenance.json').write_text(handling_bridge__json.dumps(provenance, indent=2), encoding='utf-8')
        return (model, provenance)

    def handling_bridge__synthetic_handling_events(arrival_records, model, seed=2026111901):
        """Assign generated work, NOT observed cargo, to explicit historical call IDs.

        No workload, demurrage, compatibility or container identity is inferred from
        the real MMSI. Original train/development/test labels do not enter this step.
        """
        import numpy as np
        from smartport_m2.generate_workload import generate_scenario
        from module4.store import utc
        calls = {}
        for record in arrival_records:
            key = record['event_id']
            if key not in calls or utc(record['observation_utc']) < utc(calls[key]['observation_utc']):
                calls[key] = record
        keys = sorted(calls)
        if not keys:
            return ([], [])
        generated = generate_scenario(len(keys), 1.0, np.random.default_rng(seed))
        predictions = {str(k): model.predict_for_cranes(generated, k) for k in (2, 3, 4)}
        events = []
        mappings = []
        for index, key in enumerate(keys):
            source = calls[key]
            row = generated.iloc[index]
            identity = dict(voyage_id='AIS:' + key, vessel_id='MMSI:' + source['MMSI'], mmsi=source['MMSI'])
            durations = {k: float(values[index]) for k, values in predictions.items()}
            evidence = 'synthetic_workload_assigned_to_AIS_call_for_what_if_simulation'
            events.append(identity | dict(event_id='whatif-handling:' + key, observed_utc=source['observation_utc'], model=model.backend, evidence_status=evidence, handling_h_by_cranes=durations, demurrage_usd_per_h=float(row['demurrage_rate']), compatible_berths=[1, 2], assignment_seed=seed))
            mappings.append(identity | dict(workload_id=f'WHATIF-{index:04d}', evidence_status=evidence, vessel_class_assumption=str(row['vessel_class']), n_containers_assumption=int(row['n_containers']), avg_weight_t_assumption=float(row['avg_weight_t']), reefer_share_assumption=float(row['reefer_share']), share_40ft_assumption=float(row['share_40ft']), demurrage_usd_per_h_assumption=float(row['demurrage_rate']), handling_h_by_cranes=durations, observed_utc=source['observation_utc'], monotonic_in_cranes=durations['2'] >= durations['3'] >= durations['4'], actual_cargo_manifest_available=False))
        return (events, mappings)
    _compat.publish('module4.handling_bridge', globals())
    import argparse as audit_closed_loop__argparse
    import json as audit_closed_loop__json
    from pathlib import Path as audit_closed_loop__Path
    import sqlite3 as audit_closed_loop__sqlite3
    from module4.handling_bridge import digest as audit_closed_loop__digest
    from module4.optimizer import overlap as audit_closed_loop__overlap
    from module4.store import utc as audit_closed_loop__utc

    def audit_closed_loop__near(a, b):
        assert abs(a - b) < 1e-07, (a, b)

    def audit_closed_loop__audit_case(folder, public, world):
        result = audit_closed_loop__json.loads(_compat.read_text(folder / 'result.json'))
        config = result['config']
        assert result['status'].startswith('complete')
        arrivals = world['world_arrivals']
        durations = world['world_handling']
        services = result['services']
        by_id = {r['voyage_id']: r for r in services}
        assert len(services) == len(arrivals) == len(by_id) and set(by_id) == set(arrivals)
        for i, row in enumerate(services):
            start = audit_closed_loop__utc(row['start_utc'])
            end = audit_closed_loop__utc(row['actual_completion_utc'])
            arrival = audit_closed_loop__utc(arrivals[row['voyage_id']])
            assert start >= arrival and end > start
            assert len(row['crane_ids']) == len(set(row['crane_ids']))
            assert all((1 <= c <= config['cranes'] for c in row['crane_ids']))
            audit_closed_loop__near((end - start).total_seconds() / 3600, durations[row['voyage_id']][str(len(row['crane_ids']))])
            estimates = [h for h in public['handling'] if h['voyage_id'] == row['voyage_id'] and audit_closed_loop__utc(h['observed_utc']) <= start]
            estimate = max(estimates, key=lambda h: audit_closed_loop__utc(h['observed_utc']))
            assert row['berth_id'] in estimate['compatible_berths']
            audit_closed_loop__near(row['predicted_handling_h'], estimate['handling_h_by_cranes'][str(len(row['crane_ids']))])
            for other in services[i + 1:]:
                if start < audit_closed_loop__utc(other['actual_completion_utc']) and audit_closed_loop__utc(other['start_utc']) < end:
                    assert row['berth_id'] != other['berth_id']
                    assert not set(row['crane_ids']) & set(other['crane_ids'])
        frames = 0
        plans = 0
        overrun_frames = 0
        db = audit_closed_loop__sqlite3.connect(folder / 'simulation.db')
        try:
            for clock_s, state_s in db.execute('SELECT clock_utc,state_json FROM public_states ORDER BY seq'):
                clock = audit_closed_loop__utc(clock_s)
                state = audit_closed_loop__json.loads(state_s)
                frames += 1
                active = [r for r in services if audit_closed_loop__utc(r['start_utc']) <= clock < audit_closed_loop__utc(r['actual_completion_utc'])]
                assert state['occupied_berths'] == sorted((r['berth_id'] for r in active))
                assert state['occupied_cranes'] == sorted((c for r in active for c in r['crane_ids']))
                for ship in state['ships']:
                    voyage = ship['voyage_id']
                    actual = audit_closed_loop__utc(arrivals[voyage])
                    availability = [audit_closed_loop__utc(f['observed_utc']) for f in public['forecasts'] if f['voyage_id'] == voyage]
                    availability += [audit_closed_loop__utc(h['observed_utc']) for h in public['handling'] if h['voyage_id'] == voyage]
                    assert clock >= min([actual] + availability)
                    if clock < actual:
                        assert ship['actual_arrival_utc'] is None and ship['status'] == 'approaching'
                    else:
                        assert audit_closed_loop__utc(ship['actual_arrival_utc']) == actual
                    if ship.get('actual_completion_utc'):
                        assert audit_closed_loop__utc(ship['actual_completion_utc']) <= clock
                    if ship['status'] == 'in_service':
                        row = by_id[voyage]
                        assert audit_closed_loop__utc(row['start_utc']) <= clock < audit_closed_loop__utc(row['actual_completion_utc'])
                        assert ship['actual_completion_utc'] is None
                        if audit_closed_loop__utc(row['predicted_completion_utc']) < clock:
                            overrun_frames += 1
                    forecast = ship.get('forecast')
                    if forecast:
                        assert audit_closed_loop__utc(forecast['observed_utc']) <= clock
                assert state['automatic_gate_clearance'] is False and state['dashboard_framework'] == 'Streamlit'
            for clock_s, snapshot_s, config_s in db.execute('SELECT clock_utc,snapshot_json,config_json FROM planning_runs ORDER BY seq'):
                clock = audit_closed_loop__utc(clock_s)
                snapshot = audit_closed_loop__json.loads(snapshot_s)
                planned_config = audit_closed_loop__json.loads(config_s)
                plans += 1
                assert snapshot['actual_future_handling_used'] is False
                for job in snapshot['jobs']:
                    voyage = job['voyage_id']
                    actual = audit_closed_loop__utc(arrivals[voyage])
                    if actual <= clock:
                        assert audit_closed_loop__utc(job['arrival_utc']) == actual
                    else:
                        known = [f for f in public['forecasts'] if f['voyage_id'] == voyage and audit_closed_loop__utc(f['observed_utc']) <= clock]
                        latest = max(known, key=lambda f: audit_closed_loop__utc(f['observed_utc']))
                        assert audit_closed_loop__utc(job['arrival_utc']) == audit_closed_loop__utc(latest['eta_utc'])
                    estimates = [h for h in public['handling'] if h['voyage_id'] == voyage and audit_closed_loop__utc(h['observed_utc']) <= clock]
                    assert job['handling_h_by_cranes'] == max(estimates, key=lambda h: audit_closed_loop__utc(h['observed_utc']))['handling_h_by_cranes']
                for resource_kind, field in [('occupied_berths', 'berth_id'), ('occupied_cranes', 'crane_ids')]:
                    for resource, intervals in planned_config[resource_kind].items():
                        for lo, hi in intervals:
                            assert audit_closed_loop__utc(lo) == clock and audit_closed_loop__utc(hi) > clock
                            owner = [r for r in services if audit_closed_loop__utc(r['start_utc']) < clock < audit_closed_loop__utc(r['actual_completion_utc']) and (int(resource) == r[field] if field == 'berth_id' else int(resource) in r[field])]
                            assert len(owner) == 1
                            expected = audit_closed_loop__utc(owner[0]['predicted_completion_utc'])
                            if expected <= clock:
                                from datetime import timedelta
                                expected = clock + timedelta(minutes=result['loop_config']['overrun_recheck_minutes'])
                            assert audit_closed_loop__utc(hi) == expected
            for payload_s, in db.execute("SELECT payload_json FROM event_log WHERE kind='service_started'"):
                assert audit_closed_loop__json.loads(payload_s)['actual_completion_utc'] is None
        finally:
            db.close()
        gates = result['gate_services']
        for i, g in enumerate(gates):
            start = audit_closed_loop__utc(g['start_utc'])
            end = audit_closed_loop__utc(g['end_utc'])
            assert end >= start
            assert audit_closed_loop__utc(by_id[g['voyage_id']]['actual_completion_utc']) <= start
            available = [u for u in public['gate_updates'] if u['request_id'] == g['request_id'] and audit_closed_loop__utc(u['observed_utc']) <= start]
            latest = max(available, key=lambda u: audit_closed_loop__utc(u['observed_utc']))
            assert latest['decision'] in {'synthetic_authorized', 'verified_external'}
            assert not latest.get('authorization_expires_utc') or audit_closed_loop__utc(latest['authorization_expires_utc']) > start
            for other in gates[i + 1:]:
                if g['lane_id'] == other['lane_id']:
                    assert not (start < audit_closed_loop__utc(other['end_utc']) and audit_closed_loop__utc(other['start_utc']) < end)
        metrics = result['metrics']
        waits = [(audit_closed_loop__utc(r['start_utc']) - audit_closed_loop__utc(arrivals[r['voyage_id']])).total_seconds() / 3600 for r in services]
        audit_closed_loop__near(metrics['mean_vessel_wait_h_started'], sum(waits) / len(waits))
        audit_closed_loop__near(metrics['demurrage_usd_started'], sum((w * r['demurrage_usd_per_h'] for w, r in zip(waits, services))))
        assert 0 <= metrics['crane_utilization'] <= 1 + 1e-09
        assert metrics['vessels_completed'] == len(arrivals)
        assert result['world_duration_reads_after_dispatch'] == len(services)
        assert result['actual_future_handling_used_by_planner'] is False
        assert result['automatic_gate_clearance'] is False
        return dict(status='passed', vessels_verified=len(services), public_frames_verified=frames, planning_snapshots_verified=plans, overrun_resource_frames_verified=overrun_frames, gate_service_intervals_verified=len(gates), resource_conflicts_found=0, actual_arrival_required=True, future_completion_hidden=True, carried_resources_verified=True)

    def audit_closed_loop__audit(folder):
        folder = audit_closed_loop__Path(folder)
        protocol = audit_closed_loop__json.loads(_compat.read_text(folder / 'protocol.json'))
        for name, expected in protocol['source_hashes'].items():
            assert audit_closed_loop__digest(folder / 'frozen_sources' / name) == expected
        for name, expected in protocol['input_hashes'].items():
            assert audit_closed_loop__digest(folder / name) == expected
        checks = {}
        for name, scenario, _, model in protocol['cases']:
            public = audit_closed_loop__json.loads(_compat.read_text(folder / 'inputs' / scenario / 'public_inputs.json'))
            world = audit_closed_loop__json.loads(_compat.read_text(folder / 'inputs' / scenario / 'private_world.json'))
            if scenario == 'historical':
                public['forecasts'] = public['forecasts'][model]
            checks[name] = audit_closed_loop__audit_case(folder / 'cases' / name, public, world)
        result = dict(status='passed', cases=checks, closed_loop_execution_verified=True, dashboard_framework='Streamlit', real_port_efficiency_validated=False, automatic_gate_clearance=False, auditor_sha256=audit_closed_loop__digest(audit_closed_loop__Path(str(_root / 'module4\\audit_closed_loop.py'))))
        (folder / 'integrity_audit.json').write_text(audit_closed_loop__json.dumps(result, indent=2), encoding='utf-8')
        print(audit_closed_loop__json.dumps(result, indent=2))
        return result

    def audit_closed_loop__cli():
        audit_closed_loop__parser = audit_closed_loop__argparse.ArgumentParser()
        audit_closed_loop__parser.add_argument('folder', type=audit_closed_loop__Path)
        audit_closed_loop__audit(audit_closed_loop__parser.parse_args().folder)
    _compat.publish('module4.audit_closed_loop', globals())
    import argparse as audit_demo__argparse
    import json as audit_demo__json
    from pathlib import Path as audit_demo__Path
    from module4.store import utc as audit_demo__utc
    from module4.optimizer import overlap as audit_demo__overlap

    def audit_demo__audit(folder):
        folder = audit_demo__Path(folder)
        document = audit_demo__json.loads(_compat.read_text(folder / 'demo_result.json'))
        snapshot = audit_demo__json.loads(_compat.read_text(folder / 'snapshot.json'))
        result = document['result']
        config = result['config']
        jobs = {j['voyage_id']: j for j in snapshot['jobs']}
        now = audit_demo__utc(snapshot['as_of_utc'])
        for policy in ['recommended', 'fifo_baseline']:
            rows = result[policy]['schedule']
            assert len(rows) == len(jobs)
            assert {r['voyage_id'] for r in rows} == set(jobs)
            for i, a in enumerate(rows):
                job = jobs[a['voyage_id']]
                start = audit_demo__utc(a['start_utc'])
                end = audit_demo__utc(a['end_utc'])
                assert start >= now and start >= audit_demo__utc(job['arrival_utc']) and (end > start)
                assert a['berth_id'] in job['compatible_berths']
                assert len(a['crane_ids']) == len(set(a['crane_ids']))
                assert all((type(c) == int and 1 <= c <= config['cranes'] for c in a['crane_ids']))
                expected = job['handling_h_by_cranes'][str(len(a['crane_ids']))]
                assert abs((end - start).total_seconds() / 3600 - expected) < 1e-08
                for b in rows[i + 1:]:
                    if audit_demo__overlap(a['start_h'], a['end_h'], b['start_h'], b['end_h']):
                        assert a['berth_id'] != b['berth_id']
                        assert not set(a['crane_ids']) & set(b['crane_ids'])
            by_id = {r['voyage_id']: r for r in rows}
            gates = result[policy]['gate_schedule']
            for i, g in enumerate(gates):
                assert g['start_h'] >= by_id[g['voyage_id']]['end_h']
                assert g['start_h'] >= g['requested_h']
                for other in gates[i + 1:]:
                    if g['lane_id'] == other['lane_id']:
                        assert not audit_demo__overlap(g['start_h'], g['end_h'], other['start_h'], other['end_h'])
        assert result['automatic_gate_clearance'] is False
        audit_result = dict(status='passed', voyages=len(jobs), policies_checked=2, shared_crane_ids_verified=True, berth_compatibility_verified=True, gate_cargo_readiness_verified=True, evidence_status='synthetic_integration_only', real_port_efficiency_validated=False)
        (folder / 'integrity_audit.json').write_text(audit_demo__json.dumps(audit_result, indent=2))
        print(audit_demo__json.dumps(audit_result, indent=2))
        return audit_result

    def audit_demo__cli():
        audit_demo__parser = audit_demo__argparse.ArgumentParser()
        audit_demo__parser.add_argument('folder', type=audit_demo__Path)
        audit_demo__audit(audit_demo__parser.parse_args().folder)
    _compat.publish('module4.audit_demo', globals())
    import argparse as audit_replay__argparse
    from datetime import timedelta as audit_replay__timedelta
    import json as audit_replay__json
    from pathlib import Path as audit_replay__Path
    import sqlite3 as audit_replay__sqlite3
    from module4.handling_bridge import digest as audit_replay__digest
    from module4.store import utc as audit_replay__utc
    from module4.optimizer import overlap as audit_replay__overlap

    def audit_replay__check_schedule(snapshot, result):
        now = audit_replay__utc(snapshot['as_of_utc'])
        jobs = {j['voyage_id']: j for j in snapshot['jobs']}
        if not jobs:
            assert result['status'] == 'no_schedulable_voyages'
            return 0
        config = result['config']
        for policy in ['recommended', 'fifo_baseline']:
            rows = result[policy]['schedule']
            assert len(rows) == len(jobs) and {r['voyage_id'] for r in rows} == set(jobs)
            for index, row in enumerate(rows):
                job = jobs[row['voyage_id']]
                start = audit_replay__utc(row['start_utc'])
                end = audit_replay__utc(row['end_utc'])
                assert start >= now and start >= audit_replay__utc(job['arrival_utc']) and (end > start)
                assert row['berth_id'] in job['compatible_berths']
                assert abs(row['start_h'] - (start - now).total_seconds() / 3600) < 1e-08
                assert abs(row['end_h'] - (end - now).total_seconds() / 3600) < 1e-08
                cranes = row['crane_ids']
                assert len(cranes) == len(set(cranes))
                assert all((type(c) == int and 1 <= c <= config['cranes'] for c in cranes))
                assert abs((end - start).total_seconds() / 3600 - job['handling_h_by_cranes'][str(len(cranes))]) < 1e-08
                for other in rows[index + 1:]:
                    if audit_replay__overlap(row['start_h'], row['end_h'], other['start_h'], other['end_h']):
                        assert row['berth_id'] != other['berth_id']
                        assert not set(cranes) & set(other['crane_ids'])
            if result[policy]['feasible']:
                assert all((r['waiting_h'] <= config['max_wait_h'] + 1e-08 for r in rows))
        assert result['recommended']['fitness'] <= result['fifo_baseline']['fitness'] + 1e-08
        assert result['automatic_gate_clearance'] is False
        return len(jobs)

    def audit_replay__audit(folder):
        folder = audit_replay__Path(folder)
        protocol = audit_replay__json.loads(_compat.read_text(folder / 'protocol.json'))
        assert audit_replay__digest(folder / 'frozen_inputs/arrival_predictions.csv') == protocol['source_sha256']
        assert audit_replay__digest(folder / 'frozen_inputs/gate_verification.json') == protocol['gate_source_sha256']
        for name, expected in protocol['code_sha256'].items():
            archived = folder / 'frozen_sources' / name
            assert audit_replay__digest(archived if archived.exists() else audit_replay__Path(str(_root / 'module4\\audit_replay.py')).parent / name) == expected
        provenance = audit_replay__json.loads(_compat.read_text(folder / 'handling_model_provenance.json'))
        assert audit_replay__digest(folder / 'handling_model.joblib') == provenance['model_sha256']
        assert provenance['held_out_training_rows_used'] is False
        workload = audit_replay__json.loads(_compat.read_text(folder / 'workload_assignments.json'))
        assert len({r['voyage_id'] for r in workload}) == len(workload)
        assert all((r['actual_cargo_manifest_available'] is False for r in workload))
        db = audit_replay__sqlite3.connect(folder / 'port.db')
        db.row_factory = audit_replay__sqlite3.Row
        rows = db.execute('SELECT * FROM optimization_runs').fetchall()
        job_checks = 0
        feasible = 0
        for record in rows:
            snapshot = audit_replay__json.loads(record['snapshot_json'])
            result = audit_replay__json.loads(record['result_json'])
            now = audit_replay__utc(snapshot['as_of_utc'])
            import hashlib
            assert hashlib.sha256(record['snapshot_json'].encode()).hexdigest() == record['input_sha256']
            for job in snapshot['jobs']:
                pred = db.execute('SELECT * FROM vessel_predictions WHERE event_id=?', (job['prediction_event_id'],)).fetchone()
                handle = db.execute('SELECT * FROM handling_predictions WHERE event_id=?', (job['handling_event_id'],)).fetchone()
                assert pred['voyage_id'] == handle['voyage_id'] == job['voyage_id']
                assert pred['model'] == snapshot['prediction_model']
                assert now - audit_replay__timedelta(minutes=snapshot['freshness_minutes']) <= audit_replay__utc(pred['observed_utc']) <= now
                assert now - audit_replay__timedelta(hours=snapshot['handling_freshness_hours']) <= audit_replay__utc(handle['observed_utc']) <= now
                latest = db.execute('SELECT event_id FROM vessel_predictions WHERE voyage_id=? AND model=? AND observed_utc<=? ORDER BY observed_utc DESC,event_id DESC LIMIT 1', (job['voyage_id'], snapshot['prediction_model'], now.isoformat())).fetchone()[0]
                assert pred['event_id'] == latest
            for alert in snapshot['alerts']:
                voyage = alert.get('voyage_id')
                if voyage is None:
                    continue
                available = db.execute('SELECT\n                (SELECT COUNT(*) FROM vessel_predictions WHERE voyage_id=? AND observed_utc<=?) +\n                (SELECT COUNT(*) FROM handling_predictions WHERE voyage_id=? AND observed_utc<=?) +\n                (SELECT COUNT(*) FROM containers c JOIN gate_events g ON g.container_id=c.container_id\n                 WHERE c.voyage_id=? AND g.observed_utc<=?)', (voyage, now.isoformat(), voyage, now.isoformat(), voyage, now.isoformat())).fetchone()[0]
                assert available > 0, 'Future voyage identity leaked through snapshot alerts'
            job_checks += audit_replay__check_schedule(snapshot, result)
            assigned = db.execute('SELECT COUNT(*) FROM berth_assignments WHERE run_id=?', (record['run_id'],)).fetchone()[0]
            if result['status'] == 'feasible_research_recommendation':
                feasible += 1
                assert assigned == len(snapshot['jobs'])
            else:
                assert assigned == 0
        for event in db.execute("SELECT payload_json FROM source_events WHERE module='module1'"):
            assert 'actual_geofence_RTA_min' not in audit_replay__json.loads(event[0])
        db.close()
        summary = audit_replay__json.loads(_compat.read_text(folder / 'summary.json'))
        assert len(rows) == summary['planning_runs']
        result = dict(status='passed', planning_runs_verified=len(rows), feasible_runs_verified=feasible, scheduled_job_checks=job_checks, source_and_model_hashes_verified=True, future_data_excluded=True, future_voyage_identity_excluded=True, freshness_verified=True, actual_arrival_labels_not_optimizer_inputs=True, synthetic_workload_assignments_explicit=True, resource_conflicts_found=0, closed_loop_execution=False, real_port_efficiency_validated=False, auditor_sha256=audit_replay__digest(audit_replay__Path(str(_root / 'module4\\audit_replay.py'))))
        (folder / 'integrity_audit.json').write_text(audit_replay__json.dumps(result, indent=2), encoding='utf-8')
        print(audit_replay__json.dumps(result, indent=2))
        return result

    def audit_replay__cli():
        audit_replay__parser = audit_replay__argparse.ArgumentParser()
        audit_replay__parser.add_argument('folder', type=audit_replay__Path)
        audit_replay__audit(audit_replay__parser.parse_args().folder)
    _compat.publish('module4.audit_replay', globals())
    from dataclasses import dataclass as closed_loop__dataclass, replace as closed_loop__replace, asdict as closed_loop__asdict
    from datetime import timedelta as closed_loop__timedelta
    import heapq as closed_loop__heapq
    import json as closed_loop__json
    from pathlib import Path as closed_loop__Path
    import sqlite3 as closed_loop__sqlite3
    from module4.store import utc as closed_loop__utc, number as closed_loop__number
    from module4.optimizer import Config as closed_loop__Config, optimize as closed_loop__optimize, validate as closed_loop__validate

    @closed_loop__dataclass
    class closed_loop__LoopConfig:
        replan_minutes: float = 60.0
        forecast_max_age_minutes: float = 30.0
        overrun_recheck_minutes: float = 15.0
        maximum_simulation_hours: float = 720.0

    class closed_loop__ClosedLoop:

        def __init__(self, forecasts, handling, world_arrivals, world_handling, gate_updates=(), policy='ga', config=None, loop=None, out=None, progress=None):
            if policy not in {'ga', 'fifo'}:
                raise ValueError('Unknown execution policy')
            self.policy = policy
            self.config = config or closed_loop__Config(population=12, generations=12)
            self.progress = progress
            self.loop = loop or closed_loop__LoopConfig()
            for key, value in closed_loop__asdict(self.loop).items():
                closed_loop__number(value, positive=key != 'forecast_max_age_minutes')
            if self.config.occupied_berths or self.config.occupied_cranes:
                raise ValueError('Execution starts with an empty terminal; occupancy is maintained by committed services')
            closed_loop__validate(dict(jobs=[]), self.config)
            self._world_arrivals = {str(k): closed_loop__utc(v) for k, v in world_arrivals.items()}
            self._world_handling = {str(k): {str(c): closed_loop__number(h, True) for c, h in values.items()} for k, values in world_handling.items()}
            if not self._world_arrivals or set(self._world_arrivals) != set(self._world_handling):
                raise ValueError('World calls/durations mismatch')
            self.ships = {}
            self.gates = {}
            self.services = {}
            self.gate_services = []
            self.events = []
            self.frames = []
            self.plans = []
            self._queue = []
            self._sequence = 0
            self._plan_wakeups = set()
            self._handling_ready = set()
            self._finished = set()
            self._seen_gate_events = set()
            self._world_duration_reads = 0
            for voyage, stamp in self._world_arrivals.items():
                self._push(stamp, 'arrival', dict(voyage_id=voyage))
            for record in forecasts:
                if record['voyage_id'] not in self._world_arrivals:
                    raise ValueError('Unknown forecast call')
                stamp = closed_loop__utc(record['observed_utc'])
                eta = closed_loop__utc(record['eta_utc'])
                if eta < stamp:
                    raise ValueError('Negative forecast RTA')
                self._push(stamp, 'forecast', dict(record))
            for record in handling:
                if record['voyage_id'] not in self._world_arrivals:
                    raise ValueError('Unknown handling call')
                closed_loop__validate(dict(jobs=[dict(record, arrival_utc=record['observed_utc'])]), self.config)
                if set(record['handling_h_by_cranes']) != set(self._world_handling[record['voyage_id']]):
                    raise ValueError('Crane choices mismatch')
                self._push(closed_loop__utc(record['observed_utc']), 'handling', dict(record))
            for record in gate_updates:
                self._validate_gate(record)
                self._push(closed_loop__utc(record['observed_utc']), 'gate_update', dict(record))
            self.start = self._queue[0][0]
            self.now = self.start
            self.deadline = self.start + closed_loop__timedelta(hours=self.loop.maximum_simulation_hours)
            self._push(self.start, 'tick', {})
            self.out = closed_loop__Path(out) if out else None
            self.db = None
            if self.out:
                if self.out.exists():
                    raise FileExistsError('Preserving prior execution run')
                self.out.mkdir(parents=True)
                self.db = closed_loop__sqlite3.connect(self.out / 'simulation.db')
                self.db.executescript('\n              CREATE TABLE event_log(seq INTEGER PRIMARY KEY,clock_utc TEXT,kind TEXT,payload_json TEXT);\n              CREATE TABLE public_states(seq INTEGER PRIMARY KEY,clock_utc TEXT,state_json TEXT);\n              CREATE TABLE planning_runs(seq INTEGER PRIMARY KEY,clock_utc TEXT,reason TEXT,snapshot_json TEXT,config_json TEXT,result_json TEXT);\n            ')

        def _push(self, clock, kind, payload):
            self._sequence += 1
            closed_loop__heapq.heappush(self._queue, (clock, self._sequence, kind, payload))

        def _log(self, kind, payload):
            record = dict(seq=len(self.events) + 1, clock_utc=self.now.isoformat(), kind=kind, payload=payload)
            self.events.append(record)
            if self.db:
                self.db.execute('INSERT INTO event_log VALUES(?,?,?,?)', (record['seq'], record['clock_utc'], kind, closed_loop__json.dumps(payload, allow_nan=False)))

        def _ship(self, voyage, vessel_id=None):
            if voyage not in self.ships:
                self.ships[voyage] = dict(voyage_id=voyage, vessel_id=vessel_id or voyage, status='approaching', actual_arrival_utc=None, forecast=None, handling=None)
            ship = self.ships[voyage]
            if vessel_id:
                if ship['vessel_id'] not in {voyage, vessel_id}:
                    raise ValueError('Conflicting vessel mapping')
                ship['vessel_id'] = vessel_id
            return ship

        @staticmethod
        def _validate_gate(record):
            if not record.get('event_id') or not record.get('request_id'):
                raise ValueError('Gate event/request IDs required')
            if closed_loop__utc(record['requested_utc']) > closed_loop__utc(record['observed_utc']):
                raise ValueError('Request cannot follow its update')
            decision = record['decision']
            if decision not in {'manual_review_required', 'rejected', 'synthetic_authorized', 'verified_external'}:
                raise ValueError('Unknown gate decision')
            if decision == 'synthetic_authorized' and record.get('evidence_status') != 'synthetic':
                raise ValueError('Synthetic authorization requires synthetic evidence')
            if decision == 'verified_external' and (not (record.get('manifest_authority_verified') is True and record.get('physical_association_verified') is True)):
                raise ValueError('External authorization needs trusted authority and association')
            if decision in {'synthetic_authorized', 'verified_external'} and (not record.get('voyage_id')):
                raise ValueError('Authorized request needs explicit voyage mapping')
            if record.get('authorization_expires_utc'):
                closed_loop__utc(record['authorization_expires_utc'])

        def _gate_update(self, record):
            event_id = record['event_id']
            if event_id in self._seen_gate_events:
                raise ValueError('Duplicate gate source event ID')
            self._seen_gate_events.add(event_id)
            request = record['request_id']
            old = self.gates.get(request)
            if old:
                if closed_loop__utc(old['requested_utc']) != closed_loop__utc(record['requested_utc']):
                    raise ValueError('Original request timestamp is immutable')
                if old.get('voyage_id') and record.get('voyage_id') != old['voyage_id']:
                    raise ValueError('Conflicting gate voyage mapping')
                if old['status'] == 'simulated_served':
                    self._log('gate_update_after_service', dict(request_id=request, decision=record['decision']))
                    return
                expiry = record.get('authorization_expires_utc')
                still_authorized = record['decision'] in {'synthetic_authorized', 'verified_external'} and (not expiry or closed_loop__utc(expiry) > self.now)
                if old['status'] == 'in_service' and (not still_authorized):
                    self._cancel_gate(old, 'authorization_revoked')
            gate = old or dict(request_id=request, requested_utc=closed_loop__utc(record['requested_utc']).isoformat(), status='waiting_for_review')
            for key in ['voyage_id', 'decision', 'evidence_status', 'authorization_expires_utc']:
                gate[key] = record.get(key)
            gate['last_event_id'] = event_id
            gate['last_update_utc'] = self.now.isoformat()
            self.gates[request] = gate
            expiry = record.get('authorization_expires_utc')
            if expiry and closed_loop__utc(expiry) > self.now:
                self._push(closed_loop__utc(expiry), 'gate_expiry', dict(request_id=request, event_id=event_id))

        def _cancel_gate(self, gate, reason):
            for interval in reversed(self.gate_services):
                if interval['request_id'] == gate['request_id'] and interval['end_utc'] is None:
                    interval.update(end_utc=self.now.isoformat(), outcome='cancelled')
                    break
            gate.update(status='waiting_for_review', lane_id=None, predicted_completion_utc=None)
            self._log('gate_service_cancelled', dict(request_id=gate['request_id'], reason=reason))

        def _authorized(self, gate):
            expiry = gate.get('authorization_expires_utc')
            return gate.get('decision') in {'synthetic_authorized', 'verified_external'} and (not expiry or closed_loop__utc(expiry) > self.now)

        def _process(self, kind, payload):
            if kind == 'forecast':
                ship = self._ship(payload['voyage_id'], payload.get('vessel_id'))
                previous = ship['forecast']
                if previous is None or closed_loop__utc(payload['observed_utc']) >= closed_loop__utc(previous['observed_utc']):
                    ship['forecast'] = payload
            elif kind == 'handling':
                ship = self._ship(payload['voyage_id'], payload.get('vessel_id'))
                ship['handling'] = payload
            elif kind == 'arrival':
                ship = self._ship(payload['voyage_id'])
                if ship['actual_arrival_utc'] is not None:
                    raise ValueError('Repeated physical arrival')
                ship.update(actual_arrival_utc=self.now.isoformat(), status='waiting')
            elif kind == 'completion':
                voyage = payload['voyage_id']
                ship = self.ships[voyage]
                if ship['status'] != 'in_service':
                    raise RuntimeError('Completion without committed service')
                ship.update(status='completed', actual_completion_utc=self.now.isoformat())
                self.services[voyage]['actual_completion_utc'] = self.now.isoformat()
                self._finished.add(voyage)
            elif kind == 'gate_update':
                self._gate_update(payload)
            elif kind == 'gate_expiry':
                gate = self.gates[payload['request_id']]
                if gate['last_event_id'] == payload['event_id'] and gate['status'] != 'simulated_served':
                    if gate['status'] == 'in_service':
                        self._cancel_gate(gate, 'authorization_expired')
                    gate['decision'] = 'manual_review_required'
            elif kind == 'gate_finish':
                gate = self.gates[payload['request_id']]
                if gate['status'] == 'in_service' and gate['service_token'] == payload['service_token']:
                    gate.update(status='simulated_served', actual_completion_utc=self.now.isoformat())
                    for interval in reversed(self.gate_services):
                        if interval['request_id'] == gate['request_id'] and interval['end_utc'] is None:
                            interval.update(end_utc=self.now.isoformat(), outcome='simulated_served')
                            break
            elif kind == 'tick':
                next_tick = self.now + closed_loop__timedelta(minutes=self.loop.replan_minutes)
                if next_tick <= self.deadline:
                    self._push(next_tick, 'tick', {})
            elif kind == 'plan_wakeup':
                self._plan_wakeups.discard(self.now)
            self._log(kind, payload)

        def _resource_sets(self):
            active = [s for s in self.ships.values() if s['status'] == 'in_service']
            return ({s['berth_id'] for s in active}, {c for s in active for c in s['crane_ids']})

        def _estimate_free(self, ship):
            end = closed_loop__utc(ship['predicted_completion_utc'])
            return max(end, self.now + closed_loop__timedelta(minutes=self.loop.overrun_recheck_minutes)) if end <= self.now else end

        def _snapshot(self):
            jobs = []
            alerts = []
            for voyage, ship in sorted(self.ships.items()):
                if ship['status'] in {'in_service', 'completed'}:
                    continue
                handle = ship['handling']
                if not handle:
                    alerts.append(dict(voyage_id=voyage, reason='missing_handling_estimate'))
                    continue
                if ship['actual_arrival_utc'] is not None:
                    arrival = ship['actual_arrival_utc']
                else:
                    forecast = ship['forecast']
                    if not forecast or self.now - closed_loop__utc(forecast['observed_utc']) > closed_loop__timedelta(minutes=self.loop.forecast_max_age_minutes):
                        alerts.append(dict(voyage_id=voyage, reason='missing_or_stale_forecast'))
                        continue
                    arrival = forecast['eta_utc']
                jobs.append(dict(voyage_id=voyage, vessel_id=ship['vessel_id'], arrival_utc=arrival, handling_h_by_cranes=handle['handling_h_by_cranes'], compatible_berths=handle['compatible_berths'], demurrage_usd_per_h=handle['demurrage_usd_per_h']))
            job_ids = {j['voyage_id'] for j in jobs}
            gates = [dict(event_id=g['request_id'], voyage_id=g['voyage_id'], requested_utc=g['requested_utc'], evidence_status=g['evidence_status']) for g in self.gates.values() if self._authorized(g) and g.get('voyage_id') in job_ids and (g['status'] not in {'simulated_served', 'in_service'})]
            berths = {}
            cranes = {}
            for ship in self.ships.values():
                if ship['status'] != 'in_service':
                    continue
                interval = (self.now.isoformat(), self._estimate_free(ship).isoformat())
                berths.setdefault(ship['berth_id'], []).append(interval)
                for c in ship['crane_ids']:
                    cranes.setdefault(c, []).append(interval)
            return (dict(as_of_utc=self.now.isoformat(), jobs=jobs, gate_demands=gates, alerts=alerts, arrival_information='Forecast until physical arrival, then observed arrival', actual_future_handling_used=False), closed_loop__replace(self.config, occupied_berths=berths, occupied_cranes=cranes))

        def _start(self, voyage, berth, cranes, reason):
            ship = self.ships[voyage]
            if ship['status'] != 'waiting' or ship['actual_arrival_utc'] is None:
                raise RuntimeError('Cannot serve an unarrived vessel')
            busy_berths, busy_cranes = self._resource_sets()
            if berth in busy_berths or set(cranes) & busy_cranes:
                raise RuntimeError('Committed resource conflict')
            handle = ship['handling']
            k = len(cranes)
            predicted = closed_loop__number(handle['handling_h_by_cranes'][str(k)], True)
            if berth not in handle['compatible_berths']:
                raise RuntimeError('Incompatible dispatch')
            predicted_end = self.now + closed_loop__timedelta(hours=predicted)
            ship.update(status='in_service', berth_id=berth, crane_ids=list(cranes), start_utc=self.now.isoformat(), predicted_completion_utc=predicted_end.isoformat(), actual_completion_utc=None)
            self.services[voyage] = dict(voyage_id=voyage, vessel_id=ship['vessel_id'], actual_arrival_utc=ship['actual_arrival_utc'], start_utc=self.now.isoformat(), predicted_completion_utc=predicted_end.isoformat(), actual_completion_utc=None, berth_id=berth, crane_ids=list(cranes), predicted_handling_h=predicted, demurrage_usd_per_h=handle['demurrage_usd_per_h'], dispatch_reason=reason)
            self._log('service_started', dict(self.services[voyage]))
            duration = self._world_handling[voyage][str(k)]
            self._world_duration_reads += 1
            self._push(self.now + closed_loop__timedelta(hours=duration), 'completion', dict(voyage_id=voyage))

        def _fifo_dispatch(self, reason):
            while True:
                waiting = sorted((s for s in self.ships.values() if s['status'] == 'waiting' and s['handling']), key=lambda s: (closed_loop__utc(s['actual_arrival_utc']), s['voyage_id']))
                if not waiting:
                    return
                ship = waiting[0]
                handle = ship['handling']
                k = min(map(int, handle['handling_h_by_cranes']), key=lambda c: (abs(c - 3), c))
                busy_berths, busy_cranes = self._resource_sets()
                berths = [b for b in sorted(handle['compatible_berths']) if b not in busy_berths]
                cranes = [c for c in range(1, self.config.cranes + 1) if c not in busy_cranes]
                if not berths or len(cranes) < k:
                    return
                self._start(ship['voyage_id'], berths[0], cranes[:k], reason)

        def _plan(self, reason):
            if self.policy == 'fifo':
                self._fifo_dispatch('fifo_observed_arrival')
                return
            waiting = [s for s in self.ships.values() if s['status'] == 'waiting' and s['handling']]
            if any(((self.now - closed_loop__utc(s['actual_arrival_utc'])).total_seconds() / 3600 >= self.config.max_wait_h for s in waiting)):
                self._log('wait_cap_recovery', dict(reason='Observed waiting reached finite cap; drain FIFO without freezing execution'))
                self._fifo_dispatch('wait_cap_fifo_recovery')
                return
            busy_berths, busy_cranes = self._resource_sets()
            snapshot, config = self._snapshot()
            if not snapshot['jobs']:
                return
            minimum = min((int(k) for job in snapshot['jobs'] for k in job['handling_h_by_cranes']))
            if len(busy_berths) == self.config.berths or self.config.cranes - len(busy_cranes) < minimum:
                return
            result = closed_loop__optimize(snapshot, config)
            plan = dict(clock_utc=self.now.isoformat(), reason=reason, snapshot=snapshot, config=closed_loop__asdict(config), result=result)
            self.plans.append(plan)
            if self.db:
                self.db.execute('INSERT INTO planning_runs VALUES(?,?,?,?,?,?)', (len(self.plans), self.now.isoformat(), reason, closed_loop__json.dumps(snapshot), closed_loop__json.dumps(closed_loop__asdict(config)), closed_loop__json.dumps(result, allow_nan=False)))
            if result['status'] != 'feasible_research_recommendation':
                self._fifo_dispatch('infeasible_plan_fifo_recovery')
                return
            for row in result['recommended']['schedule']:
                start = closed_loop__utc(row['start_utc'])
                ship = self.ships[row['voyage_id']]
                if start <= self.now + closed_loop__timedelta(microseconds=5) and ship['status'] == 'waiting':
                    self._start(row['voyage_id'], row['berth_id'], row['crane_ids'], 'ga_current_feasible_dispatch')
                elif self.now < start <= self.deadline and start not in self._plan_wakeups:
                    self._plan_wakeups.add(start)
                    self._push(start, 'plan_wakeup', {})

        def _dispatch_gates(self):
            busy = {g['lane_id'] for g in self.gates.values() if g['status'] == 'in_service'}
            for gate in sorted(self.gates.values(), key=lambda g: (closed_loop__utc(g['requested_utc']), g['request_id'])):
                if gate['status'] in {'simulated_served', 'in_service'}:
                    continue
                if gate.get('decision') == 'rejected':
                    gate['status'] = 'rejected'
                    continue
                if not self._authorized(gate):
                    gate['status'] = 'waiting_for_review'
                    continue
                cargo = self.ships.get(gate.get('voyage_id'))
                if not cargo or cargo['status'] != 'completed':
                    gate['status'] = 'waiting_for_cargo'
                    continue
                free = [i for i in range(1, self.config.gate_lanes + 1) if i not in busy]
                if not free:
                    gate['status'] = 'waiting_for_lane'
                    continue
                lane = free[0]
                busy.add(lane)
                end = self.now + closed_loop__timedelta(hours=self.config.gate_service_h)
                token = len(self.gate_services) + 1
                gate.update(status='in_service', lane_id=lane, start_utc=self.now.isoformat(), predicted_completion_utc=end.isoformat(), service_token=token)
                self.gate_services.append(dict(request_id=gate['request_id'], voyage_id=gate['voyage_id'], requested_utc=gate['requested_utc'], lane_id=lane, start_utc=self.now.isoformat(), end_utc=None, outcome='in_service'))
                self._log('gate_service_started', dict(request_id=gate['request_id'], voyage_id=gate['voyage_id'], lane_id=lane, cargo_completion_utc=cargo['actual_completion_utc'], authorization=gate['decision'], simulation_only=True))
                self._push(end, 'gate_finish', dict(request_id=gate['request_id'], service_token=token))

        def _frame(self):
            ships = []
            for ship in self.ships.values():
                public = {k: v for k, v in ship.items() if k not in {'handling'}}
                if ship['status'] == 'in_service':
                    public['estimated_resource_release_utc'] = self._estimate_free(ship).isoformat()
                public['handling_estimate_available'] = ship['handling'] is not None
                ships.append(public)
            berths, cranes = self._resource_sets()
            frame = dict(schema_version=1, clock_utc=self.now.isoformat(), policy=self.policy, ships=ships, gate_requests=list(self.gates.values()), occupied_berths=sorted(berths), occupied_cranes=sorted(cranes), occupied_gate_lanes=sorted((g['lane_id'] for g in self.gates.values() if g['status'] == 'in_service')), automatic_gate_clearance=False, dashboard_framework='Streamlit')
            frame = closed_loop__json.loads(closed_loop__json.dumps(frame, allow_nan=False))
            self.frames.append(frame)
            if self.db:
                self.db.execute('INSERT INTO public_states VALUES(?,?,?)', (len(self.frames), self.now.isoformat(), closed_loop__json.dumps(frame)))
            if self.progress and len(self.frames) % 100 == 0:
                self.progress(dict(clock_utc=self.now.isoformat(), frames=len(self.frames), completed=len(self._finished)))

        def _done(self):
            if len(self._finished) != len(self._world_arrivals):
                return False
            meaningful = {'arrival', 'completion', 'handling', 'gate_update', 'gate_expiry', 'gate_finish'}
            return not any((kind in meaningful for _, _, kind, _ in self._queue))

        def run(self):
            order = {'completion': 0, 'gate_finish': 0, 'gate_expiry': 1, 'arrival': 2, 'handling': 3, 'forecast': 4, 'gate_update': 5, 'tick': 6, 'plan_wakeup': 7}
            try:
                while self._queue:
                    clock = self._queue[0][0]
                    if clock > self.deadline:
                        self.now = self.deadline
                        self._frame()
                        break
                    self.now = clock
                    batch = []
                    while self._queue and self._queue[0][0] == clock:
                        batch.append(closed_loop__heapq.heappop(self._queue))
                    for _, sequence, kind, payload in sorted(batch, key=lambda e: (order[e[2]], e[1])):
                        self._process(kind, payload)
                    trigger = any((kind != 'forecast' for _, _, kind, _ in batch))
                    if trigger:
                        self._plan('+'.join(sorted({kind for _, _, kind, _ in batch})))
                    self._dispatch_gates()
                    if trigger:
                        self._frame()
                    if self.db:
                        self.db.commit()
                    if self._done():
                        break
                result = self._result()
                if self.out:
                    (self.out / 'result.json').write_text(closed_loop__json.dumps(result, indent=2, allow_nan=False), encoding='utf-8')
                    (self.out / 'latest_state.json').write_text(closed_loop__json.dumps(self.frames[-1], indent=2), encoding='utf-8')
                return result
            finally:
                if self.db:
                    self.db.close()
                    self.db = None

        def _result(self):
            complete = len(self._finished) == len(self._world_arrivals)
            records = []
            waits = []
            turnaround = []
            demurrage = 0.0
            busy = 0.0
            violations = []
            for ship in self.ships.values():
                if ship['actual_arrival_utc'] is None:
                    continue
                start = closed_loop__utc(ship['start_utc']) if ship.get('start_utc') else self.now
                wait = (start - closed_loop__utc(ship['actual_arrival_utc'])).total_seconds() / 3600
                if wait > self.config.max_wait_h + 1e-08:
                    violations.append(dict(voyage_id=ship['voyage_id'], wait_h=wait, started=bool(ship.get('start_utc'))))
            for record in self.services.values():
                row = dict(record)
                start = closed_loop__utc(row['start_utc'])
                end = closed_loop__utc(row['actual_completion_utc']) if row['actual_completion_utc'] else self.now
                row['waiting_h'] = (start - closed_loop__utc(row['actual_arrival_utc'])).total_seconds() / 3600
                row['executed_handling_h'] = (end - start).total_seconds() / 3600
                waits.append(row['waiting_h'])
                busy += row['executed_handling_h'] * len(row['crane_ids'])
                demurrage += row['waiting_h'] * row['demurrage_usd_per_h']
                if row['actual_completion_utc']:
                    turnaround.append((end - closed_loop__utc(row['actual_arrival_utc'])).total_seconds() / 3600)
                records.append(row)
            arrivals = [closed_loop__utc(s['actual_arrival_utc']) for s in self.ships.values() if s['actual_arrival_utc']]
            completed = [closed_loop__utc(s['actual_completion_utc']) for s in self.ships.values() if s.get('actual_completion_utc')]
            resource_start = min(arrivals) if arrivals else self.now
            resource_end = max(completed) if complete else self.now
            horizon = max(0.0, (resource_end - resource_start).total_seconds() / 3600)
            served = [g for g in self.gates.values() if g['status'] == 'simulated_served']
            gate_wait = [(closed_loop__utc(g['start_utc']) - closed_loop__utc(g['requested_utc'])).total_seconds() / 3600 for g in served]
            blocked = [g['request_id'] for g in self.gates.values() if g['status'] not in {'simulated_served', 'rejected'}]
            metrics = dict(vessels_total=len(self._world_arrivals), vessels_started=len(records), vessels_completed=len(self._finished), mean_vessel_wait_h_started=sum(waits) / max(1, len(waits)), maximum_vessel_wait_h_started=max(waits, default=0.0), mean_turnaround_h_completed=sum(turnaround) / max(1, len(turnaround)), demurrage_usd_started=demurrage, crane_busy_h=busy, crane_utilization=busy / (self.config.cranes * horizon) if horizon else 0.0, vessel_resource_horizon_h=horizon, wait_cap_breaches=len(violations), gate_requests=len(self.gates), gate_simulated_served=len(served), gate_blocked=len(blocked), gate_rejected=sum((g['status'] == 'rejected' for g in self.gates.values())), mean_gate_wait_h_served=sum(gate_wait) / max(1, len(gate_wait)))
            return dict(status=('complete_with_blocked_gate_requests' if blocked else 'complete') if complete else 'incomplete_horizon', schema_version=1, policy=self.policy, start_utc=self.start.isoformat(), end_utc=self.now.isoformat(), config=closed_loop__asdict(self.config), loop_config=closed_loop__asdict(self.loop), metrics=metrics, services=records, gate_services=self.gate_services, gate_requests=list(self.gates.values()), wait_cap_violations=violations, planning_runs=len(self.plans), state_frames=len(self.frames), world_duration_reads_after_dispatch=self._world_duration_reads, closed_loop_execution=True, actual_future_handling_used_by_planner=False, physical_arrival_required_for_dispatch=True, automatic_gate_clearance=False, real_port_efficiency_validated=False, dashboard_framework='Streamlit', assumptions=['Simulation world handling durations are synthetic, not measured port operations.', 'Berth and cranes are acquired atomically and held nonpreemptively until observed completion.', 'Only immediate feasible actions commit; future recommendations remain tentative.', 'Overrunning work keeps resources; release estimates extend without observing the true future finish.', 'Gate services are virtual simulation actions, not physical clearance.', 'Finite waiting-cap violations are reported; FIFO recovery does not promise an infinite-stream bound.'])
    _compat.publish('module4.closed_loop', globals())
    from dataclasses import asdict as optimizer_v2__asdict
    from datetime import timedelta as optimizer_v2__timedelta
    import random as optimizer_v2__random
    from module4.optimizer import Config as optimizer_v2__Config, validate as optimizer_v2__validate, calendars as optimizer_v2__calendars, overlap as optimizer_v2__overlap
    from module4.store import utc as optimizer_v2__utc, number as optimizer_v2__number

    def optimizer_v2__decode(snapshot, order, allocations, config):
        now = optimizer_v2__utc(snapshot['as_of_utc'])
        jobs = snapshot['jobs']
        berth = optimizer_v2__calendars(config, 'occupied_berths', config.berths, now)
        cranes = optimizer_v2__calendars(config, 'occupied_cranes', config.cranes, now)
        pending = list(order)
        schedule = []
        clock = 0.0
        while pending:
            dispatched = False
            for i in list(pending):
                job = jobs[i]
                arrival = (optimizer_v2__utc(job['arrival_utc']) - now).total_seconds() / 3600
                if arrival > clock + 1e-09:
                    continue
                k = allocations[i]
                duration = optimizer_v2__number(job['handling_h_by_cranes'][str(k)], True)
                end = clock + duration
                cs = [c for c, intervals in cranes.items() if not any((optimizer_v2__overlap(clock, end, a, b) for a, b in intervals))]
                bs = [b for b in sorted(job['compatible_berths']) if not any((optimizer_v2__overlap(clock, end, a, z) for a, z in berth[b]))]
                if not bs or len(cs) < k:
                    continue
                b = bs[0]
                cs = cs[:k]
                berth[b].append((clock, end))
                for c in cs:
                    cranes[c].append((clock, end))
                schedule.append(dict(voyage_id=job['voyage_id'], vessel_id=job['vessel_id'], berth_id=b, crane_ids=cs, start_utc=(now + optimizer_v2__timedelta(hours=clock)).isoformat(), end_utc=(now + optimizer_v2__timedelta(hours=end)).isoformat(), arrival_h=arrival, start_h=clock, end_h=end, waiting_h=clock - arrival, handling_h=duration, demurrage_usd=(clock - arrival) * job['demurrage_usd_per_h']))
                pending.remove(i)
                dispatched = True
            if not pending:
                break
            times = [(optimizer_v2__utc(jobs[i]['arrival_utc']) - now).total_seconds() / 3600 for i in pending]
            times += [end for intervals in list(berth.values()) + list(cranes.values()) for _, end in intervals]
            future = [t for t in times if t > clock + 1e-09]
            if not future:
                raise RuntimeError('No feasible non-delay event')
            clock = min(future)
        horizon = max((r['end_h'] for r in schedule), default=0.0)
        busy = sum((len(r['crane_ids']) * r['handling_h'] for r in schedule))
        unavailable = sum((max(0.0, min(horizon, b) - max(0.0, a)) for intervals in optimizer_v2__calendars(config, 'occupied_cranes', config.cranes, now).values() for a, b in intervals))
        capacity = max(0.0, horizon * config.cranes - unavailable)
        by_voyage = {r['voyage_id']: r for r in schedule}
        gate_rows = []
        lanes = [0.0] * config.gate_lanes
        blocked = []
        demands = []
        for g in snapshot.get('gate_demands', []):
            if g['voyage_id'] not in by_voyage:
                blocked.append(dict(event_id=g['event_id'], reason='no_fresh_schedulable_voyage'))
                continue
            requested = (optimizer_v2__utc(g['requested_utc']) - now).total_seconds() / 3600
            cargo_ready = by_voyage[g['voyage_id']]['end_h']
            demands.append((max(0.0, requested, cargo_ready), g['event_id'], requested, g))
        for ready, _, requested, g in sorted(demands, key=lambda r: r[:2]):
            lane = min(range(len(lanes)), key=lambda i: lanes[i])
            start = max(ready, lanes[lane])
            end = start + config.gate_service_h
            lanes[lane] = end
            gate_rows.append(dict(event_id=g['event_id'], voyage_id=g['voyage_id'], lane_id=lane + 1, requested_h=requested, start_h=start, end_h=end, waiting_h=start - requested, evidence_status=g['evidence_status'], recommendation_only=True))
        metrics = dict(mean_vessel_wait_h=sum((r['waiting_h'] for r in schedule)) / max(1, len(schedule)), maximum_vessel_wait_h=max((r['waiting_h'] for r in schedule), default=0.0), demurrage_usd=sum((r['demurrage_usd'] for r in schedule)), crane_busy_h=busy, crane_idle_h=max(0.0, capacity - busy), crane_utilization=busy / capacity if capacity else 0.0, mean_gate_wait_h=sum((r['waiting_h'] for r in gate_rows)) / max(1, len(gate_rows)), mean_turnaround_h=sum((r['end_h'] - r['arrival_h'] for r in schedule)) / max(1, len(schedule)), makespan_h=horizon)
        violations = [dict(voyage_id=r['voyage_id'], excess_wait_h=r['waiting_h'] - config.max_wait_h) for r in schedule if r['waiting_h'] > config.max_wait_h + 1e-09]
        w = config.weights
        fitness = w['wait'] * metrics['mean_vessel_wait_h'] + w['demurrage'] * metrics['demurrage_usd'] / 1000 + w['idle'] * metrics['crane_idle_h'] / config.cranes + w['gate'] * metrics['mean_gate_wait_h']
        fitness += 1000000.0 * (len(violations) + sum((v['excess_wait_h'] for v in violations)))
        return dict(schedule=schedule, gate_schedule=gate_rows, blocked_gate_demands=blocked, metrics=metrics, wait_limit_violations=violations, fitness=fitness, feasible=not violations)

    def optimizer_v2__optimize(snapshot, config=None):
        config = config or optimizer_v2__Config()
        optimizer_v2__validate(snapshot, config)
        jobs = snapshot['jobs']
        n = len(jobs)
        if not n:
            return dict(status='no_schedulable_voyages', automatic_gate_clearance=False)
        choices = [sorted((int(k) for k in j['handling_h_by_cranes'])) for j in jobs]
        fifo = tuple(sorted(range(n), key=lambda i: (optimizer_v2__utc(jobs[i]['arrival_utc']), jobs[i]['voyage_id'])))
        equal = tuple((min(c, key=lambda k: (abs(k - 3), k)) for c in choices))
        shortest = tuple(sorted(range(n), key=lambda i: jobs[i]['handling_h_by_cranes'][str(equal[i])]))
        weighted = tuple(sorted(range(n), key=lambda i: jobs[i]['handling_h_by_cranes'][str(equal[i])] / max(1.0, jobs[i]['demurrage_usd_per_h'])))
        seeds = [(fifo, equal), (shortest, equal), (weighted, equal)]
        rng = optimizer_v2__random.Random(config.seed)
        population = seeds[:]
        while len(population) < config.population:
            order = list(range(n))
            rng.shuffle(order)
            population.append((tuple(order), tuple((rng.choice(c) for c in choices))))
        cache = {}

        def score(chromosome):
            if chromosome not in cache:
                cache[chromosome] = optimizer_v2__decode(snapshot, *chromosome, config)
            return cache[chromosome]['fitness']
        for _ in range(config.generations):
            population.sort(key=score)
            next_population = population[:2]
            while len(next_population) < config.population:
                a = min(rng.sample(population, 3), key=score)
                b = min(rng.sample(population, 3), key=score)
                cut = rng.randrange(n + 1)
                order = list(a[0][:cut]) + [i for i in b[0] if i not in a[0][:cut]]
                alloc = [rng.choice((a[1][i], b[1][i])) for i in range(n)]
                if n > 1 and rng.random() < 0.4:
                    x, y = rng.sample(range(n), 2)
                    order[x], order[y] = (order[y], order[x])
                if rng.random() < 0.4:
                    i = rng.randrange(n)
                    alloc[i] = rng.choice(choices[i])
                next_population.append((tuple(order), tuple(alloc)))
            population = next_population
        best = min(population, key=score)
        recommended = cache[best]
        score(seeds[0])
        baseline = cache[seeds[0]]
        return dict(status='feasible_research_recommendation' if recommended['feasible'] else 'best_effort_wait_limit', recommended=recommended, fifo_baseline=baseline, config=optimizer_v2__asdict(config), evaluated_candidates=len(cache), predicted_metric_difference_vs_fifo={k: recommended['metrics'][k] - baseline['metrics'][k] for k in baseline['metrics']}, automatic_gate_clearance=False, real_port_efficiency_validated=False, policy_version='non_delay_ga_v2', future_arrivals_reserve_idle_resources=False, starvation_scope='Finite wait cap scored; infeasible caps reported without discarding all feasible dispatches')
    _compat.publish('module4.optimizer_v2', globals())
    from dataclasses import asdict as closed_loop_v2__asdict
    from datetime import timedelta as closed_loop_v2__timedelta
    import json as closed_loop_v2__json
    from module4.closed_loop import ClosedLoop as closed_loop_v2__ClosedLoop
    from module4.optimizer_v2 import optimize as closed_loop_v2__optimize
    from module4.store import utc as closed_loop_v2__utc

    class closed_loop_v2__ImprovedClosedLoop(closed_loop_v2__ClosedLoop):

        def _plan(self, reason):
            if self.policy == 'fifo':
                self._fifo_dispatch('fifo_observed_arrival')
                return
            busy_berths, busy_cranes = self._resource_sets()
            snapshot, config = self._snapshot()
            if not snapshot['jobs']:
                return
            minimum = min((int(k) for job in snapshot['jobs'] for k in job['handling_h_by_cranes']))
            if len(busy_berths) == self.config.berths or self.config.cranes - len(busy_cranes) < minimum:
                return
            result = closed_loop_v2__optimize(snapshot, config)
            self.plans.append(dict(clock_utc=self.now.isoformat(), reason=reason, snapshot=snapshot, config=closed_loop_v2__asdict(config), result=result))
            if self.db:
                self.db.execute('INSERT INTO planning_runs VALUES(?,?,?,?,?,?)', (len(self.plans), self.now.isoformat(), reason, closed_loop_v2__json.dumps(snapshot), closed_loop_v2__json.dumps(closed_loop_v2__asdict(config)), closed_loop_v2__json.dumps(result, allow_nan=False)))
            if result['status'] not in {'feasible_research_recommendation', 'best_effort_wait_limit'}:
                return
            for row in result['recommended']['schedule']:
                start = closed_loop_v2__utc(row['start_utc'])
                ship = self.ships[row['voyage_id']]
                if start <= self.now + closed_loop_v2__timedelta(microseconds=5) and ship['status'] == 'waiting':
                    self._start(row['voyage_id'], row['berth_id'], row['crane_ids'], 'non_delay_ga_v2_dispatch')
                elif self.now < start <= self.deadline and start not in self._plan_wakeups:
                    self._plan_wakeups.add(start)
                    self._push(start, 'plan_wakeup', {})
    _compat.publish('module4.closed_loop_v2', globals())
    from contextlib import closing as dashboard_view__closing
    from datetime import datetime as dashboard_view__datetime
    import json as dashboard_view__json
    from pathlib import Path as dashboard_view__Path
    import sqlite3 as dashboard_view__sqlite3
    from module4.store import utc as dashboard_view__utc
    dashboard_view__LABELS = {'historical_fifo': 'FIFO · observed arrivals', 'historical_ga_iTransformer': 'GA · iTransformer', 'historical_ga_LSTM': 'GA · LSTM', 'historical_ga_PatchTST': 'GA · PatchTST', 'gate_fixture_fifo': 'FIFO', 'gate_fixture_ga': 'Genetic algorithm'}
    dashboard_view__STATUSES = {'approaching': 'Approaching', 'waiting': 'Waiting', 'in_service': 'In service', 'completed': 'Completed', 'waiting_for_review': 'Manual review', 'waiting_for_cargo': 'Awaiting cargo', 'waiting_for_lane': 'Awaiting lane', 'simulated_served': 'Simulated service complete', 'rejected': 'Rejected'}

    def dashboard_view__read_json(path):
        return dashboard_view__json.loads(_compat.read_text(dashboard_view__Path(path), encoding='utf-8'))

    def dashboard_view__experiments(root):
        candidates = []
        for folder in dashboard_view__Path(root).glob('closed_loop_*'):
            if not folder.is_dir() or (folder / 'superseded.json').exists() or (not (folder / 'protocol.json').exists()):
                continue
            protocol = dashboard_view__read_json(folder / 'protocol.json')
            if protocol.get('phase') == 'closed_loop_execution':
                candidates.append(folder)
        return sorted(candidates, key=lambda p: p.stat().st_mtime, reverse=True)

    def dashboard_view__case_choices(folder, scenario):
        protocol = dashboard_view__read_json(dashboard_view__Path(folder) / 'protocol.json')
        return [name for name, kind, _, _ in protocol['cases'] if kind == scenario and (dashboard_view__Path(folder) / 'cases' / name / 'simulation.db').exists()]

    def dashboard_view__frame_times(folder):
        path = (dashboard_view__Path(folder) / 'simulation.db').resolve()
        with dashboard_view__closing(dashboard_view__sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as db:
            return [r[0] for r in db.execute('SELECT clock_utc FROM public_states ORDER BY seq')]

    def dashboard_view__vessel_rows(state, freshness_minutes=30):
        clock = dashboard_view__utc(state['clock_utc'])
        rows = []
        for ship in state['ships']:
            forecast = ship.get('forecast')
            arrival = ship.get('actual_arrival_utc')
            start = ship.get('start_utc')
            wait = (dashboard_view__utc(start or state['clock_utc']) - dashboard_view__utc(arrival)).total_seconds() / 3600 if arrival else None
            age = (clock - dashboard_view__utc(forecast['observed_utc'])).total_seconds() / 60 if forecast else None
            rows.append(dict(Vessel=ship['vessel_id'], Call=ship['voyage_id'], Status=dashboard_view__STATUSES.get(ship['status'], ship['status']), **{'Forecast ETA': forecast['eta_utc'] if forecast else None, 'Observed arrival': arrival, 'Started': start, 'Expected finish': ship.get('predicted_completion_utc'), 'Estimated release': ship.get('estimated_resource_release_utc'), 'Observed completion': ship.get('actual_completion_utc'), 'Wait (h)': wait, 'Berth': ship.get('berth_id'), 'Cranes': ', '.join(map(str, ship.get('crane_ids', []))), 'Forecast age (min)': age, 'Forecast freshness': 'Unavailable' if age is None else 'Stale' if age > freshness_minutes else 'Fresh'}))
        return rows

    def dashboard_view__gate_rows(state):
        clock = dashboard_view__utc(state['clock_utc'])
        rows = []
        for gate in state['gate_requests']:
            stop = dashboard_view__utc(gate.get('start_utc') or state['clock_utc'])
            rows.append(dict(Request=gate['request_id'], Call=gate.get('voyage_id'), Status=dashboard_view__STATUSES.get(gate['status'], gate['status']), Authorization={'synthetic_authorized': 'Synthetic authorization', 'verified_external': 'External verification', 'manual_review_required': 'Review required', 'rejected': 'Rejected'}.get(gate.get('decision'), 'Unknown'), **{'Requested': gate['requested_utc'], 'Wait (h)': max(0.0, (stop - dashboard_view__utc(gate['requested_utc'])).total_seconds() / 3600), 'Lane': gate.get('lane_id'), 'Evidence': gate.get('evidence_status')}))
        return rows

    def dashboard_view__timeline_rows(state, kind='Berths'):
        result = []
        clock = dashboard_view__utc(state['clock_utc'])
        for ship in state['ships']:
            if not ship.get('start_utc'):
                continue
            start = dashboard_view__utc(ship['start_utc'])
            end = dashboard_view__utc(ship['actual_completion_utc']) if ship.get('actual_completion_utc') else clock
            if end > clock or start > clock:
                raise ValueError('Future execution result is not public at this clock')
            if end <= start:
                continue
            resources = [f'Berth {ship['berth_id']}'] if kind == 'Berths' else [f'Crane {c}' for c in ship['crane_ids']]
            for resource in resources:
                result.append(dict(Resource=resource, Start=start.isoformat(), End=end.isoformat(), Vessel=ship['vessel_id'], Call=ship['voyage_id'], Status=dashboard_view__STATUSES[ship['status']]))
        return result

    def dashboard_view__completed_rows(summary, scenario):
        prefix = 'historical_' if scenario == 'historical' else 'gate_fixture_'
        rows = []
        for name, result in summary['cases'].items():
            if not name.startswith(prefix):
                continue
            m = result['metrics']
            rows.append(dict(Policy=dashboard_view__LABELS.get(name, name), Case=name, **{'Vessels completed': m['vessels_completed'], 'Mean wait (h)': m['mean_vessel_wait_h_started'], 'Mean turnaround (h)': m['mean_turnaround_h_completed'], 'Demurrage (USD)': m['demurrage_usd_started'], 'Crane utilization (%)': m['crane_utilization'] * 100, 'Wait-cap breaches': m['wait_cap_breaches'], 'Gate services': m['gate_simulated_served'], 'Gate requests blocked': m['gate_blocked'], 'Gate requests rejected': m['gate_rejected'], 'Mean gate wait, served (h)': m['mean_gate_wait_h_served']}))
        return rows
    _compat.publish('module4.dashboard_view', globals())
    from dataclasses import fields as dashboard_benchmark__fields
    from pathlib import Path as dashboard_benchmark__Path
    import json as dashboard_benchmark__json
    import uuid as dashboard_benchmark__uuid
    import time as dashboard_benchmark__time
    from module4.closed_loop import ClosedLoop as dashboard_benchmark__ClosedLoop, LoopConfig as dashboard_benchmark__LoopConfig
    from module4.closed_loop_v2 import ImprovedClosedLoop as dashboard_benchmark__ImprovedClosedLoop
    from module4.optimizer import Config as dashboard_benchmark__Config
    from module4.dashboard_view import read_json as dashboard_benchmark__read_json
    from module4.handling_bridge import digest as dashboard_benchmark__digest

    def dashboard_benchmark__run_benchmark(experiment, scenario, model, budget, out_root, progress=None, scheduler='non_delay_ga_v2', seed_offset=0):
        if scheduler not in {'original_ga', 'non_delay_ga_v2'}:
            raise ValueError('Unknown scheduler version')
        experiment = dashboard_benchmark__Path(experiment)
        public = dashboard_benchmark__read_json(experiment / 'inputs' / scenario / 'public_inputs.json')
        world = dashboard_benchmark__read_json(experiment / 'inputs' / scenario / 'private_world.json')
        protocol = dashboard_benchmark__read_json(experiment / 'protocol.json')
        for name in ['public_inputs.json', 'private_world.json']:
            path = experiment / 'inputs' / scenario / name
            if dashboard_benchmark__digest(path) != protocol['input_hashes'][str(path.relative_to(experiment))]:
                raise ValueError('Saved benchmark input hash mismatch')
        config = dashboard_benchmark__Config(**protocol['config'])
        loop = dashboard_benchmark__LoopConfig(**protocol['loop_config'])
        config.seed += seed_offset
        if budget == 'Quick':
            config.population = 4
            config.generations = 4
        forecasts = public['forecasts'][model] if scenario == 'historical' else public['forecasts']
        output = dashboard_benchmark__Path(out_root) / str(dashboard_benchmark__uuid.uuid4())
        output.mkdir(parents=True)
        results = {}
        total = len(world['world_arrivals'])
        for index, policy in enumerate(['fifo', 'ga']):
            if progress:
                progress(index / 2, f'Executing {policy.upper()} · {total} vessels')

            def update(state, phase=index, label=policy):
                if progress:
                    progress(min(0.99, phase / 2 + 0.5 * state['completed'] / total), f'{label.upper()} · {state['completed']}/{total} vessels complete')
            controller = dashboard_benchmark__ImprovedClosedLoop if policy == 'ga' and scheduler == 'non_delay_ga_v2' else dashboard_benchmark__ClosedLoop
            result = controller(forecasts, public['handling'], world['world_arrivals'], world['world_handling'], public['gate_updates'], policy=policy, config=config, loop=loop, out=output / policy, progress=update).run()
            results[policy] = result
        from module4.audit_closed_loop import audit_case
        selected = dict(public, forecasts=forecasts)
        audits = {policy: audit_case(output / policy, selected, world) for policy in results}
        report = dict(status='complete', scenario=scenario, model=model, budget=budget, scheduler=scheduler, ga_seed=config.seed, results=results, audits=audits, output_path=str(output.resolve()), source_protocol_sha256=dashboard_benchmark__digest(experiment / 'protocol.json'), source_hashes={name: dashboard_benchmark__digest(dashboard_benchmark__Path(str(_root / 'module4\\dashboard_benchmark.py')).parent / name) for name in ['dashboard_benchmark.py', 'closed_loop.py', 'optimizer.py', 'closed_loop_v2.py', 'optimizer_v2.py', 'audit_closed_loop.py']}, world_scope='Same saved world for FIFO and GA; synthetic handling and costs', real_port_efficiency_validated=False, automatic_gate_clearance=False)
        (output / 'benchmark.json').write_text(dashboard_benchmark__json.dumps(report, indent=2), encoding='utf-8')
        if progress:
            progress(1.0, 'Both policies completed and passed execution audits')
        return report

    def dashboard_benchmark__run_timed_benchmark(experiment, scenario, model, duration_seconds, out_root, progress=None, scheduler='non_delay_ga_v2', runner=None, clock=None):
        if duration_seconds not in {30, 60, 90}:
            raise ValueError('Choose 30, 60 or 90 seconds')
        runner = runner or dashboard_benchmark__run_benchmark
        clock = clock or dashboard_benchmark__time.monotonic
        started = clock()
        runs = []
        last_pair_seconds = 0.0
        while not runs or duration_seconds - (clock() - started) >= last_pair_seconds:
            if runs and clock() - started >= duration_seconds:
                break
            pair_started = clock()

            def update(fraction, message):
                if progress:
                    progress(min(0.99, (clock() - started) / duration_seconds), f'{clock() - started:.1f}s / {duration_seconds}s · pair {len(runs) + 1} · {message}')
            runs.append(runner(experiment, scenario, model, 'Standard', out_root, update, scheduler=scheduler, seed_offset=len(runs)))
            last_pair_seconds = max(0.001, clock() - pair_started)
        elapsed = clock() - started
        report = dict(runs[-1])
        report.update(duration_seconds=duration_seconds, elapsed_seconds=elapsed, completed_pairs=len(runs), duration_semantics='Real execution budget; another pair starts only if its estimated runtime fits. At least one pair completes, including audits, even if it exceeds the budget.', displayed_pair='Last completed pair; not selected by effectiveness', repetitions_scope='Same workload repeated with GA seed offsets; not independent operating worlds', paired_run_paths=[r['output_path'] for r in runs])
        (dashboard_benchmark__Path(report['output_path']) / 'benchmark.json').write_text(dashboard_benchmark__json.dumps(report, indent=2), encoding='utf-8')
        from module4.benchmark_history import save
        save(report)
        if progress:
            progress(1.0, f'Completed {len(runs)} audited pair(s) in {elapsed:.1f}s')
        return report

    def dashboard_benchmark__comparison_rows(baseline, candidate):
        specs = [('Average vessel waiting time', 'mean_vessel_wait_h_started', 'h', False), ('Financial penalty costs', 'demurrage_usd_started', 'USD', False), ('Quay crane utilization', 'crane_utilization', '%', True), ('Total vessels completed', 'vessels_completed', 'count', True), ('Waiting-cap breaches', 'wait_cap_breaches', 'count', False)]
        rows = []
        for label, key, unit, higher_better in specs:
            a = baseline[key]
            b = candidate[key]
            gain = (b - a if higher_better else a - b) / abs(a) * 100 if a is not None and b is not None and a else None
            rows.append(dict(metric=label, baseline=a, candidate=b, unit=unit, gain=gain))
        return rows
    _compat.publish('module4.dashboard_benchmark', globals())
    from contextlib import closing as benchmark_history__closing
    from datetime import datetime as benchmark_history__datetime, timezone as benchmark_history__timezone
    import json as benchmark_history__json
    from pathlib import Path as benchmark_history__Path
    import sqlite3 as benchmark_history__sqlite3
    import streamlit as benchmark_history__st
    from module4.dashboard_benchmark import comparison_rows as benchmark_history__comparison_rows
    benchmark_history__ROOT = benchmark_history__Path(str(_root / 'module4\\benchmark_history.py')).resolve().parents[1]
    benchmark_history__DATABASE = benchmark_history__ROOT / 'module4/outputs/benchmark_history.sqlite'

    def benchmark_history__connect(database=benchmark_history__DATABASE):
        database = benchmark_history__Path(database)
        database.parent.mkdir(parents=True, exist_ok=True)
        con = benchmark_history__sqlite3.connect(database)
        con.execute('CREATE TABLE IF NOT EXISTS benchmark_history (run_id TEXT PRIMARY KEY,created_utc TEXT NOT NULL,duration_seconds INTEGER,report_json TEXT NOT NULL)')
        return con

    def benchmark_history__save(report, database=benchmark_history__DATABASE):
        run_id = report.get('history_run_id') or benchmark_history__Path(report['output_path']).name
        with benchmark_history__closing(benchmark_history__connect(database)) as con, con:
            con.execute('INSERT OR REPLACE INTO benchmark_history VALUES(?,?,?,?)', (run_id, benchmark_history__datetime.now(benchmark_history__timezone.utc).isoformat(), report.get('duration_seconds'), benchmark_history__json.dumps(report)))
        return run_id

    def benchmark_history__entries(database=benchmark_history__DATABASE):
        with benchmark_history__closing(benchmark_history__connect(database)) as con:
            return [dict(run_id=r[0], created_utc=r[1], duration_seconds=r[2], report=benchmark_history__json.loads(r[3])) for r in con.execute('SELECT * FROM benchmark_history ORDER BY created_utc DESC')]

    def benchmark_history__delete(run_id=None, database=benchmark_history__DATABASE):
        with benchmark_history__closing(benchmark_history__connect(database)) as con, con:
            if run_id is None:
                con.execute('DELETE FROM benchmark_history')
            else:
                con.execute('DELETE FROM benchmark_history WHERE run_id=?', (run_id,))

    def benchmark_history__render():
        from module4.command_center import format_metric
        benchmark_history__st.title('Benchmark history')
        rows = benchmark_history__entries()
        benchmark_history__st.caption(f'{len(rows)} saved runs · local SQLite database')
        if benchmark_history__st.button('Refresh history'):
            benchmark_history__st.rerun()
        with benchmark_history__st.expander('Manage history'):
            confirmed = benchmark_history__st.checkbox('Confirm clearing all history records')
            if benchmark_history__st.button('Clear history', disabled=not confirmed):
                benchmark_history__delete()
                benchmark_history__st.rerun()
            benchmark_history__st.caption('History deletion preserves the original benchmark output files.')
        if not rows:
            benchmark_history__st.info('Run a benchmark from Home to save its results here.')
            return
        for row in rows:
            report = row['report']
            duration = row['duration_seconds']
            with benchmark_history__st.expander(f'{row['created_utc'][:19]} · {duration or 'Full scenario'}{('s budget' if duration else '')} · {row['run_id'][:8]}'):
                benchmark_history__st.caption(f'{report['scenario']} · {report.get('scheduler', 'original_ga')} · actual elapsed {report.get('elapsed_seconds', 0):.1f}s')
                comparisons = benchmark_history__comparison_rows(report['results']['fifo']['metrics'], report['results']['ga']['metrics'])
                benchmark_history__st.dataframe([{'Metric': r['metric'], 'FIFO': format_metric(r['baseline'], r['unit']), 'AI / GA': format_metric(r['candidate'], r['unit']), 'Benefit vs FIFO': '—' if r['gain'] is None else f'{r['gain']:+.1f}%'} for r in comparisons], hide_index=True, use_container_width=True)
                benchmark_history__st.download_button('Download results', benchmark_history__json.dumps(report, indent=2), file_name='benchmark.json', key='download_' + row['run_id'])
                confirm = benchmark_history__st.checkbox('Confirm deletion', key='confirm_' + row['run_id'])
                if benchmark_history__st.button('Delete record', key='delete_' + row['run_id'], disabled=not confirm):
                    benchmark_history__delete(row['run_id'])
                    benchmark_history__st.rerun()
    _compat.publish('module4.benchmark_history', globals())
    from contextlib import closing as dashboard_data__closing
    import json as dashboard_data__json
    from pathlib import Path as dashboard_data__Path
    import sqlite3 as dashboard_data__sqlite3
    from module4.store import utc as dashboard_data__utc

    def dashboard_data__state_at(case_folder, clock_utc=None):
        path = (dashboard_data__Path(case_folder) / 'simulation.db').resolve()
        with dashboard_data__closing(dashboard_data__sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as db:
            if clock_utc is None:
                row = db.execute('SELECT state_json FROM public_states ORDER BY seq DESC LIMIT 1').fetchone()
            else:
                row = db.execute('SELECT state_json FROM public_states WHERE clock_utc<=? ORDER BY clock_utc DESC,seq DESC LIMIT 1', (dashboard_data__utc(clock_utc).isoformat(),)).fetchone()
        return dashboard_data__json.loads(row[0]) if row else None

    def dashboard_data__events_through(case_folder, clock_utc, limit=100):
        if type(limit) != int or not 1 <= limit <= 1000:
            raise ValueError('Invalid event limit')
        path = (dashboard_data__Path(case_folder) / 'simulation.db').resolve()
        with dashboard_data__closing(dashboard_data__sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as db:
            rows = db.execute('SELECT seq,clock_utc,kind,payload_json FROM event_log WHERE clock_utc<=? ORDER BY seq DESC LIMIT ?', (dashboard_data__utc(clock_utc).isoformat(), limit)).fetchall()
        return [dict(seq=r[0], clock_utc=r[1], kind=r[2], payload=dashboard_data__json.loads(r[3])) for r in rows]
    _compat.publish('module4.dashboard_data', globals())
    import html as command_center__html
    import json as command_center__json
    import time as command_center__time
    from pathlib import Path as command_center__Path
    import streamlit as command_center__st
    import plotly.graph_objects as command_center__go
    from module4.store import utc as command_center__utc
    from module4.dashboard_data import state_at as command_center__state_at, events_through as command_center__events_through
    from module4.dashboard_view import case_choices as command_center__case_choices, frame_times as command_center__frame_times, LABELS as command_center__LABELS, STATUSES as command_center__STATUSES
    from module4.dashboard_benchmark import run_benchmark as command_center__run_benchmark, run_timed_benchmark as command_center__run_timed_benchmark, comparison_rows as command_center__comparison_rows
    command_center__C = '#00c9ed'
    command_center__G = '#00df88'
    command_center__A = '#f5a623'
    command_center__M = '#8b98a4'

    def command_center__esc(value):
        return command_center__html.escape(str(value))

    def command_center__box(text, kind='cyan'):
        colors = {'cyan': command_center__C, 'green': command_center__G, 'amber': command_center__A, 'muted': command_center__M}
        command_center__st.markdown(f'<div class="status-band" style="color:{colors[kind]}">{command_center__esc(text)}</div>', unsafe_allow_html=True)

    def command_center__heading(title, module, color):
        command_center__st.markdown(f'<div class="panel-heading">{command_center__esc(title)}<span style="color:{color}">MODULE {module}</span></div>', unsafe_allow_html=True)

    def command_center__ship_svg(state):
        candidates = [s for s in state['ships'] if s['status'] in {'approaching', 'waiting'}][:5]
        shapes = ['<svg viewBox="0 0 520 180" role="img" aria-label="Queue schematic, not geographic positions">', '<rect width="520" height="180" fill="#101416"/>', '<text x="12" y="19" fill="#688b9a" font-size="10" font-family="monospace">QUEUE SCHEMATIC · NOT GEOGRAPHIC POSITIONS</text>', '<path d="M45 48 Q240 58 395 150" fill="none" stroke="#246071" stroke-dasharray="6 6" stroke-width="2"/>', '<rect x="438" y="108" width="62" height="13" fill="#424b50"/><rect x="438" y="144" width="62" height="13" fill="#424b50"/>']
        for i, ship in enumerate(candidates):
            x = 48 + i * 72
            y = 48 + i * 23
            color = command_center__A if ship['status'] == 'waiting' else command_center__C
            shapes.append(f'<polygon points="{x},{y} {x + 45},{y} {x + 58},{y + 10} {x + 45},{y + 20} {x},{y + 20}" fill="{color}"/>')
        if not candidates:
            shapes.append('<text x="140" y="90" fill="#8b98a4" font-size="13">No queued or approaching vessels</text>')
        return ''.join(shapes) + '</svg>'

    def command_center__crane_svg(color):
        return f'<svg width="80" height="75" viewBox="0 0 80 75"><path d="M12 15 H68 M30 15 L16 66 M50 15 L64 66 M36 15 V39 M44 15 V39 M36 25 H44 M36 33 H44" fill="none" stroke="{color}" stroke-width="4"/></svg>'

    def command_center__water_panel(state, case_folder, config):
        command_center__heading('WATER-SIDE: SHIP ARRIVALS', 1, command_center__C)
        command_center__st.markdown(command_center__ship_svg(state), unsafe_allow_html=True)
        clock = command_center__utc(state['clock_utc'])
        ships = [s for s in state['ships'] if s['status'] in {'waiting', 'approaching'}]
        ships.sort(key=lambda s: (0 if s['status'] == 'waiting' else 1, s.get('actual_arrival_utc') or (s.get('forecast') or {}).get('eta_utc', '')))
        for ship in ships[:2]:
            forecast = ship.get('forecast')
            rta = max(0.0, (command_center__utc(forecast['eta_utc']) - clock).total_seconds() / 3600) if forecast else None
            value = f'{rta:.2f} h' if rta is not None else 'Unavailable'
            if ship['status'] == 'waiting':
                observed_wait = (clock - command_center__utc(ship['actual_arrival_utc'])).total_seconds() / 3600
                detail = f'Observed wait: <b>{observed_wait:.2f} h</b>'
            else:
                stale = forecast and (clock - command_center__utc(forecast['observed_utc'])).total_seconds() > 30 * 60
                detail = 'Forecast stale' if stale else f'Forecast RTA: <b>{value}</b>'
            command_center__st.markdown(f'<div class="vessel-card"><strong>{command_center__esc(ship['vessel_id'])}</strong><span class="tag">{command_center__esc(command_center__STATUSES[ship['status']])}</span><div class="mono muted">{command_center__esc(ship['voyage_id'])}</div><div class="small">{detail}</div></div>', unsafe_allow_html=True)
        if len(ships) > 2:
            command_center__st.caption(f'+ {len(ships) - 2} additional queued / approaching calls in detailed replay')
        command_center__st.markdown('<div class="panel-divider"></div><div class="subheading">Observed waiting trend · current policy</div>', unsafe_allow_html=True)
        from contextlib import closing
        import sqlite3
        with closing(sqlite3.connect((case_folder / 'simulation.db').resolve().as_uri() + '?mode=ro', uri=True)) as db:
            frames = db.execute('SELECT state_json FROM public_states WHERE clock_utc<=? ORDER BY seq DESC LIMIT 48', (state['clock_utc'],)).fetchall()
        x = []
        y = []
        for raw, in reversed(frames):
            frame = command_center__json.loads(raw)
            now = command_center__utc(frame['clock_utc'])
            waiting = [s for s in frame['ships'] if s['status'] == 'waiting']
            x.append(frame['clock_utc'])
            y.append(sum(((now - command_center__utc(s['actual_arrival_utc'])).total_seconds() / 3600 for s in waiting)) / max(1, len(waiting)))
        fig = command_center__go.Figure(command_center__go.Scatter(x=x, y=y, mode='lines', line=dict(color=command_center__C, width=2), fill='tozeroy', fillcolor='rgba(0,201,237,.06)'))
        fig.update_layout(height=140, margin=dict(l=8, r=8, t=8, b=22), paper_bgcolor='#101416', plot_bgcolor='#101416', font=dict(color=command_center__M, size=10), xaxis=dict(type='date', showgrid=False, tickformat='%d %b'), yaxis=dict(title='Wait h', gridcolor='#242b30'))
        command_center__st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
        command_center__st.caption('Past observations only · vessel queue order shown, not an invented priority score')

    def command_center__yard_panel(state, config):
        command_center__heading('YARD: CRANE ACTIVITY', 2, command_center__A)
        active = [s for s in state['ships'] if s['status'] == 'in_service']
        columns = command_center__st.columns(config['berths'])
        for berth, column in enumerate(columns, 1):
            owner = next((s for s in active if s['berth_id'] == berth), None)
            color = command_center__C if berth == 1 else command_center__A
            with column:
                allocation = f'{len(owner['crane_ids'])} QC allocated' if owner else 'No cranes allocated'
                command_center__st.markdown(f'<div class="gantry">{command_center__crane_svg(color)}<strong>Berth {berth} gantry</strong><div class="mono muted">Shared crane pool</div><div class="allocation" style="color:{color}">{allocation}</div></div>', unsafe_allow_html=True)
        clock = command_center__utc(state['clock_utc'])
        for berth in range(1, config['berths'] + 1):
            owner = next((s for s in active if s['berth_id'] == berth), None)
            command_center__st.markdown(f'**Berth {berth:02d} status**')
            if owner:
                start = command_center__utc(owner['start_utc'])
                end = command_center__utc(owner['predicted_completion_utc'])
                elapsed = (clock - start).total_seconds()
                estimate = max(1.0, (end - start).total_seconds())
                command_center__st.caption(f'{owner['vessel_id']} · Cranes {', '.join(map(str, owner['crane_ids']))}')
                command_center__st.progress(min(1.0, max(0.0, elapsed / estimate)))
                command_center__st.caption('Time vs handling estimate · ' + ('OVERRUN: resources retained' if clock > end else 'Handling in progress'))
            else:
                command_center__st.caption('Berth empty')
                command_center__st.progress(0.0)
        command_center__st.markdown('<div class="panel-divider"></div><div class="subheading">YARD STORAGE CAPACITIES</div>', unsafe_allow_html=True)
        for column, label in zip(command_center__st.columns(3), ['Block A', 'Block B', 'Block C']):
            column.markdown(f'<div class="storage"><b>—</b><div>{label}</div><small>Not modeled</small></div>', unsafe_allow_html=True)
        command_center__st.caption(f'{len(state['occupied_cranes'])}/{config['cranes']} cranes committed · released only on observed completion')

    def command_center__gate_panel(state, case_folder, readiness):
        command_center__heading('LAND-SIDE: GATE ACCESS', 3, command_center__G)
        inspection = command_center__st.session_state.get('latest_gate_inspection')
        if inspection:
            plate_count = str(inspection['plates_read']) if inspection.get('plate_recognition_available', True) else 'not available'
            command_center__st.caption(f'Last image inspection: {inspection['images_processed']} images · {inspection['container_ids_read']} container IDs read · license plates: {plate_count} · {inspection.get('data_status', 'synthetic')}')
            command_center__st.caption('Open Workspace → Gate inspection review to inspect the saved images and gate decisions.')
        requests = state['gate_requests']
        current = max(requests, key=lambda g: g.get('last_update_utc', g['requested_utc'])) if requests else None
        status = command_center__STATUSES.get(current['status'], current['status']) if current else 'No linked gate request'
        color = command_center__G if current and current['status'] == 'simulated_served' else command_center__A
        command_center__st.markdown(f'<div class="camera"><div class="mono">SIMULATED WORKFLOW · NOT LIVE CCTV</div><svg viewBox="0 0 260 90"><path d="M110 72 V32 H190" stroke="{color}" stroke-width="6" fill="none"/><path d="M100 77 H123" stroke="{color}" stroke-width="5"/></svg><div class="gate-label" style="color:{color}">{command_center__esc(status.upper())}</div></div>', unsafe_allow_html=True)
        command_center__st.markdown(f'<div class="identity"><div><span class="mono muted">VEHICLE PLATE</span><br><b>Not supplied</b></div><div><span class="mono muted">REQUEST / VOYAGE</span><br><b style="color:{command_center__C}">{command_center__esc(current['request_id'] if current else 'Unlinked')}</b></div></div>', unsafe_allow_html=True)
        if current:
            command_center__st.caption(f'{current.get('voyage_id') or 'No trusted voyage mapping'} · {current.get('evidence_status') or 'Unverified evidence'}')
        command_center__st.caption(f'Verified OCR recovery: {readiness.get('module3_verified_recovery', 0):.2%} / {readiness.get('module3_required_recovery', 0.75):.0%} minimum')
        profile = readiness.get('module3_manual_review_retest', {})
        if profile:
            command_center__st.caption(f'Optional voting profile: {profile['pooled_recovery']:.2%} overall on 121 uncropped images (re-test); final 81: {profile['final81_recovery']:.2%}. Strict cohort gate unmet; manual review only.')
        command_center__st.markdown('<div class="panel-divider"></div><div class="subheading">GATE VALIDATION FEED</div>', unsafe_allow_html=True)
        events = [e for e in command_center__events_through(case_folder, state['clock_utc'], 1000) if e['kind'].startswith('gate_')][:6]
        lines = []
        for event in events:
            label = event['kind'].replace('_', ' ').upper()
            reference = event['payload'].get('request_id', '')
            lines.append(f'<div><span class="muted">[{command_center__utc(event['clock_utc']).strftime('%H:%M')}]</span> {command_center__esc(label)} {command_center__esc(reference)}</div>')
        command_center__st.markdown('<div class="feed mono">' + (''.join(lines) or '<span class="muted">No gate workflow events available at this clock.</span>') + '</div>', unsafe_allow_html=True)
        command_center__st.caption('OCR inference latency: not measured · physical gate clearance disabled')

    def command_center__format_metric(value, unit):
        if value is None:
            return unit if unit in {'Not measured', 'Not modeled'} else 'Not available'
        if unit == 'USD':
            return f'${value:,.0f}'
        if unit == '%':
            return f'{value * 100:.1f}%'
        if unit == 'h':
            return f'{value:,.2f} h'
        return f'{value:,.0f}'

    @command_center__st.dialog('AI vs FIFO benchmark', width='large')
    def command_center__benchmark_dialog(experiment, scenario, model, budget, request_id):
        command_center__st.markdown('### BENCHMARK: AI vs. FIFO')
        advanced = command_center__st.expander('Benchmark settings', expanded=False)
        version = advanced.selectbox('Scheduler version', ['Revised GA (v2)', 'Original GA (v1)'], key='benchmark_version_' + request_id)
        scheduler = 'non_delay_ga_v2' if version.startswith('Revised') else 'original_ga'
        key = 'benchmark_' + request_id + '_' + scheduler
        inspect_images = advanced.checkbox('Include Module 3 image inspection', value=True, key='include_inspection_' + request_id)
        image_source = advanced.selectbox('Inspection image source', ['Provided container dataset (TRUDI)', 'Synthetic paired gate scenes'], key='inspection_source_' + request_id)
        source = 'trudi' if image_source.startswith('Provided') else 'synthetic'
        command_center__st.caption('Same arrivals and handling world for both policies. A running comparison finishes and is audited even if the selected time budget expires. Image review runs afterward.')
        if key not in command_center__st.session_state:
            progress = command_center__st.progress(0.0, text='Preparing paired execution')
            try:
                with command_center__st.spinner('Executing both policies and checking resource continuity…'):
                    callback = lambda fraction, message: progress.progress(fraction, text=message)
                    if isinstance(budget, int):
                        report = command_center__run_timed_benchmark(experiment, scenario, model, budget, experiment.parent / 'dashboard_benchmarks', callback, scheduler=scheduler)
                    else:
                        report = command_center__run_benchmark(experiment, scenario, model, budget, experiment.parent / 'dashboard_benchmarks', callback, scheduler=scheduler)
                command_center__st.session_state[key] = report
            except Exception as error:
                command_center__st.error(f'Benchmark did not complete: {error}')
                return
        report = command_center__st.session_state[key]
        base = report['results']['fifo']['metrics']
        candidate = report['results']['ga']['metrics']
        if report.get('duration_seconds'):
            command_center__st.caption(f'{report['duration_seconds']}s budget · {report['elapsed_seconds']:.1f}s actual execution · {report['completed_pairs']} completed pair(s). Showing the last completed pair, not the best run.')
        rows = command_center__comparison_rows(base, candidate)
        body = []
        for row in rows:
            gain = row['gain']
            change = '—' if gain is None else f'{gain:+.1f}%'
            color = command_center__M if gain is None else command_center__G if gain >= 0 else '#ffad76'
            body.append(f'<tr><td>{command_center__esc(row['metric'])}</td><td>{command_center__esc(command_center__format_metric(row['baseline'], row['unit']))}</td><td style="color:{command_center__C}">{command_center__esc(command_center__format_metric(row['candidate'], row['unit']))}</td><td style="color:{color}">{change}</td></tr>')
        command_center__st.markdown('<table class="benchmark-table"><thead><tr><th>Performance metric</th><th>FIFO baseline</th><th>Edge AI / GA</th><th>Benefit vs FIFO</th></tr></thead><tbody>' + ''.join(body) + '</tbody></table>', unsafe_allow_html=True)
        if inspect_images:
            from module4.gate_inspection import run_inspection, render_review
            inspection_key = 'inspection_' + request_id + '_' + source
            inspection_folder = experiment.parent / 'dashboard_benchmarks' / ('inspection_' + request_id + '_' + source)
            if inspection_key not in command_center__st.session_state:
                live = command_center__st.empty()

                def show_counts(summary):
                    live.info(f'Module 3: {summary['images_processed']}/{summary['selected_images']} images · {summary['container_ids_read']} container IDs read · {summary['plates_read']} plates read')
                try:
                    with command_center__st.spinner('Detecting and reading the gate inspection images…'):
                        inspection = run_inspection(inspection_folder, limit=121 if source == 'trudi' else 6, progress=show_counts, source=source)
                    command_center__st.session_state[inspection_key] = inspection
                    live.empty()
                except Exception as error:
                    command_center__st.error(str(error))
                    return
            inspection = command_center__st.session_state[inspection_key]
            command_center__st.session_state['latest_gate_inspection'] = inspection
            report['gate_inspection'] = inspection
            report['gate_inspection_folder'] = str(inspection_folder.resolve())
            if report.get('output_path'):
                (command_center__Path(report['output_path']) / 'benchmark.json').write_text(command_center__json.dumps(report, indent=2), encoding='utf-8')
                if report.get('duration_seconds'):
                    from module4.benchmark_history import save
                    save(report)
            if command_center__st.checkbox('View detected images and verify gate access', key='show_inspection_' + request_id):
                render_review(inspection, inspection_folder, request_id)
        command_center__st.download_button('Download benchmark report', command_center__json.dumps(report, indent=2), file_name='paired_benchmark.json', mime='application/json')
        if command_center__st.button('CLOSE & RESUME OPERATIONS', type='primary', use_container_width=True):
            command_center__st.session_state.command_playing = True
            command_center__st.rerun()

    def command_center__render(folder, protocol, scenario, readiness):
        command_center__st.sidebar.caption('Replay scheduler: ' + protocol.get('scheduler', 'original_ga_v1'))
        choices = command_center__case_choices(folder, scenario)
        if not choices:
            command_center__st.info('No saved state is available yet.')
            return
        default = choices.index('historical_ga_iTransformer') if 'historical_ga_iTransformer' in choices else len(choices) - 1
        with command_center__st.sidebar.expander('Scheduling details', expanded=False):
            case = command_center__st.selectbox('Policy / arrival model', choices, index=default, format_func=lambda x: command_center__LABELS.get(x, x), key='command_case_' + scenario)
        case_folder = folder / 'cases' / case
        times = command_center__frame_times(case_folder)
        if not times:
            command_center__st.info('Waiting for simulation state.')
            return
        key = 'command_frame_' + folder.name + '_' + case
        if key not in command_center__st.session_state:
            command_center__st.session_state[key] = 0
        if 'command_playing' not in command_center__st.session_state:
            command_center__st.session_state.command_playing = True
        command_center__st.markdown('<div class="command-title">ϟ SMART PORT OPERATIONS DASHBOARD</div><div class="command-subtitle">Edge AI Digital Twin Runtime · <span>● CONNECTED TO LOCAL SIMULATION</span></div>', unsafe_allow_html=True)
        left, middle, right = command_center__st.columns(3)
        with left.container(border=True, height=132):
            command_center__box(('OPTIMIZED PLAN' if 'ga' in case else 'FIFO PLAN') + ' REPLAY', 'cyan')
            command_center__st.caption('Recorded closed-loop execution · ' + ('PLAYING' if command_center__st.session_state.command_playing else 'PAUSED'))
        with middle.container(border=True, height=132):
            speed = command_center__st.slider('SIMULATION REPLAY SPEED', 0.2, 3.0, 1.0, 0.1, format='%.1fx', key='replay_speed', help='1× advances one saved frame per second. Playback speed does not alter benchmark execution results.')
        with right.container(border=True, height=132):
            a, b = command_center__st.columns(2)
            if a.button('Ⅱ PAUSE' if command_center__st.session_state.command_playing else '▶ PLAY', use_container_width=True):
                command_center__st.session_state.command_playing = not command_center__st.session_state.command_playing
                command_center__st.rerun()
            if b.button('↶ RESTART', use_container_width=True):
                command_center__st.session_state[key] = 0
                command_center__st.rerun()
            a, b = command_center__st.columns([1, 1.25])
            budget = a.selectbox('Benchmark duration', [30, 60, 90], format_func=lambda value: f'{value}s benchmark', label_visibility='collapsed', help='Real execution budget. The final comparison may finish after the selected time; image review follows.')
            run = b.button('RUN BENCHMARK', type='primary', use_container_width=True)
            if run:
                command_center__st.session_state.command_playing = False
        model = (case.removeprefix('historical_ga_') if case.startswith('historical_ga_') else 'iTransformer') if scenario == 'historical' else 'synthetic_eta_fixture'

        @command_center__st.fragment(run_every=1 / speed if command_center__st.session_state.command_playing else None)
        def panels():
            if command_center__st.session_state.command_playing:
                command_center__st.session_state[key] = min(len(times) - 1, command_center__st.session_state[key] + 1)
                if command_center__st.session_state[key] == len(times) - 1:
                    command_center__st.session_state.command_playing = False
                    command_center__st.rerun()
            state = command_center__state_at(case_folder, times[command_center__st.session_state[key]])
            hours = (command_center__utc(state['clock_utc']) - command_center__utc(times[0])).total_seconds() / 3600
            waiting = sum((s['status'] == 'waiting' for s in state['ships']))
            command_center__st.caption(f'Simulation hour {hours:,.1f} h · {command_center__utc(state['clock_utc']).strftime('%d %b %Y %H:%M UTC')} · Water-side: {waiting} queued · Gate latency: not measured')
            command_center__st.progress(command_center__st.session_state[key] / max(1, len(times) - 1))
            water, yard, gate = command_center__st.columns(3, gap='medium')
            with water.container(border=True, height=630):
                command_center__water_panel(state, case_folder, protocol['config'])
            with yard.container(border=True, height=630):
                command_center__yard_panel(state, protocol['config'])
            with gate.container(border=True, height=630):
                command_center__gate_panel(state, case_folder, readiness)
        panels()
        if run:
            import uuid
            command_center__benchmark_dialog(folder, scenario, model, budget, str(uuid.uuid4()))
    _compat.publish('module4.command_center', globals())
    import argparse as demo__argparse
    from datetime import datetime as demo__datetime, timezone as demo__timezone, timedelta as demo__timedelta
    import hashlib as demo__hashlib
    import json as demo__json
    from pathlib import Path as demo__Path
    import sys as demo__sys
    import uuid as demo__uuid
    from module4.store import Store as demo__Store
    from module4.optimizer import optimize as demo__optimize, Config as demo__Config
    demo__ROOT = demo__Path(str(_root / 'module4\\demo.py')).resolve().parents[1]

    def demo__run(out):
        out = demo__Path(out)
        out.mkdir(parents=True, exist_ok=True)
        database = out / 'port.db'
        if database.exists():
            raise FileExistsError('Use a new output directory to preserve prior runs')
        store = demo__Store(database)
        artifacts = []
        source = demo__ROOT / 'module1/outputs/pilot_18days_v1/module4_prediction_preview.csv'
        study = demo__ROOT / 'module1/outputs/two_month_future_time_v1'
        if (study / 'study_status.json').exists() and (study / 'models/inference_verified.json').exists():
            if demo__json.loads(_compat.read_text(study / 'study_status.json'))['status'] == 'complete' and demo__json.loads(_compat.read_text(study / 'models/inference_verified.json'))['status'] == 'passed':
                source = study / 'models/module4_prediction_preview.csv'
        native_rows = store.import_module1_csv(source)
        artifacts.append(dict(module=1, path=str(source), sha256=demo__hashlib.sha256(_compat.read_bytes(source)).hexdigest(), rows=native_rows))
        gate_path = demo__ROOT / 'module3/outputs/gate_ensemble_integrated_smoke/verification.json'
        store.gate(demo__json.loads(_compat.read_text(gate_path)))
        artifacts.append(dict(module=3, path=str(gate_path), sha256=demo__hashlib.sha256(_compat.read_bytes(gate_path)).hexdigest(), status='Unconfirmed actual prototype output; no fabricated voyage join'))
        module2 = demo__ROOT / 'datasets/mod2/module2/module2'
        demo__sys.path.insert(0, str(module2))
        import numpy as np
        import pandas as pd
        from sklearn.model_selection import train_test_split
        from smartport_m2.handling_model import HandlingTimeModel
        from smartport_m2.generate_workload import generate_scenario, TARGET
        training_path = module2 / 'outputs/data/vessel_calls_synthetic.csv'
        if not training_path.exists():
            training_path = module2 / 'data/vessel_calls_synthetic.csv'
        frame = pd.read_csv(training_path)
        indices, _ = train_test_split(frame.index, test_size=0.3, random_state=42)
        model = HandlingTimeModel().fit(frame.loc[indices], frame.loc[indices, TARGET])
        scenario = generate_scenario(8, 1.5, np.random.default_rng(2026111807))
        handling = {k: model.predict_for_cranes(scenario, k) for k in (2, 3, 4)}
        artifacts.append(dict(module=2, path=str(training_path), sha256=demo__hashlib.sha256(_compat.read_bytes(training_path)).hexdigest(), backend=model.backend, training_rows=len(indices), evidence_status='synthetic_training_and_workload'))
        now = demo__datetime(2023, 1, 20, 12, tzinfo=demo__timezone.utc)
        for index, row in scenario.iterrows():
            vessel = f'DEMO-V{index + 1}'
            voyage = f'DEMO-CALL{index + 1}'
            arrival = now + demo__timedelta(hours=float(row['arrival_h']))
            common = dict(vessel_id=vessel, voyage_id=voyage, observed_utc=now.isoformat(), evidence_status='synthetic_integration_fixture')
            store.prediction(common | dict(event_id='demo-arrival-' + str(index), model='iTransformer', model_version='interface_fixture_not_neural_inference', eta_utc=arrival.isoformat(), rta_min=float(row['arrival_h']) * 60))
            store.handling(common | dict(event_id='demo-handling-' + str(index), model=model.backend, handling_h_by_cranes={str(k): float(handling[k][index]) for k in handling}, demurrage_usd_per_h=float(row['demurrage_rate']), compatible_berths=[1] if index == 0 else [1, 2]))
            container = f'DEMO-CONTAINER-{index + 1}'
            store.manifest(container, voyage, 'synthetic')
            store.gate(dict(gate_event_id=f'demo-pickup-{index}', gate_event_timestamp_utc=now.isoformat(), container_id=container, decision='synthetic_authorized', evidence_status='synthetic'))
        snapshot = store.snapshot(now.isoformat())
        config = demo__Config(max_wait_h=96.0)
        result = demo__optimize(snapshot, config)
        run_id = str(demo__uuid.uuid4())
        store.save_run(run_id, snapshot, result)
        payload = dict(run_id=run_id, data_status='synthetic_integration_demonstration', source_artifacts=artifacts, historical_native_predictions_imported=native_rows, synthetic_planning_voyages=len(snapshot['jobs']), artificial_cross_dataset_identity_matching=False, as_of_utc=now.isoformat(), result=result, limitations=['Native AIS and gate records lack a shared trusted voyage manifest and remain unlinked.', 'Planning arrivals are synthetic interface fixtures, not Module 1 forecast accuracy evidence.', 'Module 2 workloads, demurrage, crane productivity and gate service times are synthetic assumptions.', 'Reported changes are predicted planning objectives, not measured real-port efficiency.'])
        (out / 'demo_result.json').write_text(demo__json.dumps(payload, indent=2, allow_nan=False))
        (out / 'snapshot.json').write_text(demo__json.dumps(snapshot, indent=2, allow_nan=False))
        store.close()
        print(demo__json.dumps(dict(status=result['status'], database=str(database.resolve()), run_id=run_id, planning_voyages=len(snapshot['jobs']), source_artifacts=len(artifacts), recommended_metrics=result.get('recommended', {}).get('metrics'), fifo_metrics=result.get('fifo_baseline', {}).get('metrics')), indent=2))
        return payload

    def demo__cli():
        demo__parser = demo__argparse.ArgumentParser()
        demo__parser.add_argument('--out', type=demo__Path, default=demo__ROOT / 'module4/outputs/demo_v1')
        demo__run(demo__parser.parse_args().out)
    _compat.publish('module4.demo', globals())
    from datetime import datetime as gate_inspection__datetime, timezone as gate_inspection__timezone
    import hashlib as gate_inspection__hashlib
    import json as gate_inspection__json
    from pathlib import Path as gate_inspection__Path
    import subprocess as gate_inspection__subprocess
    import sys as gate_inspection__sys
    import streamlit as gate_inspection__st
    from PIL import Image as gate_inspection__Image
    gate_inspection__ROOT = gate_inspection__Path(str(_root / 'module4\\gate_inspection.py')).resolve().parents[1]
    gate_inspection__LABELS = {'eligible_manual_check': 'Eligible', 'not_allowed': 'Not Allowed', 'manual_review': 'Pending / manual review', 'processing_error': 'Processing error / manual review'}

    def gate_inspection__show_crop(target, path, caption):
        with gate_inspection__Image.open(path) as image:
            width = max(20, min(420, int(340 * image.width / image.height)))
        target.image(path, caption=caption, width=width)

    def gate_inspection__run_inspection(out, limit=121, progress=None, source='trudi'):
        out = gate_inspection__Path(out)
        out.mkdir(parents=True, exist_ok=True)
        command = [gate_inspection__sys.executable, str(gate_inspection__ROOT / 'module3/run_gate_inspection_batch.py'), '--out', str(out), '--limit', str(limit), '--source', source]
        with (out / 'runtime.log').open('w', encoding='utf-8') as log:
            process = gate_inspection__subprocess.Popen(_compat.command(command), cwd=gate_inspection__ROOT, stdout=gate_inspection__subprocess.PIPE, stderr=log, text=True)
            for line in process.stdout:
                log.write(line)
                log.flush()
                try:
                    record = gate_inspection__json.loads(line)
                except ValueError:
                    continue
                if progress:
                    progress(record)
            if process.wait():
                raise RuntimeError('Image inspection failed; see ' + str(out / 'runtime.log'))
        result = gate_inspection__json.loads(_compat.read_text(out / 'inspection.json'))
        (gate_inspection__ROOT / 'module4/outputs/latest_gate_inspection.json').write_text(gate_inspection__json.dumps(dict(folder=str(out.resolve()), report=str((out / 'inspection.json').resolve())), indent=2), encoding='utf-8')
        return result

    def gate_inspection__render_saved():
        gate_inspection__st.title('Module 3 · Gate inspection review')
        index = gate_inspection__ROOT / 'module4/outputs/latest_gate_inspection.json'
        if not index.exists():
            gate_inspection__st.info('Run a benchmark with Module 3 image inspection enabled to create the image review list.')
            return
        saved = gate_inspection__json.loads(_compat.read_text(index))
        report = gate_inspection__json.loads(_compat.read_text(gate_inspection__Path(saved['report'])))
        gate_inspection__render_summary(report)
        gate_inspection__render_review(report, saved['folder'], 'saved_gate_inspection')

    def gate_inspection__render_summary(report):
        columns = gate_inspection__st.columns(4)
        for column, label, key in zip(columns, ['Images processed', 'Container ID candidates', 'License plates read', 'Plate regions detected'], ['images_processed', 'container_ids_read', 'plates_read', 'plate_regions_detected']):
            column.metric(label, 'Not available' if key in {'plates_read', 'plate_regions_detected'} and report.get('plate_recognition_available') is False else report[key])
        if report.get('data_status') == 'real_TRUDI_images':
            gate_inspection__st.caption('Original TRUDI images with preserved OCR predictions. Demo bookings and assigned plates are fictional; no physical pairing or real port authority is verified. Counts are per image, not unique containers.')
            if report.get('authorization_scope'):
                for column, label, field in zip(gate_inspection__st.columns(3), ['Eligible', 'Not Allowed', 'Images needing transcription'], ['eligible_manual_check', 'not_allowed', 'manual_review']):
                    column.metric(label, report.get(field, 0))
                manifest = gate_inspection__Path(report.get('demo_manifest_json', gate_inspection__ROOT / 'datasets/mod3/trudi_demo_manifest_v1/manifest.json'))
                if manifest.exists():
                    gate_inspection__st.download_button('Download demo port manifest and assigned plates', _compat.read_bytes(manifest), file_name='demo_port_manifest.json', mime='application/json')
        else:
            gate_inspection__st.caption('Actual OCR outputs from synthetic images. Read counts are per image, not unique vehicles. This batch is separate from vessel simulation; a booking match does not open a physical gate.')

    def gate_inspection__render_review(report, folder, key):
        gate_inspection__st.markdown('#### Module 3 · Manual gate verification')
        choice = gate_inspection__st.selectbox('Inspection filter', ['All', *gate_inspection__LABELS.values()], key='inspection_filter_' + key)
        rows = [r for r in report['rows'] if r['status'] in gate_inspection__LABELS and (choice == 'All' or gate_inspection__LABELS[r['status']] == choice)]
        if not rows:
            gate_inspection__st.info('No images in this category.')
            return
        log = gate_inspection__Path(folder) / 'manual_reviews.jsonl'
        saved = {}
        if log.exists():
            for line in _compat.read_text(log, encoding='utf-8').splitlines():
                review = gate_inspection__json.loads(line)
                saved[review['sample_id']] = review
        gate_inspection__st.dataframe([dict(Image=r['sample_id'], Container=', '.join(r['container_ids']) or 'No complete code recovered', Recognition=r.get('recognition_status', 'OCR result'), Plate=', '.join(r['plates']) or r.get('plate_status', 'Unreadable'), Assessment=gate_inspection__LABELS[r['status']], Reason=r['reason'], Manual=saved.get(r['sample_id'], {}).get('decision', 'Pending')) for r in rows], hide_index=True, use_container_width=True)
        if gate_inspection__st.checkbox('Show image gallery', value=True, key='inspection_gallery_' + key):
            gallery = [dict(image=c['image'], sample_id=r['sample_id'], code=c['code'], status=next((a['status'] for a in r.get('container_assessments', []) if a['container_id'] == c['code']), r['status'])) for r in rows for c in r.get('ocr_crops', [])]
            if not gallery and report.get('data_status') != 'real_TRUDI_images':
                gallery = [dict(r, code=', '.join(r['container_ids'])) for r in rows]
            gate_inspection__st.caption('Cropped OCR container-number regions · text shown is the unconfirmed OCR read.')
            page = gate_inspection__st.number_input('Gallery page (12 OCR crops per page)', min_value=1, max_value=max(1, (len(gallery) + 11) // 12), value=1, key='gallery_page_' + key)
            visible = gallery[(page - 1) * 12:page * 12]
            for offset in range(0, len(visible), 2):
                for column, item in zip(gate_inspection__st.columns(2), visible[offset:offset + 2]):
                    gate_inspection__show_crop(column, item['image'], item['code'] + ' · ' + item['sample_id'] + ' · ' + gate_inspection__LABELS[item['status']])
            if not gallery:
                gate_inspection__st.info('No mapped OCR number crops in this selection. Full photographs remain available below.')
        selected = gate_inspection__st.selectbox('Image to inspect', [r['sample_id'] for r in rows], key='inspection_image_' + key)
        row = next((r for r in rows if r['sample_id'] == selected))
        for crop in row.get('ocr_crops', []):
            gate_inspection__show_crop(gate_inspection__st, crop['image'], 'OCR read: ' + crop['code'])
        with gate_inspection__st.expander('Full original photograph for context'):
            gate_inspection__st.image(row['image'], caption=selected + ' · ' + report.get('data_status', 'synthetic'))
        gate_inspection__st.write('Container IDs:', ', '.join(row['container_ids']) or 'Unreadable')
        gate_inspection__st.write('License plates:', ', '.join(row['plates']) or ('Not available in this review' if report.get('plate_recognition_available') is False else 'Unreadable'))
        gate_inspection__st.warning(gate_inspection__LABELS[row['status']] + ' · ' + row['reason'])
        pair = None
        manual_code = ''
        manual_plate = ''
        if row.get('demo_manifest_database'):
            gate_inspection__st.info('Demo manifest only: assigned plates are fictional. Enter a plate supplied by an operator to check the booking; this does not prove physical truck/container association.')
            gate_inspection__st.dataframe(row['container_assessments'], hide_index=True)
            manual_code = gate_inspection__st.text_input('Container number for manual booking check', value=(row['container_ids'] or [''])[0], key='pair_container_' + key + '_' + selected)
            manual_plate = gate_inspection__st.text_input('Manual truck plate (not image OCR)', key='pair_plate_' + key + '_' + selected)
            pair_key = 'checked_pair_' + key + '_' + selected
            if gate_inspection__st.button('Verify demo container–plate booking', key='verify_pair_' + key, disabled=not manual_code.strip() or not manual_plate.strip()):
                completed = gate_inspection__subprocess.run(_compat.command([gate_inspection__sys.executable, str(gate_inspection__ROOT / 'module3/trudi_demo_manifest.py'), '--container', manual_code, '--plate', manual_plate]), cwd=gate_inspection__ROOT, capture_output=True, text=True)
                if completed.returncode:
                    gate_inspection__st.error('Booking check failed: ' + completed.stderr[-1000:])
                else:
                    gate_inspection__st.session_state[pair_key] = dict(container=manual_code, plate=manual_plate, result=gate_inspection__json.loads(completed.stdout))
            checked = gate_inspection__st.session_state.get(pair_key)
            if checked and checked['container'] == manual_code and (checked['plate'] == manual_plate):
                pair = checked['result']
                if pair['manifest_match']:
                    gate_inspection__st.success('Demo booking pair matches. Operator review still required.')
                else:
                    gate_inspection__st.error('Demo booking does not allow this pair: ' + pair['reason'])
        if row.get('verification_path'):
            evidence = gate_inspection__json.loads(_compat.read_text(gate_inspection__Path(row['verification_path'])))
            with gate_inspection__st.expander('Manifest evidence and image/model provenance'):
                gate_inspection__st.json(evidence)
        elif row.get('prediction_path'):
            with gate_inspection__st.expander('Preserved OCR prediction and provenance'):
                gate_inspection__st.json(gate_inspection__json.loads(_compat.read_text(gate_inspection__Path(row['prediction_path']))))
        decision = gate_inspection__st.selectbox('Manual simulation decision', ['Pending', 'Allow in simulation', 'Hold / not allowed'], key='manual_decision_' + key + '_' + selected)
        reviewer = gate_inspection__st.text_input('Reviewer name / ID', key='manual_reviewer_' + key)
        notes = gate_inspection__st.text_area('Inspection notes', key='manual_notes_' + key + '_' + selected)
        override = decision == 'Allow in simulation' and row['status'] != 'eligible_manual_check'
        if override:
            gate_inspection__st.info('Explain why you are overriding a mismatch, unreadable image or processing error.')
        pair_blocked = bool(row.get('demo_manifest_database')) and decision == 'Allow in simulation' and (not (pair and pair['manifest_match']))
        if pair_blocked:
            gate_inspection__st.info('A matching demo container–plate booking is required before Allow in simulation can be saved.')
        if gate_inspection__st.button('Save manual verification', key='save_review_' + key, disabled=decision == 'Pending' or not reviewer.strip() or (override and (not notes.strip())) or pair_blocked):
            record = dict(sample_id=selected, image_sha256=row.get('image_sha256'), decision=decision, reviewer=reviewer.strip(), notes=notes, reviewed_utc=gate_inspection__datetime.now(gate_inspection__timezone.utc).isoformat(), data_status=report.get('data_status', 'synthetic'), automatic_clearance=False, manual_container=manual_code, manual_plate=manual_plate, demo_pair_check=pair, physical_pairing_verified=False, inspection_sha256=gate_inspection__hashlib.sha256(_compat.read_bytes(gate_inspection__Path(folder) / 'inspection.json')).hexdigest())
            with (gate_inspection__Path(folder) / 'manual_reviews.jsonl').open('a', encoding='utf-8') as stream:
                stream.write(gate_inspection__json.dumps(record) + '\n')
            gate_inspection__st.success('Manual decision saved for ' + (manual_code or selected) + ' in this simulation; no physical gate command issued.')
        if log.exists():
            gate_inspection__st.download_button('Download manual verification log', _compat.read_bytes(log), file_name='manual_gate_reviews.jsonl', key='download_reviews_' + key)
    _compat.publish('module4.gate_inspection', globals())
    import json as gate_recognition_view__json
    from datetime import datetime as gate_recognition_view__datetime, timezone as gate_recognition_view__timezone
    from pathlib import Path as gate_recognition_view__Path
    import subprocess as gate_recognition_view__subprocess
    import sys as gate_recognition_view__sys
    from uuid import uuid4 as gate_recognition_view__uuid4
    import streamlit as gate_recognition_view__st
    gate_recognition_view__ROOT = gate_recognition_view__Path(str(_root / 'module4\\gate_recognition_view.py')).resolve().parents[1]

    def gate_recognition_view__render():
        gate_recognition_view__st.title('Gate recognition')
        gate_recognition_view__st.caption('Local YOLOv8 detection, container OCR, plate OCR and optional SQLite manifest comparison.')
        gate_recognition_view__st.info('Upload a scene containing the container and truck plate. A separate plate view may belong to the same passage, but physical association remains unverified. Real paired-dataset validation is pending.')
        dataset = gate_recognition_view__ROOT / 'datasets/mod3/synthetic_gate_pairs_v1'
        use_fixture = gate_recognition_view__st.checkbox('Use the linked synthetic gate-inspection dataset', value=False)
        sample = None
        if use_fixture:
            if not (dataset / 'samples.json').exists():
                gate_recognition_view__st.warning('Build the synthetic paired dataset first.')
                return
            samples = gate_recognition_view__json.loads(_compat.read_text(dataset / 'samples.json'))
            selected = gate_recognition_view__st.selectbox('Synthetic test scene', [r['sample_id'] for r in samples if r['split'] == 'test'])
            sample = next((r for r in samples if r['sample_id'] == selected))
            gate_recognition_view__st.image(str(dataset / sample['image']), caption='Synthetic scene — fictional plate and container pairing')
            gate_recognition_view__st.caption('The reference labels below are not passed to the recognition models.')
            with gate_recognition_view__st.expander('Ground truth for inspection evaluation'):
                gate_recognition_view__st.json({k: sample[k] for k in ['container_id', 'truck_plate', 'booked_truck_plate', 'scenario', 'expected_manifest_reason']})
        image = gate_recognition_view__st.file_uploader('Container / truck scene', type=['jpg', 'jpeg', 'png'], key='gate_scene')
        plate = gate_recognition_view__st.file_uploader('Optional separate plate scene', type=['jpg', 'jpeg', 'png'], key='gate_plate_scene')
        gate = gate_recognition_view__st.text_input('Gate ID', value='gate-01')
        event = gate_recognition_view__st.text_input('Capture timestamp with timezone', value=gate_recognition_view__datetime.now(gate_recognition_view__timezone.utc).isoformat(), key='gate_capture_time')
        manifest = gate_recognition_view__st.text_input('Optional local SQLite manifest path')
        if sample:
            gate = sample['gate_id']
            event = sample['event_utc']
            manifest = str(dataset / 'manifest.sqlite')
            gate_recognition_view__st.caption(f'Synthetic capture: {gate} · {event}; synthetic manifest selected.')
        if gate_recognition_view__st.button('Recognize container and plate', disabled=image is None and sample is None or not gate.strip()):
            folder = gate_recognition_view__ROOT / 'module3/outputs/interactive_gate' / str(gate_recognition_view__uuid4())
            folder.mkdir(parents=True)
            if sample:
                source = dataset / sample['image']
            else:
                source = folder / ('scene' + gate_recognition_view__Path(image.name).suffix.lower())
                source.write_bytes(image.getvalue())
            command = [gate_recognition_view__sys.executable, str(gate_recognition_view__ROOT / 'module3/run_paired_gate.py'), '--image', str(source), '--out', str(folder), '--gate-id', gate, '--event-utc', event, '--database', str(gate_recognition_view__ROOT / 'module4/outputs/gate_recognition.db')]
            if plate and (not sample):
                second = folder / ('plate_scene' + gate_recognition_view__Path(plate.name).suffix.lower())
                second.write_bytes(plate.getvalue())
                command.extend(['--plate-scene', str(second)])
            if manifest:
                command.extend(['--manifest-db', manifest])
            with gate_recognition_view__st.spinner('Running local inference; dense images can take several minutes.'):
                completed = gate_recognition_view__subprocess.run(_compat.command(command), cwd=gate_recognition_view__ROOT, capture_output=True, text=True)
            if completed.returncode:
                gate_recognition_view__st.error('Recognition failed; inspect the diagnostic output.')
                gate_recognition_view__st.code(completed.stderr[-6000:])
            else:
                gate_recognition_view__st.session_state['gate_recognition_result'] = str(folder / 'verification.json')
        path = gate_recognition_view__st.session_state.get('gate_recognition_result')
        if path:
            result = gate_recognition_view__json.loads(_compat.read_text(gate_recognition_view__Path(path)))
            gate_recognition_view__st.warning('Manual review required — no automatic clearance.')
            gate_recognition_view__st.write('Container candidates:', result['container_id_candidates'])
            gate_recognition_view__st.write('Plate candidates:', result['vehicle_registration_candidates'])
            gate_recognition_view__st.write('Other plate suggestions:', result['plate_unconfirmed_suggestions'])
            gate_recognition_view__st.caption(f'Measured local processing time: {result['processing_seconds']:.1f} seconds. Physical truck/container association: unverified.')
            if result.get('manifest_verification'):
                gate_recognition_view__st.json(result['manifest_verification'])
            gate_recognition_view__st.download_button('Download recognition evidence', _compat.read_bytes(gate_recognition_view__Path(path)), file_name='gate_verification.json', mime='application/json')
    _compat.publish('module4.gate_recognition_view', globals())
    import argparse as ingest__argparse
    import json as ingest__json
    from pathlib import Path as ingest__Path
    from module4.store import Store as ingest__Store
    from module4.adapters import research_gate_event as ingest__research_gate_event

    def ingest__main():
        parser = ingest__argparse.ArgumentParser()
        parser.add_argument('--db', type=ingest__Path, required=True)
        parser.add_argument('--module1-csv', type=ingest__Path)
        parser.add_argument('--verification-json', type=ingest__Path)
        parser.add_argument('--research-ocr', type=ingest__Path)
        parser.add_argument('--event-utc')
        parser.add_argument('--gate-id')
        args = parser.parse_args()
        if args.research_ocr and (not (args.event_utc and args.gate_id)):
            parser.error('Research OCR needs --event-utc and --gate-id')
        store = ingest__Store(args.db)
        counts = {}
        try:
            if args.module1_csv:
                counts['module1_inserted'] = store.import_module1_csv(args.module1_csv)
            if args.verification_json:
                counts['module3_inserted'] = store.gate(ingest__json.loads(_compat.read_text(args.verification_json)))
            if args.research_ocr:
                counts['research_ocr_inserted'] = store.gate(ingest__research_gate_event(args.research_ocr, args.event_utc, args.gate_id))
        finally:
            store.close()
        print(ingest__json.dumps(counts, indent=2))

    def ingest__cli():
        ingest__main()
    _compat.publish('module4.ingest', globals())
    import argparse as run_closed_loop__argparse
    import csv as run_closed_loop__csv
    from dataclasses import asdict as run_closed_loop__asdict
    from datetime import datetime as run_closed_loop__datetime, timezone as run_closed_loop__timezone, timedelta as run_closed_loop__timedelta
    from importlib.metadata import version as run_closed_loop__version
    import json as run_closed_loop__json
    from pathlib import Path as run_closed_loop__Path
    import shutil as run_closed_loop__shutil
    import sqlite3 as run_closed_loop__sqlite3
    import sys as run_closed_loop__sys
    from module4.closed_loop import ClosedLoop as run_closed_loop__ClosedLoop, LoopConfig as run_closed_loop__LoopConfig
    from module4.optimizer import Config as run_closed_loop__Config
    from module4.handling_bridge import ROOT as run_closed_loop__ROOT, MODULE2 as run_closed_loop__MODULE2, digest as run_closed_loop__digest
    from module4.store import utc as run_closed_loop__utc
    run_closed_loop__REPLAY = run_closed_loop__ROOT / 'module4/outputs/historical_replay_v2'
    run_closed_loop__ARRIVALS = run_closed_loop__ROOT / 'module1/outputs/two_month_future_time_v1/models/events_and_splits.csv'
    run_closed_loop__MODELS = ('iTransformer', 'LSTM', 'PatchTST')

    def run_closed_loop__write(path, payload):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(run_closed_loop__json.dumps(payload, indent=2, allow_nan=False), encoding='utf-8')

    def run_closed_loop__prepare_inputs():
        if run_closed_loop__json.loads(_compat.read_text(run_closed_loop__REPLAY / 'integrity_audit.json'))['status'] != 'passed':
            raise ValueError('Historical input replay is not audited')
        if str(run_closed_loop__MODULE2) not in run_closed_loop__sys.path:
            run_closed_loop__sys.path.insert(0, str(run_closed_loop__MODULE2))
        import joblib
        import numpy as np
        from smartport_m2.generate_workload import generate_scenario
        provenance = run_closed_loop__json.loads(_compat.read_text(run_closed_loop__REPLAY / 'handling_model_provenance.json'))
        if run_closed_loop__digest(run_closed_loop__REPLAY / 'handling_model.joblib') != provenance['model_sha256']:
            raise ValueError('Changed local handling model')
        model = joblib.load(run_closed_loop__REPLAY / 'handling_model.joblib')
        mappings = run_closed_loop__json.loads(_compat.read_text(run_closed_loop__REPLAY / 'workload_assignments.json'))
        mappings = sorted(mappings, key=lambda r: r['voyage_id'])
        with run_closed_loop__sqlite3.connect(run_closed_loop__REPLAY / 'port.db') as db:
            db.row_factory = run_closed_loop__sqlite3.Row
            forecasts = {name: [dict(voyage_id=r['voyage_id'], vessel_id=r['vessel_id'], event_id=r['event_id'], observed_utc=r['observed_utc'], eta_utc=r['eta_utc'], model=name) for r in db.execute('SELECT p.*,v.vessel_id FROM vessel_predictions p\n              JOIN voyages v ON v.voyage_id=p.voyage_id WHERE p.model=? ORDER BY observed_utc,event_id', (name,))] for name in run_closed_loop__MODELS}
            handling = [dict(voyage_id=r['voyage_id'], vessel_id=r['vessel_id'], observed_utc=r['observed_utc'], handling_h_by_cranes=run_closed_loop__json.loads(r['handling_json']), compatible_berths=run_closed_loop__json.loads(r['compatible_berths_json']), demurrage_usd_per_h=r['demurrage_rate'], evidence_status=r['evidence_status']) for r in db.execute('SELECT h.*,v.vessel_id FROM handling_predictions h\n               JOIN voyages v ON v.voyage_id=h.voyage_id ORDER BY h.voyage_id')]
        with run_closed_loop__ARRIVALS.open(newline='', encoding='utf-8-sig') as stream:
            metadata = {r['event_id']: r for r in run_closed_loop__csv.DictReader(stream)}
        arrivals = {}
        for mapping in mappings:
            event = mapping['voyage_id'].removeprefix('AIS:')
            record = metadata[event]
            if record['split'] != 'test':
                raise ValueError('Expected untouched model test-period proxy calls')
            arrivals[mapping['voyage_id']] = run_closed_loop__utc(record['arrival_upper_utc']).isoformat()
        generated = generate_scenario(len(mappings), 1.0, np.random.default_rng(2026111901))
        world = {}
        for i, mapping in enumerate(mappings):
            row = generated.iloc[i]
            if int(row['n_containers']) != mapping['n_containers_assumption'] or str(row['vessel_class']) != mapping['vessel_class_assumption']:
                raise ValueError('Synthetic workload reconstruction mismatch')
            world[mapping['voyage_id']] = {str(k): float(row[f'true_h_k{k}']) for k in (2, 3, 4)}
        historical = dict(forecasts=forecasts, handling=handling, world_arrivals=arrivals, world_handling=world, gate_updates=[])
        generated = generate_scenario(8, 1.5, np.random.default_rng(2026111902))
        predicted = {str(k): model.predict_for_cranes(generated, k) for k in (2, 3, 4)}
        base = run_closed_loop__datetime(2023, 3, 1, tzinfo=run_closed_loop__timezone.utc)
        rng = np.random.default_rng(2026111903)
        fx = dict(forecasts=[], handling=[], world_arrivals={}, world_handling={}, gate_updates=[])
        for i, row in generated.iterrows():
            key = f'SYN-{i}'
            arrival = base + run_closed_loop__timedelta(hours=float(row['arrival_h']))
            observed = arrival - run_closed_loop__timedelta(minutes=30)
            eta = max(observed, arrival + run_closed_loop__timedelta(minutes=float(rng.normal(0, 20))))
            fx['forecasts'].append(dict(voyage_id=key, vessel_id=key, observed_utc=observed.isoformat(), eta_utc=eta.isoformat(), model='synthetic_eta_fixture'))
            fx['handling'].append(dict(voyage_id=key, vessel_id=key, observed_utc=observed.isoformat(), handling_h_by_cranes={k: float(values[i]) for k, values in predicted.items()}, compatible_berths=[1, 2], demurrage_usd_per_h=float(row['demurrage_rate']), evidence_status='synthetic'))
            fx['world_arrivals'][key] = arrival.isoformat()
            fx['world_handling'][key] = {str(k): float(row[f'true_h_k{k}']) for k in (2, 3, 4)}
            requested = arrival + run_closed_loop__timedelta(hours=1)
            gate = dict(event_id=f'gate-{i}-request', request_id=f'truck-{i}', observed_utc=requested.isoformat(), requested_utc=requested.isoformat(), voyage_id=key, decision='manual_review_required' if i in (1, 2) else 'rejected' if i == 4 else 'synthetic_authorized', evidence_status='synthetic')
            if i == 3:
                gate['authorization_expires_utc'] = (requested + run_closed_loop__timedelta(hours=1)).isoformat()
            fx['gate_updates'].append(gate)
            if i in (1, 3):
                fx['gate_updates'].append(gate | dict(event_id=f'gate-{i}-resolved', observed_utc=(requested + run_closed_loop__timedelta(hours=24)).isoformat(), decision='synthetic_authorized', authorization_expires_utc=None))
        return (historical, fx, provenance)

    def run_closed_loop__run(out):
        out = run_closed_loop__Path(out)
        if out.exists():
            raise FileExistsError('Use a new directory; preserving previous execution')
        historical, fixture, model_provenance = run_closed_loop__prepare_inputs()
        config = run_closed_loop__Config(population=12, generations=12)
        loop = run_closed_loop__LoopConfig()
        cases = [('historical_fifo', 'historical', 'fifo', 'iTransformer')] + [('historical_ga_' + name, 'historical', 'ga', name) for name in run_closed_loop__MODELS] + [('gate_fixture_fifo', 'gate_fixture', 'fifo', 'synthetic_eta_fixture'), ('gate_fixture_ga', 'gate_fixture', 'ga', 'synthetic_eta_fixture')]
        out.mkdir(parents=True)
        archive = out / 'frozen_sources'
        archive.mkdir()
        source_names = ['closed_loop.py', 'run_closed_loop.py', 'optimizer.py', 'store.py', 'handling_bridge.py']
        for name in source_names:
            run_closed_loop__shutil.copyfile(_compat.source_path(run_closed_loop__Path(str(_root / 'module4\\run_closed_loop.py')).parent / name), archive / name)
        for key, data in [('historical', historical), ('gate_fixture', fixture)]:
            run_closed_loop__write(out / 'inputs' / key / 'public_inputs.json', {k: v for k, v in data.items() if not k.startswith('world_')})
            run_closed_loop__write(out / 'inputs' / key / 'private_world.json', {k: v for k, v in data.items() if k.startswith('world_')})
        protocol = dict(schema_version=1, phase='closed_loop_execution', config=run_closed_loop__asdict(config), loop_config=run_closed_loop__asdict(loop), cases=cases, source_hashes={name: run_closed_loop__digest(archive / name) for name in source_names}, input_hashes={str(p.relative_to(out)): run_closed_loop__digest(p) for p in sorted((out / 'inputs').rglob('*.json'))}, arrival_label_source_sha256=run_closed_loop__digest(run_closed_loop__ARRIVALS), handling_model_sha256=model_provenance['model_sha256'], module2_source_hashes={name: run_closed_loop__digest(run_closed_loop__MODULE2 / 'smartport_m2' / name) for name in ['config.py', 'generate_workload.py', 'handling_model.py']}, packages={name: run_closed_loop__version(name) for name in ['numpy', 'pandas', 'xgboost', 'scikit-learn', 'joblib']}, world_truth_visible_to_planner=False, dashboard_framework='Streamlit', automatic_gate_clearance=False, input_scope='AIS geofence proxy arrivals plus synthetic handling; separate entirely synthetic gate fixture')
        run_closed_loop__write(out / 'protocol.json', protocol)
        results = {}
        for index, (name, scenario, policy, forecast_model) in enumerate(cases):
            data = historical if scenario == 'historical' else fixture
            forecast = data['forecasts'][forecast_model] if scenario == 'historical' else data['forecasts']
            print(f'Closed-loop {index + 1}/{len(cases)} starting: {name}', flush=True)
            simulation = run_closed_loop__ClosedLoop(forecast, data['handling'], data['world_arrivals'], data['world_handling'], data['gate_updates'], policy=policy, config=config, loop=loop, out=out / 'cases' / name, progress=lambda state, label=name: print(f'{label}: {state['clock_utc']}, {state['completed']} completed', flush=True))
            result = simulation.run()
            results[name] = dict(status=result['status'], metrics=result['metrics'], planning_runs=result['planning_runs'], state_frames=result['state_frames'], result_path=str((out / 'cases' / name / 'result.json').resolve()))
            run_closed_loop__write(out / 'progress.json', dict(status='executing', cases_complete=index + 1, total_cases=len(cases), last_case=name))
        for name in source_names:
            if run_closed_loop__digest(run_closed_loop__Path(str(_root / 'module4\\run_closed_loop.py')).parent / name) != protocol['source_hashes'][name]:
                raise ValueError('Engine source changed during evaluation')
        comparisons = {}
        for name, case in results.items():
            if '_ga' not in name:
                continue
            baseline = results['historical_fifo' if name.startswith('historical') else 'gate_fixture_fifo']['metrics']
            comparisons[name] = {k: case['metrics'][k] - baseline[k] for k in baseline}
        summary = dict(status='complete' if all((r['status'].startswith('complete') for r in results.values())) else 'incomplete_cases', cases=results, paired_difference_vs_fifo=comparisons, closed_loop_execution=True, real_port_efficiency_validated=False, automatic_gate_clearance=False, dashboard_framework='Streamlit', module3_status='Real recognition remains below mandatory 75%; synthetic gate service is not a recognition result', historical_gate_scope='Unlinked TRUDI evidence is not assigned to AIS cargo; actual gate coupling remains unvalidated', statistical_scope='One historical proxy trajectory and one synthetic gate scenario, not repeated independent trials', limitations=['Geofence arrivals lack independent arrival-log validation.', 'Actual world handling in this evaluation is synthetic and generated with hidden productivity noise.', 'Finite wait-cap breaches are counted; overload cannot be removed by claiming starvation freedom.', 'Only immediate actions commit; future recommendations are replanned on updates.', 'Streamlit must read public_states/latest_state for clock-specific views, not private_world or future service results.'])
        run_closed_loop__write(out / 'summary.json', summary)
        run_closed_loop__write(out / 'progress.json', dict(status=summary['status'], cases_complete=len(cases), total_cases=len(cases)))
        print(run_closed_loop__json.dumps(summary, indent=2), flush=True)
        return summary

    def run_closed_loop__cli():
        run_closed_loop__parser = run_closed_loop__argparse.ArgumentParser()
        run_closed_loop__parser.add_argument('--out', type=run_closed_loop__Path, default=run_closed_loop__ROOT / 'module4/outputs/closed_loop_v2')
        run_closed_loop__run(run_closed_loop__parser.parse_args().out)
    _compat.publish('module4.run_closed_loop', globals())
    import json as run_revised_replay__json
    from pathlib import Path as run_revised_replay__Path
    import shutil as run_revised_replay__shutil
    from module4.closed_loop import ClosedLoop as run_revised_replay__ClosedLoop, LoopConfig as run_revised_replay__LoopConfig
    from module4.closed_loop_v2 import ImprovedClosedLoop as run_revised_replay__ImprovedClosedLoop
    from module4.optimizer import Config as run_revised_replay__Config
    from module4.handling_bridge import ROOT as run_revised_replay__ROOT, digest as run_revised_replay__digest
    from module4.run_closed_loop import write as run_revised_replay__write
    from module4.audit_closed_loop import audit as run_revised_replay__audit

    def run_revised_replay__run():
        old = run_revised_replay__ROOT / 'module4/outputs/closed_loop_v2'
        out = run_revised_replay__ROOT / 'module4/outputs/closed_loop_v3'
        if out.exists():
            raise FileExistsError('Preserving revised replay')
        out.mkdir()
        run_revised_replay__shutil.copytree(old / 'inputs', out / 'inputs')
        frozen = out / 'frozen_sources'
        frozen.mkdir()
        protocol = run_revised_replay__json.loads(_compat.read_text(old / 'protocol.json'))
        protocol['phase'] = 'preparing_revised_execution'
        names = ['run_revised_replay.py', 'closed_loop_v2.py', 'optimizer_v2.py', 'closed_loop.py', 'optimizer.py', 'store.py', 'audit_closed_loop.py']
        for n in names:
            run_revised_replay__shutil.copyfile(_compat.source_path(run_revised_replay__Path(str(_root / 'module4\\run_revised_replay.py')).parent / n), frozen / n)
        protocol['source_hashes'] = {n: run_revised_replay__digest(frozen / n) for n in names}
        protocol['scheduler'] = 'non_delay_ga_v2'
        protocol['evaluation_scope'] = 'Re-execution of previously evaluated saved inputs; fresh validation reported separately'
        run_revised_replay__write(out / 'protocol.json', protocol)
        results = {}
        for name, scenario, policy, model in protocol['cases']:
            public = run_revised_replay__json.loads(_compat.read_text(out / 'inputs' / scenario / 'public_inputs.json'))
            world = run_revised_replay__json.loads(_compat.read_text(out / 'inputs' / scenario / 'private_world.json'))
            forecasts = public['forecasts'][model] if scenario == 'historical' else public['forecasts']
            cls = run_revised_replay__ImprovedClosedLoop if policy == 'ga' else run_revised_replay__ClosedLoop
            r = cls(forecasts, public['handling'], world['world_arrivals'], world['world_handling'], public['gate_updates'], policy=policy, config=run_revised_replay__Config(**protocol['config']), loop=run_revised_replay__LoopConfig(**protocol['loop_config']), out=out / 'cases' / name).run()
            results[name] = dict(status=r['status'], metrics=r['metrics'], planning_runs=r['planning_runs'], state_frames=r['state_frames'], result_path=str((out / 'cases' / name / 'result.json').resolve()))
            print(name, 'complete', flush=True)
        for n in names:
            assert run_revised_replay__digest(run_revised_replay__Path(str(_root / 'module4\\run_revised_replay.py')).parent / n) == protocol['source_hashes'][n]
        differences = {name: {k: r['metrics'][k] - results['historical_fifo' if name.startswith('historical') else 'gate_fixture_fifo']['metrics'][k] for k in r['metrics']} for name, r in results.items() if '_ga' in name}
        run_revised_replay__write(out / 'summary.json', dict(status='complete', cases=results, paired_difference_vs_fifo=differences, scheduler='non_delay_ga_v2', closed_loop_execution=True, real_port_efficiency_validated=False, automatic_gate_clearance=False, dashboard_framework='Streamlit', statistical_scope='Saved scenario re-execution; not independent effectiveness validation'))
        run_revised_replay__audit(out)
        protocol['phase'] = 'closed_loop_execution'
        run_revised_replay__write(out / 'protocol.json', protocol)

    def run_revised_replay__cli():
        run_revised_replay__run()
    _compat.publish('module4.run_revised_replay', globals())

def launch_dashboard():
    global AMBER, BLUE, LABELS, MUTED, NAVY, OUTPUTS, Path, ROOT, STATUSES, TEAL, case_choices, comparison_view, completed_rows, events_through, experiments, frame_times, gate_rows, go, jump, main, metrics, pd, pretty_time, provenance_view, read_json, replay_view, resource_chart, st, state_at, step, sys, table, timeline_rows, utc, vessel_rows
    from pathlib import Path
    import sys
    ROOT = Path(__file__).resolve().parents[1]
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    import pandas as pd
    import plotly.graph_objects as go
    import streamlit as st
    from module4.dashboard_data import state_at, events_through
    from module4.dashboard_view import read_json, experiments, case_choices, frame_times, vessel_rows, gate_rows, timeline_rows, completed_rows, LABELS, STATUSES
    from module4.store import utc
    OUTPUTS = ROOT / 'module4/outputs'
    NAVY = '#e7edf4'
    TEAL = '#00c9ed'
    BLUE = '#00c9ed'
    MUTED = '#8b98a4'
    AMBER = '#f5a623'
    st.markdown('<style>\n .block-container {padding:3.8rem 1.15rem 2rem;max-width:none;}\n [data-testid="stVerticalBlock"] {gap:.65rem;}\n [data-testid="stMetric"] {background:#15191c;border:1px solid #343c42;border-radius:8px;padding:14px 18px;}\n [data-testid="stMetricLabel"] {color:#8b98a4;}\n [data-testid="stMetricValue"] {color:#e7edf4;}\n h1,h2,h3 {color:#e7edf4;letter-spacing:-.025em;}\n [data-testid="stSidebar"] {border-right:1px solid #343c42;}\n [data-testid="stVerticalBlockBorderWrapper"] {border-color:#343c42 !important;background:linear-gradient(115deg,#22272a,#171b1e);}\n .command-title {font-size:25px;font-weight:850;letter-spacing:.5px;color:#f2f6fa;}\n .command-subtitle {font:12px Consolas,monospace;color:#8b98a4;padding:5px 0 12px;margin-bottom:14px;border-bottom:1px solid #2c3338;}\n .command-subtitle span {color:#00df88;font-weight:bold;}\n .status-band {background:rgba(0,201,237,.08);border:1px solid #09677a;text-align:center;padding:10px;border-radius:5px;font-weight:800;letter-spacing:1px;}\n .panel-heading {font-size:15px;font-weight:800;letter-spacing:1px;color:#8b98a4;margin:3px 0 18px;}\n .panel-heading span {float:right;background:#111517;border-radius:4px;padding:3px 8px;font:10px Consolas,monospace;}\n .vessel-card {padding:12px 10px;margin:10px 0;border:1px solid #282f34;background:#131719;border-radius:5px;font-size:13px;}\n .tag {float:right;color:#f5a623;font:11px Consolas,monospace;}\n .mono {font-family:Consolas,monospace;font-size:11px;}\n .muted {color:#8b98a4;}.small {font-size:12px;margin-top:5px;}\n .panel-divider {border-top:1px solid #2a3136;margin:22px 0 16px;}\n .subheading {color:#8b98a4;font-size:13px;font-weight:700;margin-bottom:12px;}\n .gantry {background:#151a1d;border:1px solid #272e33;border-radius:5px;padding:17px 5px;text-align:center;}\n .gantry strong {display:block;font-size:13px;}.allocation {border:1px solid #35424a;border-radius:4px;margin:10px 4px 0;padding:5px;font:12px Consolas,monospace;}\n .storage {text-align:center;background:#131719;border:1px solid #2b3339;padding:12px 5px;font:12px Consolas,monospace;border-radius:5px;}\n .storage b {display:block;color:#64717b;font-size:22px;}.storage small {color:#8b98a4;font-size:10px;}\n .camera {height:190px;background:repeating-linear-gradient(0deg,#101719,#101719 2px,#0e1214 3px);border:1px solid #263c38;padding:10px;color:#4b947a;border-radius:4px;}\n .camera svg {display:block;height:105px;width:100%;}.gate-label {text-align:center;font:12px Consolas,monospace;font-weight:bold;letter-spacing:1px;}\n .identity {display:flex;justify-content:space-between;gap:12px;background:#121719;padding:15px 10px;margin:12px 0;border:1px solid #293137;border-radius:4px;font-size:12px;}\n .feed {background:#0c1012;border:1px solid #242c31;border-radius:4px;padding:12px;min-height:135px;line-height:1.9;color:#00df88;overflow-wrap:anywhere;}\n .benchmark-table {width:100%;border-collapse:collapse;background:#111517;font:12px Consolas,monospace;margin:18px 0;}\n .benchmark-table th,.benchmark-table td {padding:14px 12px;border-bottom:1px solid #293035;text-align:right;}\n .benchmark-table th:first-child,.benchmark-table td:first-child {text-align:left;}.benchmark-table th {color:#8b98a4;}.benchmark-table td:first-child {font-family:sans-serif;color:#e7edf4;font-weight:700;}\n .stButton button {font-weight:750;border-radius:5px;}\n .stButton button p {font-weight:800;}\n .stButton button[kind="primary"] {background:#073e2c;color:#00e28a;border-color:#008c59;}\n @media(max-width:800px){.command-title{font-size:20px}.panel-heading{font-size:13px}.benchmark-table th,.benchmark-table td{padding:8px 5px;font-size:10px}}\n </style>', unsafe_allow_html=True)

    def pretty_time(value):
        return utc(value).strftime('%d %b %Y · %H:%M:%S UTC')

    def step(key, delta, maximum):
        st.session_state[key] = max(0, min(maximum, st.session_state[key] + delta))

    def jump(key, index):
        st.session_state[key] = index

    def metrics(items):
        for column, (label, value, delta) in zip(st.columns(len(items)), items):
            column.metric(label, value, delta=delta)

    def table(rows, dates=(), key=None):
        if not rows:
            return
        frame = pd.DataFrame(rows)
        for name in dates:
            if name in frame:
                frame[name] = pd.to_datetime(frame[name], utc=True, format='ISO8601')
        configs = {name: st.column_config.DatetimeColumn(name, format='DD MMM, HH:mm') for name in dates if name in frame}
        for name in ['Wait (h)', 'Forecast age (min)', 'Mean wait (h)', 'Mean turnaround (h)', 'Mean gate wait, served (h)']:
            if name in frame:
                configs[name] = st.column_config.NumberColumn(name, format='%.2f')
        if 'Demurrage (USD)' in frame:
            configs['Demurrage (USD)'] = st.column_config.NumberColumn('Demurrage (USD)', format='$ %.2f')
        st.dataframe(frame, use_container_width=True, hide_index=True, column_config=configs, key=key)

    def resource_chart(state, kind):
        rows = timeline_rows(state, kind)
        if not rows:
            st.info('No handling has started at this replay time.')
            return
        figure = go.Figure()
        for status, color in [('Completed', TEAL), ('In service', BLUE)]:
            group = [r for r in rows if r['Status'] == status]
            if not group:
                continue
            figure.add_trace(go.Bar(name=status, orientation='h', y=[r['Resource'] for r in group], base=[r['Start'] for r in group], x=[(utc(r['End']) - utc(r['Start'])).total_seconds() * 1000 for r in group], marker_color=color, text=[r['Vessel'] for r in group], textposition='inside', hovertext=[f'{r['Vessel']}<br>{r['Call']}<br>{pretty_time(r['Start'])}<br>Through {pretty_time(r['End'])}' for r in group], hovertemplate='%{hovertext}<extra>%{fullData.name}</extra>'))
        figure.update_layout(template='plotly_dark', barmode='overlay', height=260 if kind == 'Berths' else 380, margin=dict(l=0, r=12, t=12, b=12), font=dict(color=NAVY), paper_bgcolor='rgba(0,0,0,0)', legend=dict(orientation='h', y=1.18), xaxis=dict(type='date', title='Executed through the selected clock (UTC)', tickformat='%d %b\n%H:%M'), yaxis=dict(title=None, autorange='reversed'), bargap=0.35)
        figure.add_shape(type='line', x0=state['clock_utc'], x1=state['clock_utc'], y0=0, y1=1, yref='paper', line=dict(color=AMBER, dash='dot'))
        st.plotly_chart(figure, use_container_width=True, config={'displaylogo': False})

    def replay_view(folder, protocol, scenario):
        choices = case_choices(folder, scenario)
        if not choices:
            st.info('No simulation state has been saved for this scenario yet.')
            return
        default = choices.index('historical_ga_iTransformer') if 'historical_ga_iTransformer' in choices else len(choices) - 1
        case = st.sidebar.selectbox('Policy / arrival model', choices, index=default, format_func=lambda x: LABELS.get(x, x), key='replay_case_' + scenario)
        case_folder = folder / 'cases' / case
        times = frame_times(case_folder)
        if not times:
            st.info('Waiting for the first public simulation frame.')
            return
        frame_key = 'clock_' + folder.name + '_' + case
        if frame_key not in st.session_state:
            st.session_state[frame_key] = int((len(times) - 1) * 0.35)
        st.session_state[frame_key] = min(st.session_state[frame_key], len(times) - 1)
        st.sidebar.markdown('#### Replay clock')
        if len(times) > 1:
            st.sidebar.slider('Frame', 0, len(times) - 1, key=frame_key)
        buttons = st.sidebar.columns(4)
        for column, label, callback, args in [(buttons[0], 'First', jump, (frame_key, 0)), (buttons[1], 'Back', step, (frame_key, -1, len(times) - 1)), (buttons[2], 'Next', step, (frame_key, 1, len(times) - 1)), (buttons[3], 'Last', jump, (frame_key, len(times) - 1))]:
            column.button(label, on_click=callback, args=args, use_container_width=True)
        clock = times[st.session_state[frame_key]]
        st.sidebar.caption(pretty_time(clock))
        st.sidebar.caption(f'{st.session_state[frame_key] + 1:,} of {len(times):,} recorded frames. No future execution results are shown.')
        if st.sidebar.button('Refresh saved state', use_container_width=True):
            st.rerun()
        state = state_at(case_folder, clock)
        if state is None:
            st.info('No public state is available at this clock.')
            return
        st.subheader('Operations replay')
        st.caption(pretty_time(state['clock_utc']) + '  |  ' + LABELS.get(case, case))
        ships = state['ships']
        waiting = sum((s['status'] == 'waiting' for s in ships))
        active = sum((s['status'] == 'in_service' for s in ships))
        manual = sum((g['status'] == 'waiting_for_review' for g in state['gate_requests']))
        metrics([('Known calls', str(len(ships)), None), ('Waiting / working', f'{waiting} / {active}', None), ('Berths occupied', f'{len(state['occupied_berths'])} / {protocol['config']['berths']}', None), ('Cranes allocated', f'{len(state['occupied_cranes'])} / {protocol['config']['cranes']}', None)])
        st.markdown('')
        st.markdown('#### Berth status')
        columns = st.columns(protocol['config']['berths'])
        for index, column in enumerate(columns, 1):
            with column.container(border=True):
                owner = next((s for s in ships if s['status'] == 'in_service' and s['berth_id'] == index), None)
                st.markdown(f'**Berth {index}**')
                if owner:
                    st.write(owner['vessel_id'])
                    st.caption('Cranes ' + ', '.join(map(str, owner['crane_ids'])))
                    release = owner.get('estimated_resource_release_utc') or owner['predicted_completion_utc']
                    st.caption('Estimated release: ' + pretty_time(release))
                    if utc(owner['predicted_completion_utc']) < utc(clock):
                        st.warning('Handling overrun · resources remain occupied')
                else:
                    st.write('Available')
                    st.caption('No committed handling at this clock')
        st.markdown('#### Resource history')
        kind = st.radio('Timeline resources', ['Berths', 'Cranes'], horizontal=True, key='timeline_kind')
        resource_chart(state, kind)
        with st.expander('Individual crane assignments'):
            table([dict(Crane=c, Status='Allocated' if c in state['occupied_cranes'] else 'Available', Vessel=next((s['vessel_id'] for s in ships if s['status'] == 'in_service' and c in s['crane_ids']), None)) for c in range(1, protocol['config']['cranes'] + 1)])
        st.markdown('#### Vessel queue & handling')
        rows = vessel_rows(state, protocol['loop_config']['forecast_max_age_minutes'])
        breaches = sum((r['Wait (h)'] is not None and r['Wait (h)'] > protocol['config']['max_wait_h'] for r in rows))
        if breaches:
            st.warning(f'{breaches} known calls exceed the {protocol['config']['max_wait_h']:g}-hour waiting cap in this assumed workload.')
        status_filter = st.multiselect('Vessel status', ['Approaching', 'Waiting', 'In service', 'Completed'], default=['Approaching', 'Waiting', 'In service'], key='vessel_filter')
        filtered = [r for r in rows if r['Status'] in status_filter]
        if filtered:
            table(filtered, dates=['Forecast ETA', 'Observed arrival', 'Started', 'Expected finish', 'Estimated release', 'Observed completion'], key='vessel_table')
        else:
            st.info('No vessels match the selected status filter at this clock.')
        st.markdown('#### Gate review & pickup lanes')
        if not state['gate_requests']:
            st.info('No linked gate requests in this historical case. Use the synthetic gate scenario to explore cargo readiness and review. Real TRUDI evidence remains unlinked.')
        else:
            metrics([('Manual review', str(manual), None), ('Lanes occupied', f'{len(state['occupied_gate_lanes'])} / {protocol['config']['gate_lanes']}', None), ('Simulated services', str(sum((g['status'] == 'simulated_served' for g in state['gate_requests']))), None)])
            table(gate_rows(state), dates=['Requested'], key='gate_table')
            st.caption('Authorization is simulated or externally supplied. This dashboard issues no physical gate-clearance action.')
        with st.expander('Recent activity', expanded=False):
            events = events_through(case_folder, clock, 200)
            actions = [e for e in events if e['kind'] not in {'forecast', 'tick', 'plan_wakeup'}][:25]
            table([dict(Time=e['clock_utc'], Event=e['kind'].replace('_', ' ').capitalize(), Reference=e['payload'].get('voyage_id') or e['payload'].get('request_id') or e['payload'].get('event_id', '')) for e in actions], dates=['Time'])
        import json
        st.download_button('Export this public snapshot', data=json.dumps(state, indent=2), file_name=case + '_public_snapshot.json', mime='application/json')

    def comparison_view(folder, scenario):
        path = folder / 'summary.json'
        if not path.exists():
            st.info('Completed-run results will appear when the simulation finishes.')
            return
        summary = read_json(path)
        rows = completed_rows(summary, scenario)
        st.subheader('Completed-run comparison')
        st.caption('Final simulated outcomes. This view uses the complete run, independently of the replay clock.')
        st.info('Handling, workloads and costs are synthetic assumptions. These are not measured real-port efficiency gains.')
        baseline = next((r for r in rows if r['Case'].endswith('_fifo')))
        candidates = [r for r in rows if r is not baseline]
        chosen = st.selectbox('Compare with FIFO', [r['Case'] for r in candidates], format_func=lambda x: LABELS.get(x, x), key='compare_' + scenario)
        candidate = next((r for r in candidates if r['Case'] == chosen))
        columns = st.columns(3)
        for column, label, key, fmt in [(columns[0], 'Mean vessel wait', 'Mean wait (h)', lambda x: f'{x:,.2f} h'), (columns[1], 'Demurrage', 'Demurrage (USD)', lambda x: f'${x:,.0f}'), (columns[2], 'Mean turnaround', 'Mean turnaround (h)', lambda x: f'{x:,.2f} h')]:
            difference = candidate[key] - baseline[key]
            delta = (f'{difference:+,.0f} USD' if key == 'Demurrage (USD)' else f'{difference:+,.2f} h') + ' vs FIFO'
            column.metric(label, fmt(candidate[key]), delta=delta, delta_color='inverse')
        for column, key, title in zip(st.columns(2), ['Mean wait (h)', 'Demurrage (USD)'], ['Vessel waiting', 'Demurrage in the assumed world']):
            with column:
                fig = go.Figure(go.Bar(x=[r['Policy'] for r in rows], y=[float(r[key]) for r in rows], marker_color=[MUTED if r['Case'].endswith('_fifo') else TEAL for r in rows]))
                fig.update_layout(template='plotly_dark', title=title, height=320, margin=dict(l=0, r=8, t=45, b=20), yaxis_title=key, paper_bgcolor='rgba(0,0,0,0)', font=dict(color=NAVY))
                st.plotly_chart(fig, use_container_width=True, config={'displaylogo': False})
        st.markdown('#### All policies retained')
        table([{k: v for k, v in row.items() if k != 'Case'} for row in rows])
        st.caption('Lower waiting does not guarantee lower demurrage. Waiting-cap breaches and blocked gate requests remain visible. One historical trajectory and one fixture do not establish general superiority.')
        st.download_button('Download comparison CSV', pd.DataFrame(rows).drop(columns=['Case']).to_csv(index=False), file_name=scenario + '_simulation_comparison.csv', mime='text/csv')

    def provenance_view(folder, protocol, readiness):
        st.subheader('Readiness & provenance')
        st.warning('Research prototype · independent operational validation is incomplete. Module 3 has not met its mandatory recovery minimum.')
        table([dict(Component='Module 1', Evidence='Historical AIS forecasts; geometric arrival proxies', Status='Two-month model study complete; arrival logs not independently validated'), dict(Component='Module 2', Evidence='XGBoost on documented synthetic workloads', Status='Synthetic handling estimates and private-world productivity noise'), dict(Component='Module 3', Evidence='TRUDI research recognition', Status=f'Recovery {readiness.get('module3_verified_recovery', 0):.2%}; minimum {readiness.get('module3_required_recovery', 0.75):.0%}; manual review'), dict(Component='Module 4', Evidence='Closed-loop research simulation', Status='Committed resources and public state; real-port performance unvalidated')])
        audit = folder / 'integrity_audit.json'
        simpy = folder / 'simpy_equivalence.json'
        if audit.exists():
            proof = read_json(audit)
            st.success('Execution audit: ' + proof['status'])
            table([dict(Case=LABELS.get(k, k), Status=v['status'], **{'Vessels checked': v['vessels_verified'], 'Public frames checked': v['public_frames_verified'], 'Resource conflicts': v['resource_conflicts_found']}) for k, v in proof['cases'].items()])
        if simpy.exists():
            check = read_json(simpy)
            st.caption(f'SimPy FIFO timing comparison: {check['status']} · SimPy {check['simpy_version']}')
        with st.expander('Experiment configuration and source hashes'):
            st.json(protocol)
        st.caption('The replay workspace reads public state only. Private simulation truth and future service results are not used for clock-specific displays.')

    def main():
        st.sidebar.title('⚓ Smart Port')
        st.sidebar.caption('EDGE AI · RESEARCH WORKSPACE')
        runs = experiments(OUTPUTS)
        if not runs:
            st.title('Smart Port operations')
            st.info('No closed-loop simulation is available. Run module4.run_closed_loop first.')
            return
        navigation = st.sidebar.radio('Navigation', ['Home', 'Benchmark history'], label_visibility='collapsed')
        if navigation == 'Benchmark history':
            from module4.benchmark_history import render
            render()
            return
        settings = st.sidebar.expander('Advanced settings', expanded=False)
        selected = settings.selectbox('Simulation run', [p.name for p in runs], key='experiment')
        folder = next((p for p in runs if p.name == selected))
        protocol = read_json(folder / 'protocol.json')
        readiness_path = OUTPUTS / 'readiness_latest.json'
        readiness = read_json(readiness_path) if readiness_path.exists() else {}
        page = settings.radio('Workspace', ['Command center', 'Operations replay', 'Completed-run comparison', 'Readiness & provenance', 'Gate recognition', 'Gate inspection review'], key='workspace')
        if page == 'Gate inspection review':
            from module4.gate_inspection import render_saved
            render_saved()
            return
        if page == 'Gate recognition':
            from module4.gate_recognition_view import render
            render()
            return
        scenario_label = settings.selectbox('Scenario', ['Historical AIS + synthetic workloads', 'Synthetic gate scenario'], key='scenario')
        scenario = 'historical' if scenario_label.startswith('Historical') else 'gate_fixture'
        st.sidebar.info('Research simulation. Playback and benchmarks issue no operational or gate-clearance commands.')
        if page == 'Command center':
            from module4.command_center import render
            render(folder, protocol, scenario, readiness)
            return
        st.title('Port operations')
        st.caption('Water-side forecasts · shared terminal resources · gate review')
        st.warning(f'Research simulation · OCR recovery {readiness.get('module3_verified_recovery', 0):.2%} / {readiness.get('module3_required_recovery', 0.75):.0%} minimum · Gate clearance remains under manual review.')
        if page == 'Operations replay':
            replay_view(folder, protocol, scenario)
        elif page == 'Completed-run comparison':
            comparison_view(folder, scenario)
        else:
            provenance_view(folder, protocol, readiness)
    main()

_APPLICATION_LOADED=False
def __load_components__():
    global _APPLICATION_LOADED
    if not _APPLICATION_LOADED:
        _APPLICATION_LOADED=True
        try:_application_definitions()
        except BaseException:
            _APPLICATION_LOADED=False
            raise

def main():
    import argparse
    import subprocess
    import sys
    from streamlit.runtime.scriptrunner import get_script_run_ctx
    if get_script_run_ctx(suppress_warning=True) is not None:
        import streamlit as st
        st.set_page_config(page_title='Smart Port · Operations',page_icon='⚓',layout='wide',initial_sidebar_state='expanded')
        __load_components__()
        launch_dashboard()
        return
    parser=argparse.ArgumentParser(description='Run the integrated port dashboard.')
    parser.add_argument('--component',help='Run a specific integration component, such as module4.api')
    parser.add_argument('--port',type=int,default=8501)
    args,extra=parser.parse_known_args()
    if args.component:return _compat.run_component(args.component,extra)
    if extra:parser.error('Unexpected arguments: '+' '.join(extra))
    return subprocess.call([sys.executable,'-m','streamlit','run',__file__,'--server.address','127.0.0.1','--server.port',str(args.port),'--browser.gatherUsageStats','false'],cwd=_root)

if __name__ == '__main__':
    import importlib
    # Use one shared namespace for CLI, dashboard reruns and legacy imports.
    if str(_root) not in sys.path:sys.path.insert(0,str(_root))
    if 'module4' not in sys.modules:
        _package=types.ModuleType('module4');_package.__path__=[str(_root/'module4')];sys.modules['module4']=_package
    _canonical=importlib.import_module('module4.module4')
    _result=_canonical.main()
    if _result:raise SystemExit(_result)
