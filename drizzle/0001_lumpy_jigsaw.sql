CREATE TABLE `funding_signals` (
	`id` text PRIMARY KEY NOT NULL,
	`source` text NOT NULL,
	`company_key` text NOT NULL,
	`event_date` text NOT NULL,
	`payload` text NOT NULL,
	`collected_at` text NOT NULL
);
--> statement-breakpoint
CREATE INDEX `funding_signals_date_idx` ON `funding_signals` (`event_date`);--> statement-breakpoint
CREATE INDEX `funding_signals_company_idx` ON `funding_signals` (`company_key`);--> statement-breakpoint
CREATE TABLE `funding_sources` (
	`id` text PRIMARY KEY NOT NULL,
	`last_attempt` text,
	`last_success` text,
	`last_error` text,
	`seen_count` integer DEFAULT 0 NOT NULL,
	`saved_count` integer DEFAULT 0 NOT NULL,
	`lease_until` text
);
