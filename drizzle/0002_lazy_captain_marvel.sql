ALTER TABLE `funding_sources` ADD `status` text DEFAULT 'idle' NOT NULL;--> statement-breakpoint
ALTER TABLE `funding_sources` ADD `retry_after` text;--> statement-breakpoint
ALTER TABLE `funding_sources` ADD `configuration_hash` text;--> statement-breakpoint
ALTER TABLE `funding_sources` ADD `pending_count` integer DEFAULT 0 NOT NULL;