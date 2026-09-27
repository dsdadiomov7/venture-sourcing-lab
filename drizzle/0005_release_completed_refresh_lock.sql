-- The matching request completed and returned 503 after its final D1 cleanup failed.
UPDATE funding_sources SET lease_until = NULL WHERE id = 'refresh-lock' AND lease_until = '2026-09-27T21:02:42.954Z';
