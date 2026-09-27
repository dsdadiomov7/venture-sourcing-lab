CREATE TABLE `funding_ingestion_issues` (
	`id` text PRIMARY KEY NOT NULL,
	`source` text NOT NULL,
	`source_url` text NOT NULL,
	`event_date` text NOT NULL,
	`message` text NOT NULL,
	`last_attempt` text NOT NULL,
	`retry_after` text
);
