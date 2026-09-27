import { index, integer, sqliteTable, text } from "drizzle-orm/sqlite-core";

export const sourcingRequests = sqliteTable("sourcing_requests", {
  id: text("id").primaryKey(),
  name: text("name").notNull(),
  email: text("email").notNull(),
  organization: text("organization").notNull(),
  role: text("role"),
  thesisDescription: text("thesis_description"),
  searchParametersJson: text("search_parameters_json").notNull(),
  companyCount: integer("company_count").notNull(),
  fileKey: text("file_key"),
  fileName: text("file_name"),
  fileType: text("file_type"),
  fileSize: integer("file_size"),
  status: text("status").notNull().default("received"),
  createdAt: text("created_at").notNull(),
});

export const fundingSignals = sqliteTable("funding_signals", {
  id: text("id").primaryKey(),
  source: text("source").notNull(),
  companyKey: text("company_key").notNull(),
  eventDate: text("event_date").notNull(),
  payload: text("payload").notNull(),
  collectedAt: text("collected_at").notNull(),
}, table => [index("funding_signals_date_idx").on(table.eventDate), index("funding_signals_company_idx").on(table.companyKey)]);

export const fundingSources = sqliteTable("funding_sources", {
  id: text("id").primaryKey(),
  lastAttempt: text("last_attempt"),
  lastSuccess: text("last_success"),
  lastError: text("last_error"),
  seenCount: integer("seen_count").notNull().default(0),
  savedCount: integer("saved_count").notNull().default(0),
  leaseUntil: text("lease_until"),
  status: text("status").notNull().default("idle"),
  retryAfter: text("retry_after"),
  configurationHash: text("configuration_hash"),
  pendingCount: integer("pending_count").notNull().default(0),
});

export const fundingIngestionIssues = sqliteTable("funding_ingestion_issues", {
  id: text("id").primaryKey(),
  source: text("source").notNull(),
  sourceUrl: text("source_url").notNull(),
  eventDate: text("event_date").notNull(),
  message: text("message").notNull(),
  lastAttempt: text("last_attempt").notNull(),
  retryAfter: text("retry_after"), // null means human review is needed, not an automatic retry.
});
