-- Day-N retention per variant from raw events. Duplicates are removed first; a player counts once per day.
WITH clean AS (SELECT DISTINCT player_id, day FROM events WHERE event = 'session_start'),
     rel AS (SELECT p.player_id, p.variant, c.day - p.install_day AS n FROM players p JOIN clean c USING (player_id))
SELECT variant,
       COUNT(DISTINCT player_id)                                           AS players,
       COUNT(DISTINCT CASE WHEN n = 1  THEN player_id END) * 1.0 / COUNT(DISTINCT player_id) AS d1,
       COUNT(DISTINCT CASE WHEN n = 7  THEN player_id END) * 1.0 / COUNT(DISTINCT player_id) AS d7,
       COUNT(DISTINCT CASE WHEN n = 30 THEN player_id END) * 1.0 / COUNT(DISTINCT player_id) AS d30
FROM rel GROUP BY variant ORDER BY variant;
