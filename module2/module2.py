"""Module 2: integrated working implementation.
Datasets, checkpoints and saved results remain in their existing folders.
Sections retain component prefixes to preserve existing imports and model files.
"""
from __future__ import annotations
from pathlib import Path as _BootstrapPath
import sys as _bootstrap_sys
_root = _BootstrapPath(__file__).resolve().parents[1]
if str(_root) not in _bootstrap_sys.path: _bootstrap_sys.path.insert(0, str(_root))
from module4 import module4 as _compat
_compat.install()

import re as bay_benchmark__re, random as bay_benchmark__random
from dataclasses import dataclass as bay_benchmark__dataclass
from pathlib import Path as bay_benchmark__Path
import pandas as bay_benchmark__pd
bay_benchmark___NAME = bay_benchmark__re.compile('^(\\d+)-(\\d+)-(\\d+)-(\\d+)-([A-Za-z])-(\\d+)$')

@bay_benchmark__dataclass
class bay_benchmark__BayCase:
    name: str
    instance: int
    n: int
    tiers: int
    stacks: int
    weight_class: str
    case_no: int
    containers: list[int]
    tandem_ok: list[int]
    above: dict[int, list[int]]

def bay_benchmark__load_case(case_dir: str | bay_benchmark__Path) -> bay_benchmark__BayCase:
    p = bay_benchmark__Path(case_dir)
    m = bay_benchmark___NAME.match(p.name)
    if not m:
        raise ValueError(f'unexpected case name {p.name}')
    inst, n, t, s, w, c = m.groups()
    rd = lambda f: _compat.read_text(p / f).strip()
    O = [int(x) for x in rd('O.txt').split(',')]
    L = [int(x) for x in rd('L1.txt').split(',')]
    rows = [[int(x) for x in line.split(',')] for line in rd('pi.txt').splitlines()]
    above = {cid: [v for v in row if v != 0] for cid, row in zip(O, rows)}
    case = bay_benchmark__BayCase(p.name, int(inst), int(rd('num.txt')), int(rd('tier.txt')), int(s), w, int(c), O, L, above)
    bay_benchmark__validate_case(case, int(n), int(t))
    return case

def bay_benchmark__validate_case(c: bay_benchmark__BayCase, n_name: int, tiers_name: int) -> None:
    assert c.n == n_name == len(c.containers) == len(c.tandem_ok), 'count mismatch'
    assert c.tiers == tiers_name and c.tiers * c.stacks == c.n, 'tier/stack mismatch'
    assert set(c.tandem_ok) <= {0, 1}, 'L1 not binary'
    for cid, ab in c.above.items():
        for a in ab:
            assert a in c.above and a != cid, 'bad precedence id'
    assert all((a > cid for cid, ab in c.above.items() for a in ab)), 'cycle risk'

def bay_benchmark__stack_layout_consistent(c: bay_benchmark__BayCase) -> bool:
    """True if pi equals 'all containers higher in the same stack' under
    tier-major numbering (container i -> stack (i-1)%stacks, tier (i-1)//stacks)."""
    for cid, ab in c.above.items():
        st, ti = ((cid - 1) % c.stacks, (cid - 1) // c.stacks)
        expected = sorted((j for j in c.containers if (j - 1) % c.stacks == st and (j - 1) // c.stacks > ti))
        if sorted(ab) != expected:
            return False
    return True

def bay_benchmark__is_feasible_sequence(c: bay_benchmark__BayCase, seq: list[int]) -> bool:
    """A removal order is feasible iff every container is removed after all
    containers above it (single-lift view; tandem pairing not modelled)."""
    if sorted(seq) != sorted(c.containers):
        return False
    pos = {cid: i for i, cid in enumerate(seq)}
    return all((pos[a] < pos[cid] for cid, ab in c.above.items() for a in ab))

def bay_benchmark__random_feasible_sequence(c: bay_benchmark__BayCase, rng: bay_benchmark__random.Random) -> list[int]:
    """Random topological order (feasibility operator a GA can reuse)."""
    remaining = {cid: set(ab) for cid, ab in c.above.items()}
    out, ready = ([], [cid for cid, ab in remaining.items() if not ab])
    while ready:
        cid = ready.pop(rng.randrange(len(ready)))
        out.append(cid)
        for other, ab in remaining.items():
            if cid in ab:
                ab.discard(cid)
                if not ab and other not in out and (other not in ready):
                    ready.append(other)
    return out

def bay_benchmark__summarise_archive(root: str | bay_benchmark__Path) -> bay_benchmark__pd.DataFrame:
    rows = []
    for d in sorted(bay_benchmark__Path(root).iterdir()):
        if not d.is_dir():
            continue
        c = bay_benchmark__load_case(d)
        rows.append(dict(case=c.name, instance=c.instance, n=c.n, tiers=c.tiers, stacks=c.stacks, weight_class=c.weight_class, case_no=c.case_no, tandem_eligible=sum(c.tandem_ok), tandem_share=sum(c.tandem_ok) / c.n, layout_consistent=bay_benchmark__stack_layout_consistent(c)))
    return bay_benchmark__pd.DataFrame(rows)

def bay_benchmark__cli():
    import sys as bay_benchmark__sys
    bay_benchmark__df = bay_benchmark__summarise_archive(bay_benchmark__sys.argv[1])
    print(len(bay_benchmark__df), 'cases loaded and validated;', 'stack-layout consistent:', int(bay_benchmark__df.layout_consistent.sum()))
    print(bay_benchmark__df.groupby('weight_class').tandem_share.agg(['mean', 'std', 'min', 'max']).round(3))
    bay_benchmark__out = bay_benchmark__Path(bay_benchmark__sys.argv[2] if len(bay_benchmark__sys.argv) > 2 else 'outputs/benchmark_summary.csv')
    bay_benchmark__out.parent.mkdir(parents=True, exist_ok=True)
    bay_benchmark__df.to_csv(bay_benchmark__out, index=False)
_compat.publish('smartport_m2.bay_benchmark', globals())
config__SEED = 42
config__N_BERTHS = 2
config__N_CRANES = 6
config__MIN_CRANES_PER_VESSEL = 2
config__MAX_CRANES_PER_VESSEL = 4
config__CRANE_CHOICES = tuple(range(config__MIN_CRANES_PER_VESSEL, config__MAX_CRANES_PER_VESSEL + 1))
config__CLASSES = ('Feeder', 'Panamax', 'Post-Panamax')
config__CLASS_MIX = {'Feeder': 0.4, 'Panamax': 0.4, 'Post-Panamax': 0.2}
config__CONTAINER_RANGE = {'Feeder': (150, 700), 'Panamax': (800, 2500), 'Post-Panamax': (2000, 5000)}
config__DEMURRAGE_RATE = {'Feeder': 200.0, 'Panamax': 600.0, 'Post-Panamax': 1500.0}
config__CRANE_IDLE_COST = 100.0
config__BASE_RATE = 28.0
config__RATE_SIGMA = 0.1
config__WEIGHT_REF_T = 17.5
config__WEIGHT_PENALTY = 0.006
config__REEFER_PENALTY = 0.25
config__RESTOW_RANGE = (0.02, 0.1)
config__INTERFERENCE_EXP = 0.85
config__SETUP_HOURS = 0.5
config__VESSELS_PER_SCENARIO = 20
config__LOAD_LEVELS = {'light': 20.0, 'medium': 14.0, 'heavy': 10.5}
config__N_SCENARIOS = 30
config__GA = dict(pop_size=60, generations=80, tournament=3, crossover_p=0.9, uniform_swap_p=0.5, elite=2)
_compat.publish('smartport_m2.config', globals())
from smartport_m2 import config as metrics__C

def metrics__summarise(rec, demurrage_rate, n_cranes=metrics__C.N_CRANES, idle_cost=metrics__C.CRANE_IDLE_COST) -> dict:
    n = len(rec)
    wait = [r['start'] - r['arrival'] for r in rec]
    berth_wait = [r['berth_start'] - r['arrival'] for r in rec]
    turn = [r['end'] - r['arrival'] for r in rec]
    handle = [r['end'] - r['start'] for r in rec]
    busy = sum((r['k'] * (r['end'] - r['start']) for r in rec))
    span = max((r['end'] for r in rec)) - min((r['arrival'] for r in rec))
    cap = n_cranes * span
    idle = cap - busy
    demurrage = sum((w * d for w, d in zip(wait, demurrage_rate)))
    return dict(avg_wait_h=sum(wait) / n, max_wait_h=max(wait), avg_berth_wait_h=sum(berth_wait) / n, avg_turnaround_h=sum(turn) / n, total_handling_h=sum(handle), crane_busy_h=busy, crane_idle_h=idle, crane_utilisation=busy / cap, makespan_h=span, demurrage_usd=demurrage, idle_cost_usd=idle * idle_cost, total_cost_usd=demurrage + idle * idle_cost)
_compat.publish('smartport_m2.metrics', globals())
import heapq as sim_core__heapq
from smartport_m2 import config as sim_core__C

def sim_core__simulate(arrivals, k_alloc, handling_h, n_berths=sim_core__C.N_BERTHS, n_cranes=sim_core__C.N_CRANES):
    """arrivals[i]: arrival time (h), non-decreasing.  k_alloc[i]: cranes.
    handling_h[i]: handling hours for vessel i *at its allocated k*.
    Returns list of per-vessel records (dicts)."""
    n = len(arrivals)
    ARR, FIN = (0, 1)
    ev, seq = ([], 0)
    for i in range(n):
        ev.append((arrivals[i], seq, ARR, i))
        seq += 1
    sim_core__heapq.heapify(ev)
    free_berths = list(range(1, n_berths + 1))
    free_cranes = n_cranes
    berth_q, crane_q = ([], [])
    rec = [dict(vessel=i, arrival=arrivals[i], k=k_alloc[i]) for i in range(n)]

    def dispatch(now):
        nonlocal free_cranes, seq
        changed = True
        while changed:
            changed = False
            if crane_q and free_cranes >= k_alloc[crane_q[0]]:
                i = crane_q.pop(0)
                free_cranes -= k_alloc[i]
                rec[i]['start'] = now
                rec[i]['end'] = now + handling_h[i]
                sim_core__heapq.heappush(ev, (rec[i]['end'], seq, FIN, i))
                seq += 1
                changed = True
            if berth_q and free_berths:
                i = berth_q.pop(0)
                rec[i]['berth'] = free_berths.pop(0)
                rec[i]['berth_start'] = now
                crane_q.append(i)
                changed = True
    while ev:
        now, _, kind, i = sim_core__heapq.heappop(ev)
        if kind == ARR:
            berth_q.append(i)
        else:
            free_cranes += k_alloc[i]
            dispatch(now)
            free_berths.append(rec[i]['berth'])
        dispatch(now)
    return rec
_compat.publish('smartport_m2.sim_core', globals())
import numpy as ga__np
from smartport_m2 import config as ga__C
from smartport_m2.sim_core import simulate as ga__simulate
from smartport_m2.metrics import summarise as ga__summarise

def ga__evaluate(k_vec, arrivals, table, rates, objective='total_cost_usd'):
    k = [int(x) for x in k_vec]
    h = [table[ki][i] for i, ki in enumerate(k)]
    rec = ga__simulate(arrivals, k, h)
    return ga__summarise(rec, rates)[objective]

def ga__run_ga(arrivals, table, rates, rng: ga__np.random.Generator, params=None, objective='total_cost_usd'):
    p = {**ga__C.GA, **(params or {})}
    n = len(arrivals)
    choices = ga__np.array(ga__C.CRANE_CHOICES)
    lo, hi = (choices.min(), choices.max())
    pop = rng.choice(choices, size=(p['pop_size'], n))
    pop[0] = 3
    pop[1] = lo
    pop[2] = hi
    cache = {}

    def fit(ind):
        key = tuple(ind)
        if key not in cache:
            cache[key] = ga__evaluate(ind, arrivals, table, rates, objective)
        return cache[key]
    history = []
    for gen in range(p['generations']):
        fits = ga__np.array([fit(ind) for ind in pop])
        order = ga__np.argsort(fits)
        history.append(float(fits[order[0]]))
        new = [pop[i].copy() for i in order[:p['elite']]]
        while len(new) < p['pop_size']:

            def pick():
                idx = rng.integers(0, p['pop_size'], p['tournament'])
                return pop[idx[ga__np.argmin(fits[idx])]]
            a, b = (pick().copy(), pick().copy())
            if rng.random() < p['crossover_p']:
                swap = rng.random(n) < p['uniform_swap_p']
                a[swap], b[swap] = (b[swap].copy(), a[swap].copy())
            for child in (a, b):
                m = rng.random(n) < 1.0 / n
                step = rng.choice([-1, 1], size=n)
                child[m] = ga__np.clip(child[m] + step[m], lo, hi)
                new.append(child)
        pop = ga__np.array(new[:p['pop_size']])
    fits = ga__np.array([fit(ind) for ind in pop])
    best = pop[int(ga__np.argmin(fits))]
    return (best, float(fits.min()), history, len(cache))
_compat.publish('smartport_m2.ga', globals())
import numpy as generate_workload__np
import pandas as generate_workload__pd
from smartport_m2 import config as generate_workload__C
generate_workload__FEATURES = ['vessel_class_code', 'n_containers', 'avg_weight_t', 'reefer_share', 'share_40ft', 'n_cranes']
generate_workload__TARGET = 'handling_hours'

def generate_workload___draw_vessels(n: int, rng: generate_workload__np.random.Generator) -> generate_workload__pd.DataFrame:
    cls = rng.choice(generate_workload__C.CLASSES, size=n, p=[generate_workload__C.CLASS_MIX[c] for c in generate_workload__C.CLASSES])
    lo = generate_workload__np.array([generate_workload__C.CONTAINER_RANGE[c][0] for c in cls])
    hi = generate_workload__np.array([generate_workload__C.CONTAINER_RANGE[c][1] for c in cls])
    n_cont = rng.integers(lo, hi + 1)
    return generate_workload__pd.DataFrame({'vessel_class': cls, 'vessel_class_code': [generate_workload__C.CLASSES.index(c) for c in cls], 'n_containers': n_cont, 'avg_weight_t': generate_workload__np.clip(rng.normal(13.0, 2.5, n), 7.0, 20.0).round(2), 'reefer_share': rng.beta(2, 12, n).round(4), 'share_40ft': rng.beta(5, 3, n).round(4), '_restow': rng.uniform(*generate_workload__C.RESTOW_RANGE, n), '_rate_noise': rng.lognormal(0.0, generate_workload__C.RATE_SIGMA, n)})

def generate_workload__true_handling_hours(v: generate_workload__pd.DataFrame, k) -> generate_workload__np.ndarray:
    """Ground-truth handling time for vessels `v` served by `k` cranes."""
    k = generate_workload__np.asarray(k, dtype=float)
    moves = v['n_containers'].to_numpy() * (1.0 + v['_restow'].to_numpy())
    rate = generate_workload__C.BASE_RATE * v['_rate_noise'].to_numpy() * (1.0 - generate_workload__C.WEIGHT_PENALTY * (v['avg_weight_t'].to_numpy() - generate_workload__C.WEIGHT_REF_T)) * (1.0 - generate_workload__C.REEFER_PENALTY * v['reefer_share'].to_numpy())
    return generate_workload__C.SETUP_HOURS + moves / (rate * k ** generate_workload__C.INTERFERENCE_EXP)

def generate_workload__generate_training_set(n: int=20000, seed: int=generate_workload__C.SEED, keep_hidden: bool=False) -> generate_workload__pd.DataFrame:
    """One row per vessel call; crane count chosen at random from allowed set.
    keep_hidden=True retains the hidden generator variables (used only to
    compute the irreducible-noise ceiling; never released or used as features)."""
    rng = generate_workload__np.random.default_rng(seed)
    v = generate_workload___draw_vessels(n, rng)
    v['n_cranes'] = rng.choice(generate_workload__C.CRANE_CHOICES, size=n)
    v[generate_workload__TARGET] = generate_workload__true_handling_hours(v, v['n_cranes']).round(3)
    v.insert(0, 'call_id', [f'SYN{i:06d}' for i in range(1, n + 1)])
    return v if keep_hidden else v.drop(columns=['_restow', '_rate_noise'])

def generate_workload__generate_scenario(n_vessels: int, mean_interarrival_h: float, rng: generate_workload__np.random.Generator) -> generate_workload__pd.DataFrame:
    """Arrival stream for the simulator (Poisson arrivals, hidden vars kept
    only to compute the TRUE handling times used for evaluation)."""
    v = generate_workload___draw_vessels(n_vessels, rng)
    v['arrival_h'] = generate_workload__np.cumsum(rng.exponential(mean_interarrival_h, n_vessels))
    v['arrival_h'] -= v['arrival_h'].iloc[0]
    v.insert(0, 'vessel_id', [f'V{i + 1:03d}' for i in range(n_vessels)])
    v['demurrage_rate'] = v['vessel_class'].map(generate_workload__C.DEMURRAGE_RATE)
    for k in generate_workload__C.CRANE_CHOICES:
        v[f'true_h_k{k}'] = generate_workload__true_handling_hours(v, k)
    return v

def generate_workload__cli():
    import sys as generate_workload__sys, pathlib as generate_workload__pathlib
    generate_workload__out = generate_workload__pathlib.Path(generate_workload__sys.argv[1] if len(generate_workload__sys.argv) > 1 else 'data')
    generate_workload__out.mkdir(parents=True, exist_ok=True)
    generate_workload__df = generate_workload__generate_training_set()
    generate_workload__df.to_csv(generate_workload__out / 'vessel_calls_synthetic.csv', index=False)
    print('wrote', generate_workload__out / 'vessel_calls_synthetic.csv', generate_workload__df.shape)
_compat.publish('smartport_m2.generate_workload', globals())
import json as handling_model__json, pathlib as handling_model__pathlib
import numpy as handling_model__np
import pandas as handling_model__pd
from sklearn.metrics import mean_absolute_error as handling_model__mean_absolute_error, mean_squared_error as handling_model__mean_squared_error, r2_score as handling_model__r2_score
from sklearn.model_selection import train_test_split as handling_model__train_test_split
from sklearn.inspection import permutation_importance as handling_model__permutation_importance
from smartport_m2 import config as handling_model__C
from smartport_m2.generate_workload import FEATURES as handling_model__FEATURES, TARGET as handling_model__TARGET, generate_training_set as handling_model__generate_training_set

def handling_model__make_regressor(seed: int=handling_model__C.SEED):
    try:
        from xgboost import XGBRegressor
        return (XGBRegressor(n_estimators=600, max_depth=5, learning_rate=0.05, subsample=0.9, colsample_bytree=0.9, random_state=seed, n_jobs=2), 'xgboost')
    except ImportError:
        from sklearn.ensemble import HistGradientBoostingRegressor
        return (HistGradientBoostingRegressor(max_iter=600, max_depth=5, learning_rate=0.05, random_state=seed), 'sklearn-HistGradientBoosting (xgboost not installed)')

class handling_model__HandlingTimeModel:

    def __init__(self, seed: int=handling_model__C.SEED):
        self.model, self.backend = handling_model__make_regressor(seed)

    def fit(self, X, y):
        self.model.fit(X[handling_model__FEATURES], handling_model__np.log(y))
        return self

    def predict(self, X) -> handling_model__np.ndarray:
        return handling_model__np.exp(self.model.predict(X[handling_model__FEATURES]))

    def predict_for_cranes(self, vessels: handling_model__pd.DataFrame, k: int) -> handling_model__np.ndarray:
        X = vessels.copy()
        X['n_cranes'] = k
        return self.predict(X)

def handling_model___scores(y, p):
    return dict(MAE=float(handling_model__mean_absolute_error(y, p)), RMSE=float(handling_model__np.sqrt(handling_model__mean_squared_error(y, p))), R2=float(handling_model__r2_score(y, p)), MAPE_pct=float(100 * handling_model__np.mean(handling_model__np.abs(y - p) / y)))

def handling_model__train_and_evaluate(out_dir: str | handling_model__pathlib.Path='outputs', n: int=20000):
    out = handling_model__pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    full = handling_model__generate_training_set(n, keep_hidden=True)
    df = full[['call_id'] + handling_model__FEATURES + ['vessel_class', handling_model__TARGET]].copy()
    tr, tmp = handling_model__train_test_split(df.index, test_size=0.3, random_state=handling_model__C.SEED)
    va, te = handling_model__train_test_split(tmp, test_size=0.5, random_state=handling_model__C.SEED)
    m = handling_model__HandlingTimeModel().fit(df.loc[tr], df.loc[tr, handling_model__TARGET])
    res = {'backend': m.backend, 'n_train': len(tr), 'n_val': len(va), 'n_test': len(te), 'val': handling_model___scores(df.loc[va, handling_model__TARGET], m.predict(df.loc[va])), 'test': handling_model___scores(df.loc[te, handling_model__TARGET], m.predict(df.loc[te]))}
    cls_mean = df.loc[tr].groupby('vessel_class')[handling_model__TARGET].mean()
    res['baseline_class_mean_test'] = handling_model___scores(df.loc[te, handling_model__TARGET], df.loc[te, 'vessel_class'].map(cls_mean))
    res['baseline_global_mean_test'] = handling_model___scores(df.loc[te, handling_model__TARGET], handling_model__np.full(len(te), df.loc[tr, handling_model__TARGET].mean()))
    hid = full.loc[te].copy()
    hid['_restow'] = handling_model__np.mean(handling_model__C.RESTOW_RANGE)
    hid['_rate_noise'] = 1.0
    from smartport_m2.generate_workload import true_handling_hours
    ceil = true_handling_hours(hid, hid['n_cranes'])
    res['noise_ceiling_formula_test'] = handling_model___scores(df.loc[te, handling_model__TARGET], ceil)
    pi = handling_model__permutation_importance(m.model, df.loc[te, handling_model__FEATURES], handling_model__np.log(df.loc[te, handling_model__TARGET]), n_repeats=5, random_state=handling_model__C.SEED, n_jobs=1)
    res['permutation_importance'] = {f: float(v) for f, v in zip(handling_model__FEATURES, pi.importances_mean)}
    probe = df.loc[te].head(500)
    t2, t3, t4 = (m.predict_for_cranes(probe, k) for k in (2, 3, 4))
    res['monotonic_in_cranes_share'] = float(handling_model__np.mean((t2 >= t3) & (t3 >= t4)))
    (out / 'handling_model_metrics.json').write_text(handling_model__json.dumps(res, indent=2))
    data_dir = out.parent / 'data'
    data_dir.mkdir(exist_ok=True)
    handling_model__generate_training_set(n).to_csv(data_dir / 'vessel_calls_synthetic.csv', index=False)
    return (m, res)

def handling_model__cli():
    handling_model___, handling_model__r = handling_model__train_and_evaluate()
    print(handling_model__json.dumps(handling_model__r, indent=2))
_compat.publish('smartport_m2.handling_model', globals())
from smartport_m2 import config as simpy_twin__C

def simpy_twin__simulate_simpy(arrivals, k_alloc, handling_h, n_berths=simpy_twin__C.N_BERTHS, n_cranes=simpy_twin__C.N_CRANES):
    import simpy
    env = simpy.Environment()
    berths = simpy.Store(env)
    berths.items.extend(range(1, n_berths + 1))
    cranes = simpy.Container(env, capacity=n_cranes, init=n_cranes)
    n = len(arrivals)
    rec = [dict(vessel=i, arrival=arrivals[i], k=k_alloc[i]) for i in range(n)]

    def vessel(i):
        yield env.timeout(arrivals[i])
        b = (yield berths.get())
        rec[i]['berth'], rec[i]['berth_start'] = (b, env.now)
        yield cranes.get(k_alloc[i])
        rec[i]['start'] = env.now
        yield env.timeout(handling_h[i])
        rec[i]['end'] = env.now
        yield cranes.put(k_alloc[i])
        yield berths.put(b)
    for i in range(n):
        env.process(vessel(i))
    env.run()
    return rec
_compat.publish('smartport_m2.simpy_twin', globals())

"""Predict handling hours from a CSV using the saved XGBoost checkpoint."""
from pathlib import Path
import argparse
import sys
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
from module4.module4 import install, component_main as component_command
install()

def main():
    if '--component' in sys.argv or '--list' in sys.argv:
        return component_command('module2')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,help='CSV with vessel_class_code, n_containers, avg_weight_t, reefer_share, share_40ft, n_cranes')
    parser.add_argument('--output',type=Path,help='Optional output CSV; predictions are always printed')
    parser.add_argument('--model',type=Path,default=ROOT/'module4/outputs/historical_replay_v2/handling_model.joblib')
    args=parser.parse_args()
    if args.input is None:
        parser.print_help()
        return
    import joblib
    import pandas as pd
    from smartport_m2.generate_workload import FEATURES
    frame=pd.read_csv(args.input)
    missing=set(FEATURES)-set(frame.columns)
    if missing:parser.error('Missing columns: '+', '.join(sorted(missing)))
    model=joblib.load(args.model)
    frame['predicted_handling_hours']=model.predict(frame)
    print(frame.to_csv(index=False),end='')
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        frame.to_csv(args.output,index=False)

if __name__ == '__main__': main()
