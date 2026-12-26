"""Simulated mobile-game events with a known A/B effect: the new tutorial lifts Day-1 retention by a set amount."""
import numpy as np, pandas as pd
TRUE_D1_LIFT = 0.020
def make(n=200_000, seed=21):
    r = np.random.default_rng(seed)
    p = pd.DataFrame(dict(player_id=np.arange(n), variant=r.choice(['control', 'new_tutorial'], n), platform=r.choice(['ios', 'android'], n, p=[.45, .55]),
                          install_day=r.integers(0, 28, n), skill=r.normal(0, 1, n)))
    pre = np.clip(r.poisson(np.exp(1.2 + 0.5 * p.skill)), 0, 60)                      # sessions in a soft-launch week before the test (used for CUPED)
    base = 1 / (1 + np.exp(-(-0.45 + 0.55 * p.skill + 0.1 * (p.platform == 'ios'))))
    d1 = r.random(n) < np.clip(base + TRUE_D1_LIFT * (p.variant == 'new_tutorial'), 0, 1)
    d7 = d1 & (r.random(n) < np.clip(0.42 + 0.08 * p.skill, 0.05, 0.9)); d30 = d7 & (r.random(n) < 0.45)
    sessions = r.poisson(np.exp(0.9 + 0.5 * p.skill + 0.04 * (p.variant == 'new_tutorial'))) + 1
    payer = r.random(n) < np.clip(0.03 + 0.012 * p.skill, 0.002, 0.2); rev = np.where(payer, np.round(r.lognormal(1.6, 0.9, n), 2), 0.0)
    p['pre_sessions'] = pre; p['d1'] = d1.astype(int); p['d7'] = d7.astype(int); p['d30'] = d30.astype(int); p['sessions_w1'] = sessions; p['revenue_w1'] = rev
    ev = []
    for day, col in ((0, None), (1, 'd1'), (7, 'd7'), (30, 'd30')):
        m = p if col is None else p[p[col] == 1]; ev.append(pd.DataFrame(dict(player_id=m.player_id.values, day=(m.install_day + day).values, event='session_start')))
    ev = pd.concat(ev, ignore_index=True); dup = ev.sample(frac=0.01, random_state=seed)   # planted duplicate events
    return p, pd.concat([ev, dup], ignore_index=True)
