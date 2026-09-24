import { integer, sqliteTable, text } from "drizzle-orm/sqlite-core";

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
