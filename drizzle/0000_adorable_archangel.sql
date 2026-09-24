CREATE TABLE `sourcing_requests` (
	`id` text PRIMARY KEY NOT NULL,
	`name` text NOT NULL,
	`email` text NOT NULL,
	`organization` text NOT NULL,
	`role` text,
	`thesis_description` text,
	`search_parameters_json` text NOT NULL,
	`company_count` integer NOT NULL,
	`file_key` text,
	`file_name` text,
	`file_type` text,
	`file_size` integer,
	`status` text DEFAULT 'received' NOT NULL,
	`created_at` text NOT NULL
);
