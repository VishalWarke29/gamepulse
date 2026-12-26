# GamePulse: Game Retention and A/B Test Analytics

![tests](https://github.com/VishalWarke29/gamepulse/actions/workflows/tests.yml/badge.svg)

An analytics read-out for a mobile game test: are players coming back on Day 1, Day 7 and Day 30, and did the new tutorial help. The events are simulated with a known lift, so the read-out can be checked against the truth.

Status: built and run on 2026-12-25. The numbers below are measured.

Stack: Python, SQL, DuckDB, SciPy, pandas, pytest

## How it works

- Generate: 200,000 players split between the old and new tutorial. The new tutorial has a true Day-1 lift of 2 points. 1% duplicate events are planted.
- Clean and count in SQL: duplicates removed, then Day-1, Day-7 and Day-30 retention per variant from raw events.
- Check the split: a sample-ratio test confirms the two groups are the size they should be.
- Test: two-proportion tests with 95% intervals for Day-1 and Day-7.
- Tighten: CUPED uses each player's sessions before the test to cut noise in the sessions metric.
- Revenue: bootstrap interval for revenue per player.
- Plan: players needed per group to detect a 1-point Day-1 change.

## Run it

1. Clone this repo and open the folder.
2. pip install duckdb scipy pandas pytest
3. Run ./run.sh. Read out/results.json.

## Measured results (From ./run.sh on a 2-core machine, 200,000 players.)

| What | Result |
|---|---|
| Events | 339,922 raw; 3,366 duplicates removed |
| Sample-ratio check | p = 0.63 (split is healthy) |
| Day-1 retention | 40.53% control, 42.55% new tutorial |
| Day-1 lift | 2.02 points (95% interval 1.59 to 2.46); true lift 2.0 |
| Day-7 retention | 18.07% control, 18.81% new (+0.74 points) |
| Day-30 retention, control | 8.10% |
| CUPED | variance of the sessions metric cut 23.1% |
| Revenue per player | no detectable change (interval includes zero) |
| Players needed per group for a 1-point Day-1 change | 37,977 |
| Tests | 9 passed |

## Files

- `src/gen.py`: Simulated players and events with a known lift
- `sql/retention.sql`: Day-N retention from raw events
- `src/analysis.py`: Split check, tests, CUPED, bootstrap, sample size
- `tests/test_analysis.py`: 9 tests

## Limits

- The data is simulated.
 This build has no dashboard; do not list Tableau for it.
- It overlaps with the Product Analytics Pipeline.

## Reproduce

Every number above comes from running `./run.sh`. The output of that run is in `out/`.

## License

MIT
