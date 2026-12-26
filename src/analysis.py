import json, duckdb, numpy as np
from scipy import stats
from .gen import make, TRUE_D1_LIFT
def srm(n_a, n_b):                                   # sample-ratio check: is the 50/50 split really 50/50?
    return float(stats.chisquare([n_a, n_b]).pvalue)
def two_prop(x_a, n_a, x_b, n_b):
    pa, pb = x_a / n_a, x_b / n_b; se = np.sqrt(pa * (1 - pa) / n_a + pb * (1 - pb) / n_b); d = pb - pa
    pool = (x_a + x_b) / (n_a + n_b); z = d / np.sqrt(pool * (1 - pool) * (1 / n_a + 1 / n_b))
    return dict(diff=float(d), lo=float(d - 1.96 * se), hi=float(d + 1.96 * se), p=float(2 * stats.norm.sf(abs(z))))
def cuped(y, x, treated):
    """Remove the part of the metric explained by pre-test behaviour; same answer on average, tighter interval."""
    theta = np.cov(y, x)[0, 1] / np.var(x, ddof=1); adj = y - theta * (x - x.mean())
    def ci(v):
        a, b = v[~treated], v[treated]; d = b.mean() - a.mean(); se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)); return float(d), float(se)
    (d0, se0), (d1, se1) = ci(y), ci(adj); return dict(raw_diff=d0, raw_se=se0, cuped_diff=d1, cuped_se=se1, variance_cut_pct=float(100 * (1 - (se1 / se0) ** 2)))
def sample_size(p, mde, alpha=0.05, power=0.8):
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power); return int(np.ceil((za + zb) ** 2 * (p * (1 - p) + (p + mde) * (1 - p - mde)) / mde ** 2))
def run(n=200_000, seed=21):
    players, events = make(n, seed); con = duckdb.connect(); con.register('players', players); con.register('events', events)
    raw = len(events); dups = raw - con.execute('select count(*) from (select distinct * from events)').fetchone()[0]
    ret = con.execute(open('sql/retention.sql').read()).df().set_index('variant'); a, b = ret.loc['control'], ret.loc['new_tutorial']
    d1 = two_prop(round(a.d1 * a.players), a.players, round(b.d1 * b.players), b.players); d7 = two_prop(round(a.d7 * a.players), a.players, round(b.d7 * b.players), b.players)
    t = (players.variant == 'new_tutorial').values; cu = cuped(players.sessions_w1.values.astype(float), players.pre_sessions.values.astype(float), t)
    rv = players.revenue_w1.values; r = np.random.default_rng(1); boots = [r.choice(rv[t], t.sum()).mean() - r.choice(rv[~t], (~t).sum()).mean() for _ in range(300)]
    sql_matches_table = bool(abs(a.d1 - players[players.variant == 'control'].d1.mean()) < 1e-12)
    return dict(players=int(n), events=int(raw), duplicate_events_removed=int(dups), srm_p_value=round(srm(int(a.players), int(b.players)), 3),
                d1_control=round(float(a.d1), 4), d1_new=round(float(b.d1), 4), d1_lift_points=round(100 * d1['diff'], 2), d1_ci_points=[round(100 * d1['lo'], 2), round(100 * d1['hi'], 2)],
                d1_p_value=float(f"{d1['p']:.2g}"), true_d1_lift_points=100 * TRUE_D1_LIFT, d1_ci_covers_truth=bool(d1['lo'] <= TRUE_D1_LIFT <= d1['hi']),
                d7_control=round(float(a.d7), 4), d7_new=round(float(b.d7), 4), d7_lift_points=round(100 * d7['diff'], 2), d7_p_value=float(f"{d7['p']:.2g}"), d30_control=round(float(a.d30), 4),
                sessions_diff_raw=round(cu['raw_diff'], 4), sessions_diff_cuped=round(cu['cuped_diff'], 4), cuped_variance_cut_pct=round(cu['variance_cut_pct'], 1),
                arpu_diff=round(float(rv[t].mean() - rv[~t].mean()), 4), arpu_ci=[round(float(np.percentile(boots, 2.5)), 4), round(float(np.percentile(boots, 97.5)), 4)],
                players_needed_per_arm_for_1pt_d1=sample_size(float(a.d1), 0.01), sql_matches_player_table=sql_matches_table)
if __name__ == '__main__':
    res = run(); json.dump(res, open('out/results.json', 'w'), indent=1); print('\n'.join(f'{k}: {v}' for k, v in res.items()))
