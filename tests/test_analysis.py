import numpy as np, pytest
from src.analysis import srm, two_prop, cuped, sample_size, run
@pytest.fixture(scope='module')
def res(): return run(60_000, seed=5)
def test_srm_flags_bad_split(): assert srm(5000, 5600) < 0.001 and srm(5000, 5030) > 0.05
def test_two_prop_no_difference(): assert two_prop(500, 1000, 500, 1000)['p'] == pytest.approx(1.0)
def test_two_prop_direction(): d = two_prop(400, 1000, 480, 1000); assert d['diff'] > 0 and d['p'] < 0.001
def test_cuped_keeps_effect_and_cuts_variance():
    r = np.random.default_rng(0); x = r.normal(0, 1, 20000); t = r.random(20000) < .5; y = 2 * x + 0.1 * t + r.normal(0, .5, 20000); c = cuped(y, x, t)
    assert abs(c['cuped_diff'] - 0.1) < 0.03 and c['variance_cut_pct'] > 80
def test_sample_size_grows_for_smaller_effect(): assert sample_size(.4, .005) > sample_size(.4, .02)
def test_duplicates_removed(res): assert res['duplicate_events_removed'] > 0
def test_sql_matches_table(res): assert res['sql_matches_player_table']
def test_retention_order(res): assert res['d1_control'] > res['d7_control'] > res['d30_control']
def test_split_is_healthy(res): assert res['srm_p_value'] > 0.001
