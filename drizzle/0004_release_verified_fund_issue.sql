-- This confirmed multi-issuer pooled fund is now excluded before issuer matching.
DELETE FROM funding_ingestion_issues WHERE id = 'sec:0000904454-26-000488' AND message = 'SEC issuer mismatch';
--> statement-breakpoint
-- Release only the request confirmed canceled in production logs on September 27.
UPDATE funding_sources SET lease_until = NULL WHERE id = 'refresh-lock' AND lease_until = '2026-09-27T20:54:07.969Z';
--> statement-breakpoint
UPDATE funding_sources SET status = 'partial', last_error = 'Previous refresh was interrupted. Resume collection to process remaining filings.' WHERE id = 'sec' AND status = 'running' AND last_attempt = '2026-09-27T20:44:07.969Z';
