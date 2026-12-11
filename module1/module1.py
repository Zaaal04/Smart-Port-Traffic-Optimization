"""Module 1: integrated working implementation.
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

from datetime import date as collection_scope__date
collection_scope__START = collection_scope__date(2023, 1, 1)
collection_scope__END = collection_scope__date(2023, 2, 28)
_compat.publish('module1.collection_scope', globals())
import argparse as collection_status__argparse
from datetime import date as collection_status__date, timedelta as collection_status__timedelta
import json as collection_status__json
from pathlib import Path as collection_status__Path
from collection_scope import START as collection_status__START, END as collection_status__END
collection_status__ROOT = collection_status__Path(str(_root / 'module1\\collection_status.py')).resolve().parents[1]

def collection_status__status(folder):
    days, rows, size, network, local = ([], 0, 0, 0, [])
    outside = []
    for p in sorted((folder / 'manifests').glob('AIS_2023_*.json')):
        entry = collection_status__json.loads(_compat.read_text(p, encoding='utf-8'))
        filename = 'AIS_' + entry['day'].replace('-', '_') + '.csv.gz'
        output = folder / 'regional' / filename
        if entry.get('status') != 'complete' or not output.exists():
            continue
        if not collection_status__START.isoformat() <= entry['day'] <= collection_status__END.isoformat():
            outside.append(entry['day'])
            continue
        days.append(entry['day'])
        rows += entry['retained_rows']
        size += output.stat().st_size
        network += entry['source'].get('archive_bytes', 0)
        if entry['source']['kind'] != 'NOAA_daily_zip':
            local.append(entry['day'])
    requested = [(collection_status__START + collection_status__timedelta(days=i)).isoformat() for i in range((collection_status__END - collection_status__START).days + 1)]
    missing = sorted(set(requested) - set(days))
    run = folder / 'run_status.json'
    return dict(scope_start=str(collection_status__START), scope_end=str(collection_status__END), completed_days=len(days), expected_days=len(requested), out_of_scope_completed_days=outside, first_complete=min(days) if days else None, last_complete=max(days) if days else None, missing_days=len(missing), first_missing_days=missing[:10], regional_rows=rows, regional_MiB=round(size / 1024 ** 2, 2), completed_source_download_GiB=round(network / 1024 ** 3, 3), local_days_not_verified_against_remote_archive=local, last_recorded_run_state=collection_status__json.loads(_compat.read_text(run)) if run.exists() else None, note='Counts reflect manifests and file existence, not hash revalidation or live process status.')

def collection_status__cli():
    collection_status__p = collection_status__argparse.ArgumentParser()
    collection_status__p.add_argument('--out', type=collection_status__Path, default=collection_status__ROOT / 'datasets/Mod1/noaa_2023_los_angeles')
    collection_status__args = collection_status__p.parse_args()
    print(collection_status__json.dumps(collection_status__status(collection_status__args.out), indent=2))
_compat.publish('module1.collection_status', globals())
import argparse as harbor_arrivals__argparse
import json as harbor_arrivals__json
from pathlib import Path as harbor_arrivals__Path
import numpy as harbor_arrivals__np
import pandas as harbor_arrivals__pd
harbor_arrivals__ROOT = harbor_arrivals__Path(str(_root / 'module1\\harbor_arrivals.py')).resolve().parents[1]

def harbor_arrivals__crossings(frame, cfg):
    f = frame.copy()
    f['MMSI'] = f.MMSI.astype('string')
    f['BaseDateTime'] = harbor_arrivals__pd.to_datetime(f.BaseDateTime, utc=True, errors='coerce')
    for col in ['LAT', 'LON']:
        f[col] = harbor_arrivals__pd.to_numeric(f[col], errors='coerce')
    f = f.loc[f.MMSI.str.fullmatch('[0-9]{9}', na=False) & f.BaseDateTime.notna() & f.LAT.between(-90, 90) & f.LON.between(-180, 180)]
    f = f.drop_duplicates(['MMSI', 'BaseDateTime', 'LAT', 'LON'])
    f = f.loc[~f.duplicated(['MMSI', 'BaseDateTime'], keep=False)]
    f = f.sort_values(['MMSI', 'BaseDateTime']).reset_index(drop=True)
    prev = f.groupby('MMSI')[['LAT', 'LON', 'BaseDateTime']].shift()
    gap = (f.BaseDateTime - prev.BaseDateTime).dt.total_seconds() / 60
    lat0, lat1 = (harbor_arrivals__np.radians(prev.LAT), harbor_arrivals__np.radians(f.LAT))
    h = harbor_arrivals__np.sin((lat1 - lat0) / 2) ** 2 + harbor_arrivals__np.cos(lat0) * harbor_arrivals__np.cos(lat1) * harbor_arrivals__np.sin(harbor_arrivals__np.radians(f.LON - prev.LON) / 2) ** 2
    nautical_miles = 6371.0088 * 2 * harbor_arrivals__np.arcsin(harbor_arrivals__np.sqrt(harbor_arrivals__np.clip(h, 0, 1))) / 1.852
    speed = nautical_miles / (gap / 60)
    jump = speed.gt(cfg.get('max_positional_speed_knots', 60))
    boundary = f.MMSI.ne(f.MMSI.shift()).fillna(True) | gap.gt(cfg['max_gap_minutes']) | gap.le(0) | jump
    f['track_id'] = boundary.cumsum()
    a, b = harbor_arrivals__np.asarray(cfg['gate_lon_lat'], dtype=float)
    d = b - a
    side0 = d[0] * (prev.LAT - a[1]) - d[1] * (prev.LON - a[0])
    side1 = d[0] * (f.LAT - a[1]) - d[1] * (f.LON - a[0])
    denominator = side0 - side1
    fraction = side0 / denominator.replace(0, harbor_arrivals__np.nan)
    ix = prev.LON + fraction * (f.LON - prev.LON)
    iy = prev.LAT + fraction * (f.LAT - prev.LAT)
    along = ((ix - a[0]) * d[0] + (iy - a[1]) * d[1]) / harbor_arrivals__np.dot(d, d)
    inbound = (side0 < 0) & (side1 >= 0)
    outbound = (side0 > 0) & (side1 <= 0)
    hit = (inbound | outbound) & along.between(0, 1) & gap.gt(0) & gap.le(cfg['max_crossing_gap_minutes']) & ~jump
    results = []
    for i in f.index[hit]:
        row = f.loc[i]
        arrival = row.BaseDateTime
        history = f.loc[(f.track_id == row.track_id) & (f.BaseDateTime < arrival) & (f.BaseDateTime >= arrival - harbor_arrivals__pd.Timedelta(minutes=cfg['max_history_minutes']))]
        after_mask = (f.track_id == row.track_id) & f.BaseDateTime.ge(arrival) & f.BaseDateTime.le(arrival + harbor_arrivals__pd.Timedelta(minutes=cfg.get('post_crossing_review_minutes', 10)))
        after = f.loc[after_mask]
        stable_side = side1.loc[after.index].ge(0) if inbound.loc[i] else side1.loc[after.index].le(0)
        post_consistent = bool(len(after) >= 3 and stable_side.all() and ((after.BaseDateTime.max() - arrival).total_seconds() / 60 >= cfg.get('minimum_post_crossing_minutes', 5)))
        results.append(dict(event_id=f'{row.MMSI}_{arrival.strftime('%Y%m%dT%H%M%S')}', MMSI=str(row.MMSI), direction='inbound' if inbound.loc[i] else 'outbound', previous_observation_utc=str(prev.BaseDateTime.loc[i]), arrival_upper_utc=str(arrival), crossing_interval_minutes=float(gap.loc[i]), positional_speed_knots=float(speed.loc[i]), crossing_longitude=float(ix.loc[i]), crossing_latitude=float(iy.loc[i]), prearrival_rows=len(history), post_crossing_rows=len(after), post_crossing_track_consistent=post_consistent, history_start_utc=str(history.BaseDateTime.min()), cargo_code_70_79=bool(70 <= float(row.get('VesselType', harbor_arrivals__np.nan)) <= 79), enough_history=len(history) >= cfg['min_prearrival_rows'], label_status='source_defined_geometric_crossing_pending_validation'))
    columns = ['event_id', 'MMSI', 'direction', 'previous_observation_utc', 'arrival_upper_utc', 'crossing_interval_minutes', 'positional_speed_knots', 'crossing_longitude', 'crossing_latitude', 'prearrival_rows', 'post_crossing_rows', 'post_crossing_track_consistent', 'history_start_utc', 'cargo_code_70_79', 'enough_history', 'label_status']
    return harbor_arrivals__pd.DataFrame(results, columns=columns)

def harbor_arrivals__main():
    p = harbor_arrivals__argparse.ArgumentParser()
    p.add_argument('--source', type=harbor_arrivals__Path, nargs='+', default=[harbor_arrivals__ROOT / 'module1/outputs/screening/los_angeles_long_beach_region_observations.csv'])
    p.add_argument('--config', type=harbor_arrivals__Path, default=harbor_arrivals__Path(str(_root / 'module1\\harbor_arrivals.py')).with_name('los_angeles_2023.json'))
    p.add_argument('--collection', type=harbor_arrivals__Path, help='Read only committed regional days, keeping a bounded cross-midnight history')
    p.add_argument('--cargo-only', action='store_true')
    p.add_argument('--out', type=harbor_arrivals__Path, default=harbor_arrivals__ROOT / 'module1/outputs/harbor_review')
    args = p.parse_args()
    cfg = harbor_arrivals__json.loads(_compat.read_text(args.config, encoding='utf-8'))
    if args.collection:
        args.source = []
        for path in sorted((args.collection / 'manifests').glob('AIS_2023_*.json')):
            record = harbor_arrivals__json.loads(_compat.read_text(path, encoding='utf-8'))
            if record.get('status') == 'complete':
                args.source.append(args.collection / 'regional' / f'AIS_{record['day'].replace('-', '_')}.csv.gz')
    carry, batches = (harbor_arrivals__pd.DataFrame(), [])
    for source in args.source:
        frame = harbor_arrivals__pd.read_csv(source, dtype={'MMSI': 'string'}, usecols=['MMSI', 'BaseDateTime', 'LAT', 'LON', 'SOG', 'COG', 'VesselType'])
        if args.cargo_only:
            frame = frame.loc[frame.VesselType.between(70, 79)].copy()
        frame['BaseDateTime'] = harbor_arrivals__pd.to_datetime(frame.BaseDateTime, errors='coerce', utc=True)
        combined = harbor_arrivals__pd.concat([carry, frame], ignore_index=True)
        if len(combined):
            batches.append(harbor_arrivals__crossings(combined, cfg))
            cut = combined.BaseDateTime.max() - harbor_arrivals__pd.Timedelta(minutes=cfg['max_history_minutes'] + cfg['max_gap_minutes'])
            carry = combined.loc[combined.BaseDateTime.ge(cut)].copy()
    events = harbor_arrivals__pd.concat(batches, ignore_index=True).drop_duplicates('event_id', keep='first') if batches else harbor_arrivals__crossings(harbor_arrivals__pd.DataFrame(columns=['MMSI', 'BaseDateTime', 'LAT', 'LON']), cfg)
    args.out.mkdir(parents=True, exist_ok=True)
    events.to_csv(args.out / 'gate_crossings.csv', index=False)
    inbound = events.loc[events.direction.eq('inbound')]
    eligible = inbound.loc[inbound.cargo_code_70_79 & inbound.enough_history & inbound.post_crossing_track_consistent]
    report = dict(sources=[str(s.resolve()) for s in args.source], config=cfg, cargo_only=args.cargo_only, crossings=len(events), inbound=len(inbound), outbound=int(events.direction.eq('outbound').sum()), eligible_cargo_inbound=len(eligible), independent_validation=False, status='Geometric screening; no final training readiness established')
    (args.out / 'gate_report.json').write_text(harbor_arrivals__json.dumps(report, indent=2), encoding='utf-8')
    print(harbor_arrivals__json.dumps({k: v for k, v in report.items() if k != 'config'}, indent=2))

def harbor_arrivals__cli():
    harbor_arrivals__main()
_compat.publish('module1.harbor_arrivals', globals())
import torch as pilot_models__torch
from torch import nn as pilot_models__nn

class pilot_models__LSTMRTA(pilot_models__nn.Module):

    def __init__(self, window=20, features=5, width=32):
        super().__init__()
        self.encoder = pilot_models__nn.LSTM(features, width, num_layers=2, batch_first=True, dropout=0.1)
        self.head = pilot_models__nn.Linear(width, 1)

    def forward(self, x):
        return self.head(self.encoder(x)[0][:, -1]).squeeze(-1)

def pilot_models__encoder(width):
    layer = pilot_models__nn.TransformerEncoderLayer(width, nhead=4, dim_feedforward=width * 2, dropout=0.1, batch_first=True, activation='gelu')
    return pilot_models__nn.TransformerEncoder(layer, num_layers=2, enable_nested_tensor=False)

class pilot_models__ITransformerRTA(pilot_models__nn.Module):

    def __init__(self, window=20, features=5, width=32):
        super().__init__()
        self.embed = pilot_models__nn.Linear(window, width)
        self.encoder = pilot_models__encoder(width)
        self.head = pilot_models__nn.Linear(features * width, 1)

    def forward(self, x):
        z = self.encoder(self.embed(x.transpose(1, 2)))
        return self.head(z.flatten(1)).squeeze(-1)

class pilot_models__PatchTSTRTA(pilot_models__nn.Module):

    def __init__(self, window=20, features=5, width=32, patch=5):
        super().__init__()
        self.patch = patch
        patches = (window - patch) // patch + 1
        self.embed = pilot_models__nn.Linear(patch, width)
        self.position = pilot_models__nn.Parameter(pilot_models__torch.zeros(1, patches, width))
        pilot_models__nn.init.normal_(self.position, std=0.02)
        self.encoder = pilot_models__encoder(width)
        self.head = pilot_models__nn.Linear(features * patches * width, 1)

    def forward(self, x):
        batch, _, features = x.shape
        z = x.transpose(1, 2).unfold(-1, self.patch, self.patch)
        z = z.reshape(batch * features, z.shape[2], self.patch)
        z = self.encoder(self.embed(z) + self.position)
        return self.head(z.reshape(batch, -1)).squeeze(-1)
pilot_models__MODELS = {'iTransformer': pilot_models__ITransformerRTA, 'LSTM': pilot_models__LSTMRTA, 'PatchTST': pilot_models__PatchTSTRTA}
_compat.publish('module1.pilot_models', globals())
import argparse as prepare_ais__argparse
from collections import Counter as prepare_ais__Counter
import json as prepare_ais__json
from pathlib import Path as prepare_ais__Path
import numpy as prepare_ais__np
import pandas as prepare_ais__pd
prepare_ais__FEATURES = ['LAT', 'LON', 'SOG', 'COG', 'Delta_Time_Min']
prepare_ais__ROOT = prepare_ais__Path(str(_root / 'module1\\prepare_ais.py')).resolve().parents[1]

def prepare_ais__distance_km(lat, lon, center_lat, center_lon):
    lat, lon = (prepare_ais__np.radians(lat), prepare_ais__np.radians(lon))
    a, b = (prepare_ais__np.radians(center_lat), prepare_ais__np.radians(center_lon))
    h = prepare_ais__np.sin((lat - a) / 2) ** 2 + prepare_ais__np.cos(lat) * prepare_ais__np.cos(a) * prepare_ais__np.sin((lon - b) / 2) ** 2
    return 6371.0088 * 2 * prepare_ais__np.arcsin(prepare_ais__np.sqrt(prepare_ais__np.clip(h, 0, 1)))

def prepare_ais__clean(frame, cfg):
    f = frame.copy()
    f['MMSI'] = f.MMSI.astype('string')
    f['BaseDateTime'] = prepare_ais__pd.to_datetime(f.BaseDateTime, utc=True, errors='coerce')
    for col in ['LAT', 'LON', 'SOG', 'COG']:
        f[col] = prepare_ais__pd.to_numeric(f[col], errors='coerce')
    stats = {'input_rows': len(f)}
    valid = f.MMSI.str.fullmatch('[0-9]{9}', na=False) & f.BaseDateTime.notna() & f.LAT.between(-90, 90) & f.LON.between(-180, 180)
    stats['invalid_rows_removed'] = int((~valid).sum())
    for col, upper in [('SOG', 102.3), ('COG', 360)]:
        unavailable = ~f[col].ge(0) | ~f[col].lt(upper)
        stats[f'{col}_unavailable_set_missing'] = int(unavailable.sum())
        f.loc[unavailable, col] = prepare_ais__np.nan
    f = f.loc[valid].drop_duplicates(['MMSI', 'BaseDateTime', 'LAT', 'LON', 'SOG', 'COG'])
    stats['identical_dynamic_duplicates_removed'] = int(valid.sum()) - len(f)
    conflict = f.duplicated(['MMSI', 'BaseDateTime'], keep=False)
    stats['conflicting_timestamp_rows_removed'] = int(conflict.sum())
    f = f.loc[~conflict].sort_values(['MMSI', 'BaseDateTime']).reset_index(drop=True)
    delta = f.groupby('MMSI').BaseDateTime.diff().dt.total_seconds() / 60
    boundary = f.MMSI.ne(f.MMSI.shift()).fillna(True) | delta.gt(cfg['max_gap_minutes']) | delta.le(0)
    f['track_id'] = boundary.cumsum()
    f['Delta_Time_Min'] = f.groupby('track_id').BaseDateTime.diff().dt.total_seconds() / 60
    f['distance_km'] = prepare_ais__distance_km(f.LAT, f.LON, cfg['latitude'], cfg['longitude'])
    stats['clean_rows'] = len(f)
    stats['track_groups'] = int(f.track_id.nunique())
    return (f, stats)

def prepare_ais__label_events(frame, cfg):
    events, labeled, exclusions = ([], [], prepare_ais__Counter())
    for track_id, g in frame.groupby('track_id', sort=False):
        g = g.reset_index(drop=True)
        dist = g.distance_km.to_numpy()
        time = g.BaseDateTime
        if len(g) and dist[0] <= cfg['outer_radius_km']:
            exclusions['tracks_starting_inside_outer_zone'] += 1
        armed, history_start, i = (False, 0, 0)
        while i < len(g):
            if not armed:
                if dist[i] > cfg['outer_radius_km']:
                    armed, history_start = (True, i)
                i += 1
                continue
            if dist[i] > cfg['inner_radius_km']:
                i += 1
                continue
            end, slow_start, confirmed = (i, None, False)
            while end < len(g) and dist[end] <= cfg['inner_radius_km']:
                if g.SOG.iloc[end] <= cfg['dwell_max_sog_knots']:
                    if slow_start is None:
                        slow_start = end
                    if (time.iloc[end] - time.iloc[slow_start]).total_seconds() / 60 >= cfg['dwell_minutes']:
                        confirmed = True
                        break
                else:
                    slow_start = None
                end += 1
            if not confirmed:
                exclusions['entry_candidates_without_confirmed_dwell'] += 1
                armed = False
                i += 1
                continue
            arrival = time.iloc[i]
            event_id = f'{g.MMSI.iloc[0]}_{track_id}_{i}'
            past = g.iloc[history_start:i].copy()
            past = past.loc[(arrival - past.BaseDateTime).dt.total_seconds() / 60 <= cfg['max_history_minutes']]
            past = past.loc[past.Delta_Time_Min.notna()].copy()
            past['event_id'] = event_id
            past['arrival_proxy_utc'] = arrival
            past['RTA_Min'] = (arrival - past.BaseDateTime).dt.total_seconds() / 60
            if len(past) >= cfg['window_size']:
                labeled.append(past)
                events.append(dict(event_id=event_id, MMSI=str(g.MMSI.iloc[0]), track_id=int(track_id), observation_start_utc=str(past.BaseDateTime.iloc[0]), arrival_proxy_utc=str(arrival), confirmation_utc=str(time.iloc[end]), previous_outside_inner_utc=str(time.iloc[i - 1]), crossing_interval_minutes=float((arrival - time.iloc[i - 1]).total_seconds() / 60), prearrival_rows=len(past), label_status='unvalidated_geofence_proxy'))
            else:
                exclusions['confirmed_visits_with_short_history'] += 1
            armed = False
            i = end + 1
    columns = list(frame.columns) + ['event_id', 'arrival_proxy_utc', 'RTA_Min']
    return (prepare_ais__pd.DataFrame(events), prepare_ais__pd.concat(labeled, ignore_index=True) if labeled else prepare_ais__pd.DataFrame(columns=columns), dict(exclusions))

def prepare_ais__assign_splits(events, seed):
    """All calls and overlapping windows of a vessel stay in one pilot split."""
    if events.empty:
        return {}
    vessels = sorted(events.MMSI.unique())
    rng = prepare_ais__np.random.default_rng(seed)
    rng.shuffle(vessels)
    if len(vessels) < 3:
        return {v: 'train' for v in vessels}
    n_test = max(1, int(round(len(vessels) * 0.15)))
    n_val = max(1, int(round(len(vessels) * 0.15)))
    return {v: 'test' if i < n_test else 'validation' if i < n_test + n_val else 'train' for i, v in enumerate(vessels)}

def prepare_ais__prepare(source: prepare_ais__Path, cfg: dict, out: prepare_ais__Path):
    if not 0 < cfg['inner_radius_km'] < cfg['outer_radius_km']:
        raise ValueError('Need 0 < inner radius < outer radius')
    if cfg['window_size'] < 2 or cfg['stride'] < 1 or cfg['max_gap_minutes'] <= 0:
        raise ValueError('Invalid window, stride or gap setting')
    out.mkdir(parents=True, exist_ok=True)
    raw = prepare_ais__pd.read_csv(source, dtype={'MMSI': 'string'})
    cargo = raw.VesselType.between(70, 79)
    cleaned, quality = prepare_ais__clean(raw.loc[cargo], cfg)
    quality['regional_rows'] = len(raw)
    cleaned.to_csv(out / 'cargo_observations_clean.csv', index=False)
    review = []
    for track_id, g in cleaned.groupby('track_id', sort=False):
        inner = g.distance_km.le(cfg['inner_radius_km'])
        review.append(dict(track_id=int(track_id), MMSI=str(g.MMSI.iloc[0]), rows=len(g), first_utc=str(g.BaseDateTime.iloc[0]), last_utc=str(g.BaseDateTime.iloc[-1]), min_distance_km=float(g.distance_km.min()), first_distance_km=float(g.distance_km.iloc[0]), last_distance_km=float(g.distance_km.iloc[-1]), inner_observations=int(inner.sum()), inner_slow_observations=int((inner & g.SOG.le(cfg['dwell_max_sog_knots'])).sum())))
    prepare_ais__pd.DataFrame(review).to_csv(out / 'track_review.csv', index=False)
    events, labeled, exclusions = prepare_ais__label_events(cleaned, cfg)
    splits = prepare_ais__assign_splits(events, cfg['seed'])
    if not events.empty:
        events['split'] = events.MMSI.map(splits)
    else:
        events = prepare_ais__pd.DataFrame(columns=['event_id', 'MMSI', 'split'])
    labeled['split'] = labeled.MMSI.map(splits)
    events.to_csv(out / 'arrival_candidates.csv', index=False)
    labeled.to_csv(out / 'rta_observations_exploratory.csv', index=False)
    arrays = {s: [] for s in ['train', 'validation', 'test']}
    rows = []
    for event_id, group in labeled.groupby('event_id', sort=False):
        group = group.sort_values('BaseDateTime')
        for end in range(cfg['window_size'] - 1, len(group), cfg['stride']):
            window = group.iloc[end - cfg['window_size'] + 1:end + 1]
            split = window.split.iloc[-1]
            x = window[prepare_ais__FEATURES].to_numpy(dtype=prepare_ais__np.float32)
            if not prepare_ais__np.isfinite(x).all():
                continue
            y = float(window.RTA_Min.iloc[-1])
            assert y > 0 and prepare_ais__np.isfinite(x).all()
            assert window.track_id.nunique() == window.MMSI.nunique() == 1
            assert (window.BaseDateTime.diff().dropna().dt.total_seconds() > 0).all()
            arrays[split].append((x, y, event_id))
            rows.append(dict(event_id=event_id, MMSI=str(window.MMSI.iloc[-1]), split=split, array_index=len(arrays[split]) - 1, window_start_utc=str(window.BaseDateTime.iloc[0]), window_end_utc=str(window.BaseDateTime.iloc[-1]), elapsed_window_minutes=float((window.BaseDateTime.iloc[-1] - window.BaseDateTime.iloc[0]).total_seconds() / 60), RTA_Min=y))
    for split, items in arrays.items():
        X = prepare_ais__np.stack([a[0] for a in items]) if items else prepare_ais__np.empty((0, cfg['window_size'], len(prepare_ais__FEATURES)), dtype=prepare_ais__np.float32)
        prepare_ais__np.savez_compressed(out / f'{split}_unscaled.npz', X=X, y=prepare_ais__np.array([a[1] for a in items], dtype=prepare_ais__np.float32), event_id=prepare_ais__np.array([a[2] for a in items], dtype=str))
    prepare_ais__pd.DataFrame(rows, columns=['event_id', 'MMSI', 'split', 'array_index', 'window_start_utc', 'window_end_utc', 'elapsed_window_minutes', 'RTA_Min']).to_csv(out / 'window_index.csv', index=False)
    train = labeled.loc[labeled.split.eq('train'), prepare_ais__FEATURES].to_numpy(dtype=float)
    scaler = {'features': prepare_ais__FEATURES, 'fit_partition': 'train', 'fit_observations': len(train), 'mean': train.mean(axis=0).tolist() if len(train) else None, 'scale': prepare_ais__np.where(train.std(axis=0) > 0, train.std(axis=0), 1).tolist() if len(train) else None}
    (out / 'scaler_train_only.json').write_text(prepare_ais__json.dumps(scaler, indent=2), encoding='utf-8')
    report = dict(status='EXPLORATORY ONLY; not approved for final training/evaluation', source=str(source.resolve()), config=cfg, cleaning=quality, exclusions=exclusions, candidate_events=len(events), candidate_vessels=int(events.MMSI.nunique()), windows={s: len(v) for s, v in arrays.items()}, split_protocol='Seeded vessel-disjoint pilot holdout, not a future-time evaluation.', final_training_ready=False, limitations=['Geofence is a tide-station-centered research proxy, not verified port/terminal limits.', 'Observed entry timestamp is an upper endpoint of a sampling interval, not exact physical arrival.', 'One-day coverage truncates voyages and cannot establish temporal generalization.', 'Cargo codes 70-79 do not establish container-vessel status.', 'No missing arrival is imputed. Initial in-zone, unconfirmed or short-history visits are excluded.', 'Final port choice and manual arrival validation remain pending.'])
    (out / 'preparation_report.json').write_text(prepare_ais__json.dumps(report, indent=2), encoding='utf-8')
    print(prepare_ais__json.dumps(report, indent=2))
    return report

def prepare_ais__main():
    parser = prepare_ais__argparse.ArgumentParser()
    parser.add_argument('--config', type=prepare_ais__Path, default=prepare_ais__Path(str(_root / 'module1\\prepare_ais.py')).with_name('arrival_proxy.json'))
    parser.add_argument('--source', type=prepare_ais__Path)
    parser.add_argument('--out', type=prepare_ais__Path, default=prepare_ais__ROOT / 'module1/outputs/preparation')
    args = parser.parse_args()
    cfg = prepare_ais__json.loads(_compat.read_text(args.config, encoding='utf-8'))
    source = args.source or prepare_ais__ROOT / f'module1/outputs/screening/{cfg['region']}_observations.csv'
    prepare_ais__prepare(source, cfg, args.out)

def prepare_ais__cli():
    prepare_ais__main()
_compat.publish('module1.prepare_ais', globals())
import argparse as predict_rta__argparse
import hashlib as predict_rta__hashlib
import json as predict_rta__json
from pathlib import Path as predict_rta__Path
import numpy as predict_rta__np
import pandas as predict_rta__pd
import torch as predict_rta__torch
from pilot_models import MODELS as predict_rta__MODELS
from prepare_ais import FEATURES as predict_rta__FEATURES

def predict_rta__predict(checkpoint, window, mmsi, observation_utc):
    if len(str(mmsi)) != 9 or not str(mmsi).isdigit():
        raise ValueError('MMSI must contain nine digits')
    x = predict_rta__np.asarray(window, dtype=predict_rta__np.float32)
    if x.shape != (20, 5) or not predict_rta__np.isfinite(x).all():
        raise ValueError('Need a finite 20 by 5 feature window')
    if not ((x[:, 0] >= 32.5) & (x[:, 0] <= 34.5) & (x[:, 1] >= -120.5) & (x[:, 1] <= -117.5)).all():
        raise ValueError('Window is outside the pilot Los Angeles extraction region')
    if not ((x[:, 2] >= 0) & (x[:, 2] < 102.3) & (x[:, 3] >= 0) & (x[:, 3] < 360) & (x[:, 4] > 0) & (x[:, 4] <= 30)).all():
        raise ValueError('Invalid motion or time-gap feature')
    state = predict_rta__torch.load(checkpoint, map_location='cpu', weights_only=True)
    model = predict_rta__MODELS[state['architecture']]()
    model.load_state_dict(state['state_dict'])
    model.eval()
    norm = state['normalization']
    scaled = (x - predict_rta__np.array(norm['mean'], dtype=predict_rta__np.float32)) / predict_rta__np.array(norm['scale'], dtype=predict_rta__np.float32)
    with predict_rta__torch.no_grad():
        value = float(model(predict_rta__torch.tensor(scaled[None, ...]))[0])
    rta = max(0, float(predict_rta__np.expm1(predict_rta__np.clip(value * norm['target_log1p_scale'] + norm['target_log1p_mean'], -10, 12))))
    stamp = predict_rta__pd.to_datetime(observation_utc, utc=True, errors='raise')
    return dict(vessel_id=str(mmsi), observation_utc=str(stamp), predicted_RTA_min=rta, predicted_ETA_utc=str(stamp + predict_rta__pd.Timedelta(minutes=rta)), model=state['architecture'], model_version=predict_rta__hashlib.sha256(_compat.read_bytes(predict_rta__Path(checkpoint))).hexdigest()[:16], arrival_target='inbound Angels Gate entrance crossing', research_status='pilot_unvalidated_geometric_labels')

def predict_rta__cli():
    predict_rta__p = predict_rta__argparse.ArgumentParser()
    predict_rta__p.add_argument('--checkpoint', type=predict_rta__Path, required=True)
    predict_rta__p.add_argument('--csv', type=predict_rta__Path, required=True, help='One vessel, chronological AIS observations')
    predict_rta__args = predict_rta__p.parse_args()
    predict_rta__f = predict_rta__pd.read_csv(predict_rta__args.csv, dtype={'MMSI': 'string'})
    if predict_rta__f.MMSI.nunique() != 1:
        predict_rta__p.error('CSV must contain exactly one vessel')
    predict_rta__stamp = predict_rta__pd.to_datetime(predict_rta__f.BaseDateTime, utc=True, errors='raise')
    if not predict_rta__stamp.is_monotonic_increasing or predict_rta__stamp.duplicated().any():
        predict_rta__p.error('CSV observations must be strictly chronological')
    predict_rta__f['Delta_Time_Min'] = predict_rta__stamp.diff().dt.total_seconds() / 60
    print(predict_rta__json.dumps(predict_rta__predict(predict_rta__args.checkpoint, predict_rta__f[predict_rta__FEATURES].tail(20), predict_rta__f.MMSI.iloc[-1], predict_rta__stamp.iloc[-1]), indent=2))
_compat.publish('module1.predict_rta', globals())
import argparse as run_pilot__argparse
from datetime import date as run_pilot__date
import copy as run_pilot__copy
import hashlib as run_pilot__hashlib
import json as run_pilot__json
from pathlib import Path as run_pilot__Path
import random as run_pilot__random
import time as run_pilot__time
import numpy as run_pilot__np
import pandas as run_pilot__pd
import torch as run_pilot__torch
from torch.utils.data import DataLoader as run_pilot__DataLoader, TensorDataset as run_pilot__TensorDataset
from harbor_arrivals import crossings as run_pilot__crossings
from prepare_ais import assign_splits as run_pilot__assign_splits, clean as run_pilot__clean, FEATURES as run_pilot__FEATURES
from pilot_models import MODELS as run_pilot__MODELS
from collection_scope import START as run_pilot__START, END as run_pilot__END
run_pilot__ROOT = run_pilot__Path(str(_root / 'module1\\run_pilot.py')).resolve().parents[1]

def run_pilot__scores(y, pred, event_ids):
    error = run_pilot__np.asarray(pred) - run_pilot__np.asarray(y)
    denom = float(run_pilot__np.sum((y - run_pilot__np.mean(y)) ** 2))
    grouped = run_pilot__pd.DataFrame({'event': event_ids, 'abs': run_pilot__np.abs(error), 'sq': error ** 2}).groupby('event').mean()
    return dict(windows=len(y), voyages=len(grouped), MAE_min=float(run_pilot__np.abs(error).mean()), RMSE_min=float(run_pilot__np.sqrt(run_pilot__np.mean(error ** 2))), R2=float(1 - run_pilot__np.sum(error ** 2) / denom) if denom > 0 else None, voyage_macro_MAE_min=float(grouped['abs'].mean()))

def run_pilot__constant_speed_baseline(windows, training_median, gate_lon_lat):
    from prepare_ais import distance_km
    midpoint = run_pilot__np.mean(run_pilot__np.asarray(gate_lon_lat), axis=0)
    speed = windows[:, -1, 2]
    distance = distance_km(windows[:, -1, 0], windows[:, -1, 1], midpoint[1], midpoint[0])
    return run_pilot__np.where(speed >= 0.5, 60 * distance / (1.852 * run_pilot__np.maximum(speed, 0.5)), training_median)

def run_pilot__build_data(collection, cfg, through=None, split_policy='vessel_disjoint'):
    if split_policy not in {'vessel_disjoint', 'future_time'}:
        raise ValueError('Unknown split policy')
    records = []
    for path in sorted((collection / 'manifests').glob('AIS_2023_*.json')):
        m = run_pilot__json.loads(_compat.read_text(path))
        if m.get('status') == 'complete' and str(run_pilot__START) <= m['day'] <= str(run_pilot__END) and (through is None or m['day'] <= str(through)):
            source = collection / 'regional' / f'AIS_{m['day'].replace('-', '_')}.csv.gz'
            records.append((m, source))
    if not records:
        raise ValueError('No completed days')
    frames = []
    for manifest, source in records:
        if run_pilot__hashlib.sha256(_compat.read_bytes(source)).hexdigest() != manifest['regional_sha256']:
            raise ValueError(f'Regional input hash mismatch: {source}')
        f = run_pilot__pd.read_csv(source, dtype={'MMSI': 'string'}, usecols=['MMSI', 'BaseDateTime', 'LAT', 'LON', 'SOG', 'COG', 'VesselType'])
        frames.append(f.loc[f.VesselType.between(70, 79)])
    raw = run_pilot__pd.concat(frames, ignore_index=True)
    events = run_pilot__crossings(raw, cfg)
    events = events.loc[events.direction.eq('inbound') & events.enough_history & events.post_crossing_track_consistent].copy()
    if split_policy == 'vessel_disjoint' and events.MMSI.nunique() < 6:
        raise ValueError('Need at least six candidate vessels for a pilot with three nonempty partitions')
    if split_policy == 'future_time':
        from temporal_split import assign_periods
        events = assign_periods(events)
    else:
        mapping = run_pilot__assign_splits(events, 42)
        events['split'] = events.MMSI.map(mapping)
    c = dict(cfg, latitude=33.7093, longitude=-118.2483)
    f, quality = run_pilot__clean(raw, c)
    prev = f.groupby('MMSI')[['LAT', 'LON', 'BaseDateTime']].shift()
    from prepare_ais import distance_km
    gap = (f.BaseDateTime - prev.BaseDateTime).dt.total_seconds() / 3600
    speed = distance_km(f.LAT, f.LON, prev.LAT, prev.LON) / 1.852 / gap
    breaks = f.MMSI.ne(f.MMSI.shift()).fillna(True) | gap.gt(cfg['max_gap_minutes'] / 60) | speed.gt(cfg['max_positional_speed_knots'])
    f['track_id'] = breaks.cumsum()
    f['Delta_Time_Min'] = f.groupby('track_id').BaseDateTime.diff().dt.total_seconds() / 60
    rows, train_observations, observations = ([], set(), {})
    period_observations = {s: set() for s in ['train', 'validation', 'test']}
    boundary_skips = 0
    window_size = cfg['window_size']
    for e in events.itertuples():
        arrival = run_pilot__pd.Timestamp(e.arrival_upper_utc)
        at_arrival = f.loc[f.MMSI.eq(e.MMSI) & f.BaseDateTime.eq(arrival)]
        if len(at_arrival) != 1:
            continue
        g = f.loc[f.MMSI.eq(e.MMSI) & f.BaseDateTime.lt(arrival) & f.BaseDateTime.ge(arrival - run_pilot__pd.Timedelta(minutes=cfg['max_history_minutes']))]
        if g.empty:
            continue
        g = g.loc[g.track_id.eq(at_arrival.track_id.iloc[0])]
        if g.empty:
            continue
        earlier = events.loc[events.MMSI.eq(e.MMSI) & run_pilot__pd.to_datetime(events.arrival_upper_utc).lt(arrival)]
        if len(earlier):
            g = g.loc[g.BaseDateTime.gt(run_pilot__pd.to_datetime(earlier.arrival_upper_utc).max())]
        for end in range(window_size - 1, len(g), 5):
            w = g.iloc[end - window_size + 1:end + 1]
            if split_policy == 'future_time':
                from temporal_split import window_in_period
                if not window_in_period(e.split, w.BaseDateTime.iloc[0], w.BaseDateTime.iloc[-1]):
                    boundary_skips += 1
                    continue
            x = w[run_pilot__FEATURES].to_numpy(dtype=run_pilot__np.float32)
            if not run_pilot__np.isfinite(x).all() or not w.Delta_Time_Min.gt(0).all():
                continue
            y = (arrival - w.BaseDateTime.iloc[-1]).total_seconds() / 60
            if y <= 0:
                continue
            for idx, value in zip(w.index, x):
                observations[int(idx)] = value
                period_observations[e.split].add(int(idx))
                if e.split == 'train':
                    train_observations.add(int(idx))
            rows.append((x, y, e.event_id, e.MMSI, e.split, str(w.BaseDateTime.iloc[-1])))
    if not rows or not train_observations:
        raise ValueError('No usable pilot windows')
    for a, b in [('train', 'validation'), ('train', 'test'), ('validation', 'test')]:
        if period_observations[a] & period_observations[b]:
            raise ValueError('Observation leakage across partitions')
    if split_policy == 'future_time':
        quality['chronological_boundary_windows_skipped'] = boundary_skips
        quality['unique_observations_by_split'] = {s: len(v) for s, v in period_observations.items()}
        quality['cross_partition_observation_overlap'] = 0
    unique_train = run_pilot__np.stack([observations[i] for i in sorted(train_observations)])
    mean, scale = (unique_train.mean(0), unique_train.std(0))
    scale = run_pilot__np.where(scale > 1e-06, scale, 1)
    X = run_pilot__np.stack([r[0] for r in rows])
    y = run_pilot__np.array([r[1] for r in rows], dtype=run_pilot__np.float32)
    meta = run_pilot__pd.DataFrame([r[2:] for r in rows], columns=['event_id', 'MMSI', 'split', 'observation_utc'])
    for split in ['train', 'validation', 'test']:
        if not meta.split.eq(split).any():
            raise ValueError(f'No usable {split} windows; do not silently change partitions')
    return (X, y, meta, mean, scale, events, records, quality)

def run_pilot__run(collection, out, epochs=12, through=None, split_policy='vessel_disjoint'):
    run_pilot__torch.set_num_threads(2)
    cfg = run_pilot__json.loads(_compat.read_text(run_pilot__Path(str(_root / 'module1\\run_pilot.py')).with_name('los_angeles_2023.json')))
    X, y, meta, mean, scale, events, records, quality = run_pilot__build_data(collection, cfg, through, split_policy)
    out.mkdir(parents=True, exist_ok=True)
    events.to_csv(out / 'events_and_splits.csv', index=False)
    meta.to_csv(out / 'window_index.csv', index=False)
    masks = {s: meta.split.eq(s).to_numpy() for s in ['train', 'validation', 'test']}
    z = run_pilot__np.log1p(y)
    ym, ys = (float(z[masks['train']].mean()), float(z[masks['train']].std()))
    ys = max(ys, 1e-06)
    xn = run_pilot__torch.tensor((X - mean) / scale)
    yn = run_pilot__torch.tensor((z - ym) / ys)
    normalization = dict(features=run_pilot__FEATURES, mean=mean.tolist(), scale=scale.tolist(), target_log1p_mean=ym, target_log1p_scale=ys, fit_partition='train_unique_window_observations')
    (out / 'normalization.json').write_text(run_pilot__json.dumps(normalization, indent=2))
    run_pilot__np.savez_compressed(out / 'pilot_windows.npz', X=X, y=y, split=meta.split.to_numpy(dtype=str), event_id=meta.event_id.to_numpy(dtype=str))
    results, predictions, histories = ({}, [], {})
    for name, constructor in run_pilot__MODELS.items():
        seed = 42
        run_pilot__torch.manual_seed(seed)
        run_pilot__np.random.seed(seed)
        run_pilot__random.seed(seed)
        model = constructor()
        loader = run_pilot__DataLoader(run_pilot__TensorDataset(xn[masks['train']], yn[masks['train']]), batch_size=64, shuffle=True, generator=run_pilot__torch.Generator().manual_seed(seed))
        optimizer = run_pilot__torch.optim.Adam(model.parameters(), lr=0.001)
        best, best_state, best_epoch = (float('inf'), None, 0)
        history = []
        started = run_pilot__time.monotonic()
        for epoch in range(epochs):
            model.train()
            for xb, yb in loader:
                optimizer.zero_grad()
                loss = run_pilot__torch.mean((model(xb) - yb) ** 2)
                loss.backward()
                run_pilot__torch.nn.utils.clip_grad_norm_(model.parameters(), 1)
                optimizer.step()
            model.eval()
            with run_pilot__torch.no_grad():
                val = float(run_pilot__torch.mean((model(xn[masks['validation']]) - yn[masks['validation']]) ** 2))
            history.append(val)
            if val < best:
                best, best_state, best_epoch = (val, run_pilot__copy.deepcopy(model.state_dict()), epoch + 1)
        model.load_state_dict(best_state)
        model.eval()
        run_pilot__torch.save({'state_dict': model.state_dict(), 'architecture': name, 'normalization': normalization, 'status': 'pilot_unvalidated_geometric_labels', 'window_size': 20, 'split_policy': split_policy, 'frozen_through': str(through) if through else None}, out / f'{name}.pt')
        with run_pilot__torch.no_grad():
            p = run_pilot__np.maximum(0, run_pilot__np.expm1(run_pilot__np.clip(model(xn).numpy() * ys + ym, -10, 12)))
        results[name] = {s: run_pilot__scores(y[m], p[m], meta.loc[m, 'event_id'].to_numpy()) for s, m in masks.items() if s != 'train'}
        results[name].update(best_epoch=best_epoch, training_seconds=round(run_pilot__time.monotonic() - started, 2), parameters=sum((v.numel() for v in model.parameters())))
        histories[name] = history
        for i in run_pilot__np.flatnonzero(masks['test']):
            predictions.append(dict(model=name, event_id=meta.event_id.iloc[i], MMSI=meta.MMSI.iloc[i], observation_utc=meta.observation_utc.iloc[i], actual_geofence_RTA_min=float(y[i]), predicted_RTA_min=float(p[i]), predicted_ETA_utc=str(run_pilot__pd.Timestamp(meta.observation_utc.iloc[i]) + run_pilot__pd.Timedelta(minutes=float(p[i]))), research_status='pilot_unvalidated_geometric_labels'))
        print(f'{name}: pilot test MAE {results[name]['test']['MAE_min']:.2f} min, {results[name]['training_seconds']} s', flush=True)
    baseline = run_pilot__np.full(len(y), float(run_pilot__np.median(y[masks['train']])))
    results['train_median_baseline'] = {s: run_pilot__scores(y[m], baseline[m], meta.loc[m, 'event_id'].to_numpy()) for s, m in masks.items() if s != 'train'}
    constant_speed = run_pilot__constant_speed_baseline(X, float(baseline[0]), cfg['gate_lon_lat'])
    results['constant_speed_to_gate_midpoint_baseline'] = {s: run_pilot__scores(y[m], constant_speed[m], meta.loc[m, 'event_id'].to_numpy()) for s, m in masks.items() if s != 'train'}
    report = dict(status='PILOT IMPLEMENTATION ONLY; not final research validation', completed_dates=[r[0]['day'] for r in records], source_manifests=[dict(day=r[0]['day'], regional_sha256=r[0]['regional_sha256']) for r in records], candidate_events=len(events), candidate_vessels=int(events.MMSI.nunique()), windows_by_split=meta.split.value_counts().to_dict(), vessels_by_split=meta.groupby('split').MMSI.nunique().to_dict(), metrics=results, quality=quality, epochs=epochs, seed=42, device='cpu', torch_version=run_pilot__torch.__version__, final_research_ready=False, independent_arrival_validation=False, frozen_through=str(through) if through else None, input_sha256_revalidated=True, split_policy=split_policy, temporal_cutoffs_utc=dict(validation_start='2023-02-11T00:00:00+00:00', test_start='2023-02-20T00:00:00+00:00') if split_policy == 'future_time' else None, constant_speed_baseline=dict(target='Straight-line distance to gate midpoint at last observed speed', minimum_sog_knots=0.5, stopped_fallback='Training-median RTA', navigation_route_validated=False), limitations=['Fixed future-date split; repeated vessels can occur across periods; no observation overlap.' if split_policy == 'future_time' else 'Vessel-disjoint pilot, not a chronological future-time study; one random seed.', 'Geometric entrance labels lack independent arrival-log validation; datum sensitivity pending.', 'Transformers are small RTA regression adaptations, not reproductions of paper forecasting benchmarks.', 'No model superiority claim; broader validation, tuning and scheduling experiments remain pending.'])
    (out / 'metrics.json').write_text(run_pilot__json.dumps(report, indent=2, allow_nan=False))
    (out / 'validation_losses.json').write_text(run_pilot__json.dumps(histories, indent=2))
    run_pilot__pd.DataFrame(predictions).to_csv(out / 'module4_prediction_preview.csv', index=False)
    return report

def run_pilot__cli():
    run_pilot__p = run_pilot__argparse.ArgumentParser()
    run_pilot__p.add_argument('--collection', type=run_pilot__Path, default=run_pilot__ROOT / 'datasets/Mod1/noaa_2023_los_angeles')
    run_pilot__p.add_argument('--out', type=run_pilot__Path, default=run_pilot__ROOT / 'module1/outputs/pilot_v1')
    run_pilot__p.add_argument('--epochs', type=int, default=12)
    run_pilot__p.add_argument('--through', type=run_pilot__date.fromisoformat, help='Freeze completed-day snapshot through this UTC date')
    run_pilot__p.add_argument('--split-policy', choices=['vessel_disjoint', 'future_time'], default='vessel_disjoint')
    run_pilot__a = run_pilot__p.parse_args()
    if run_pilot__a.epochs < 1:
        run_pilot__p.error('epochs must be positive')
    if run_pilot__a.through and (not run_pilot__START <= run_pilot__a.through <= run_pilot__END):
        run_pilot__p.error(f'--through must be within approved scope {run_pilot__START} through {run_pilot__END}')
    run_pilot__r = run_pilot__run(run_pilot__a.collection, run_pilot__a.out, run_pilot__a.epochs, run_pilot__a.through, run_pilot__a.split_policy)
    print(run_pilot__json.dumps({k: run_pilot__r[k] for k in ['candidate_events', 'candidate_vessels', 'windows_by_split', 'vessels_by_split']}, indent=2))
_compat.publish('module1.run_pilot', globals())
import argparse as verify_pilot_inference__argparse
import json as verify_pilot_inference__json
from pathlib import Path as verify_pilot_inference__Path
import numpy as verify_pilot_inference__np
import pandas as verify_pilot_inference__pd
import torch as verify_pilot_inference__torch
from pilot_models import MODELS as verify_pilot_inference__MODELS
from predict_rta import predict as verify_pilot_inference__predict

def verify_pilot_inference__verify(out):
    verify_pilot_inference__torch.set_num_threads(2)
    data = verify_pilot_inference__np.load(out / 'pilot_windows.npz', allow_pickle=False)
    indices = verify_pilot_inference__np.flatnonzero(data['split'] == 'test')
    x = data['X'][indices]
    meta = verify_pilot_inference__pd.read_csv(out / 'window_index.csv', dtype={'MMSI': 'string'})
    exported = verify_pilot_inference__pd.read_csv(out / 'module4_prediction_preview.csv', dtype={'MMSI': 'string'})
    checks = {}
    for name, constructor in verify_pilot_inference__MODELS.items():
        state = verify_pilot_inference__torch.load(out / f'{name}.pt', map_location='cpu', weights_only=True)
        model = constructor()
        model.load_state_dict(state['state_dict'])
        model.eval()
        n = state['normalization']
        mean = verify_pilot_inference__np.asarray(n['mean'], verify_pilot_inference__np.float32)
        scale = verify_pilot_inference__np.asarray(n['scale'], verify_pilot_inference__np.float32)
        with verify_pilot_inference__torch.no_grad():
            values = model(verify_pilot_inference__torch.as_tensor((x - mean) / scale, dtype=verify_pilot_inference__torch.float32)).numpy()
        predicted = verify_pilot_inference__np.maximum(0, verify_pilot_inference__np.expm1(verify_pilot_inference__np.clip(values * n['target_log1p_scale'] + n['target_log1p_mean'], -10, 12)))
        expected = exported.loc[exported.model.eq(name), 'predicted_RTA_min'].to_numpy()
        verify_pilot_inference__np.testing.assert_allclose(predicted, expected, rtol=0.0001, atol=0.001)
        row = meta.iloc[indices[0]]
        wrapper = verify_pilot_inference__predict(out / f'{name}.pt', x[0], row.MMSI, row.observation_utc)
        verify_pilot_inference__np.testing.assert_allclose(wrapper['predicted_RTA_min'], expected[0], rtol=0.0001, atol=0.001)
        checks[name] = dict(test_predictions_checked=len(expected), maximum_absolute_difference_minutes=float(verify_pilot_inference__np.max(verify_pilot_inference__np.abs(predicted - expected))), standalone_wrapper_checked=True, research_status=wrapper['research_status'])
    report = dict(status='passed', models=checks, independent_arrival_validation=False, note='Checkpoint/export consistency only; not proof of arrival prediction accuracy.')
    (out / 'inference_verified.json').write_text(verify_pilot_inference__json.dumps(report, indent=2))
    print(verify_pilot_inference__json.dumps(report, indent=2))

def verify_pilot_inference__cli():
    verify_pilot_inference__p = verify_pilot_inference__argparse.ArgumentParser()
    verify_pilot_inference__p.add_argument('--out', type=verify_pilot_inference__Path, required=True)
    verify_pilot_inference__verify(verify_pilot_inference__p.parse_args().out)
_compat.publish('module1.verify_pilot_inference', globals())
import hashlib as run_two_month_study__hashlib
import json as run_two_month_study__json
import os as run_two_month_study__os
import shutil as run_two_month_study__shutil
import time as run_two_month_study__time
from datetime import datetime as run_two_month_study__datetime, timezone as run_two_month_study__timezone
from pathlib import Path as run_two_month_study__Path
from importlib.metadata import version as run_two_month_study__version
from collection_scope import START as run_two_month_study__START, END as run_two_month_study__END
from collection_status import status as run_two_month_study__status
from run_pilot import run as run_two_month_study__run
from verify_pilot_inference import verify as run_two_month_study__verify
run_two_month_study__ROOT = run_two_month_study__Path(str(_root / 'module1\\run_two_month_study.py')).resolve().parents[1]
run_two_month_study__COLLECTION = run_two_month_study__ROOT / 'datasets/Mod1/noaa_2023_los_angeles'
run_two_month_study__OUT = run_two_month_study__ROOT / 'module1/outputs/two_month_future_time_v1'
run_two_month_study__FILES = ['run_two_month_study.py', 'run_pilot.py', 'temporal_split.py', 'pilot_models.py', 'prepare_ais.py', 'harbor_arrivals.py', 'collection_scope.py', 'predict_rta.py', 'verify_pilot_inference.py', 'los_angeles_2023.json']

def run_two_month_study__sha(path):
    return run_two_month_study__hashlib.sha256(_compat.read_bytes(path)).hexdigest()

def run_two_month_study__write(path, value):
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(run_two_month_study__json.dumps(value, indent=2, allow_nan=False))
    temp.replace(path)

def run_two_month_study__main():
    run_two_month_study__OUT.mkdir(parents=True, exist_ok=True)
    lock = run_two_month_study__OUT / 'study.lock'
    with lock.open('x') as stream:
        stream.write(str(run_two_month_study__os.getpid()))
    try:
        sources = {name: run_two_month_study__sha(run_two_month_study__ROOT / 'module1' / name) for name in run_two_month_study__FILES}
        protocol_path = run_two_month_study__OUT / 'protocol.json'
        if protocol_path.exists():
            protocol = run_two_month_study__json.loads(_compat.read_text(protocol_path))
            if protocol['source_hashes'] != sources:
                raise ValueError('Source changed after protocol freeze')
        else:
            protocol = dict(created_utc=run_two_month_study__datetime.now(run_two_month_study__timezone.utc).isoformat(), scope_start=str(run_two_month_study__START), scope_end=str(run_two_month_study__END), expected_days=59, training_period='2023-01-01 through 2023-02-10 UTC', validation_period='2023-02-11 through 2023-02-19 UTC', test_period='2023-02-20 through 2023-02-28 UTC', windows_wholly_within_period=True, normalization='Unique training-window observations only', models=['iTransformer', 'LSTM', 'PatchTST'], epochs=12, seed=42, split_policy='future_time', checkpoint_selection='Minimum validation loss; test not used for selection', labels='Unvalidated geometric inbound harbor-gate crossing proxies', independent_arrival_validation=False, source_hashes=sources, packages={name: run_two_month_study__version(name) for name in ['torch', 'numpy', 'pandas']}, collection_at_freeze=run_two_month_study__status(run_two_month_study__COLLECTION))
            run_two_month_study__write(protocol_path, protocol)
            archive = run_two_month_study__OUT / 'frozen_sources'
            archive.mkdir(exist_ok=True)
            for name in run_two_month_study__FILES:
                run_two_month_study__shutil.copyfile(_compat.source_path(run_two_month_study__ROOT / 'module1' / name), archive / name)
        while True:
            current = run_two_month_study__status(run_two_month_study__COLLECTION)
            if current['completed_days'] == 59 and current['missing_days'] == 0:
                break
            state = current.get('last_recorded_run_state') or {}
            if state.get('status') in {'failed', 'failed_or_interrupted'}:
                raise RuntimeError('Collection stopped before the study input was complete')
            run_two_month_study__write(run_two_month_study__OUT / 'study_status.json', dict(status='waiting_for_complete_collection', completed_days=current['completed_days'], missing_days=current['missing_days'], checked_utc=run_two_month_study__datetime.now(run_two_month_study__timezone.utc).isoformat(), process_id=run_two_month_study__os.getpid()))
            run_two_month_study__time.sleep(15)
        if {name: run_two_month_study__sha(run_two_month_study__ROOT / 'module1' / name) for name in run_two_month_study__FILES} != sources:
            raise ValueError('Source changed while waiting')
        if current['out_of_scope_completed_days']:
            raise ValueError('Out-of-scope inputs require review')
        inventory = []
        for manifest_path in sorted((run_two_month_study__COLLECTION / 'manifests').glob('AIS_2023_*.json')):
            manifest = run_two_month_study__json.loads(_compat.read_text(manifest_path))
            if manifest.get('status') != 'complete' or not str(run_two_month_study__START) <= manifest['day'] <= str(run_two_month_study__END):
                continue
            regional = run_two_month_study__COLLECTION / 'regional' / ('AIS_' + manifest['day'].replace('-', '_') + '.csv.gz')
            if run_two_month_study__sha(regional) != manifest['regional_sha256']:
                raise ValueError('Changed regional study input')
            inventory.append(dict(day=manifest['day'], regional_sha256=manifest['regional_sha256']))
        if len(inventory) != 59:
            raise ValueError('Incomplete source inventory')
        inventory_path = run_two_month_study__OUT / 'source_inventory.json'
        if inventory_path.exists() and run_two_month_study__json.loads(_compat.read_text(inventory_path)) != inventory:
            raise ValueError('Study input changed after freezing')
        run_two_month_study__write(inventory_path, inventory)
        run_two_month_study__write(run_two_month_study__OUT / 'collection_snapshot.json', current)
        model_out = run_two_month_study__OUT / 'models'
        if not (model_out / 'metrics.json').exists():
            if model_out.exists():
                raise FileExistsError('Partial model outputs exist; preserve and inspect before rerun')
            run_two_month_study__write(run_two_month_study__OUT / 'study_status.json', dict(status='building_windows_and_training', process_id=run_two_month_study__os.getpid()))
            run_two_month_study__run(run_two_month_study__COLLECTION, model_out, epochs=12, through=run_two_month_study__END, split_policy='future_time')
        run_two_month_study__write(run_two_month_study__OUT / 'study_status.json', dict(status='verifying_checkpoint_exports', process_id=run_two_month_study__os.getpid()))
        run_two_month_study__verify(model_out)
        run_two_month_study__write(run_two_month_study__OUT / 'study_status.json', dict(status='complete', completed_utc=run_two_month_study__datetime.now(run_two_month_study__timezone.utc).isoformat(), data_days=59, independent_arrival_validation=False, final_operational_validation=False))
        print('Two-month future-time study completed; arrival labels remain unvalidated proxies.', flush=True)
    except BaseException as error:
        run_two_month_study__write(run_two_month_study__OUT / 'study_status.json', dict(status='failed_or_interrupted', error=repr(error), process_id=run_two_month_study__os.getpid()))
        raise
    finally:
        lock.unlink(missing_ok=True)

def run_two_month_study__cli():
    run_two_month_study__main()
_compat.publish('module1.run_two_month_study', globals())
from datetime import date as temporal_split__date
import numpy as temporal_split__np
import pandas as temporal_split__pd
from collection_scope import START as temporal_split__START, END as temporal_split__END
temporal_split__VALIDATION_START = temporal_split__date(2023, 2, 11)
temporal_split__TEST_START = temporal_split__date(2023, 2, 20)

def temporal_split__boundaries(validation_start=temporal_split__VALIDATION_START, test_start=temporal_split__TEST_START):
    if not temporal_split__START < validation_start < test_start <= temporal_split__END:
        raise ValueError('Chronological cutoffs must be ordered inside the approved two-month scope')
    return (temporal_split__pd.Timestamp(validation_start, tz='UTC'), temporal_split__pd.Timestamp(test_start, tz='UTC'))

def temporal_split__assign_periods(events, validation_start=temporal_split__VALIDATION_START, test_start=temporal_split__TEST_START):
    val, test = temporal_split__boundaries(validation_start, test_start)
    arrival = temporal_split__pd.to_datetime(events['arrival_upper_utc'], utc=True, errors='raise')
    if arrival.isna().any():
        raise ValueError('Missing arrival timestamp')
    result = events.copy()
    result['split'] = temporal_split__np.where(arrival < val, 'train', temporal_split__np.where(arrival < test, 'validation', 'test'))
    return result

def temporal_split__window_in_period(split, start, end, validation_start=temporal_split__VALIDATION_START, test_start=temporal_split__TEST_START):
    val, test = temporal_split__boundaries(validation_start, test_start)
    start, end = (temporal_split__pd.Timestamp(start), temporal_split__pd.Timestamp(end))
    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError('Window timestamps must be timezone-aware')
    if start > end:
        raise ValueError('Reversed observation window')
    if split == 'train':
        return bool(end < val)
    if split == 'validation':
        return bool(start >= val and end < test)
    if split == 'test':
        return bool(start >= test)
    raise ValueError('Unknown split')
_compat.publish('module1.temporal_split', globals())

if __name__ == '__main__': _compat.component_main('module1')
