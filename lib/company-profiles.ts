import data from "@/research/data/enrichment/company_profiles.json";

export const profiles = data.profiles;
export type CompanyProfile = (typeof profiles)[number];
export const profileSources: Record<string, { title: string; url: string; publishedDate: string | null; checkedDate: string }> = data.sources;
export function displayDate(value: string) {
  return new Intl.DateTimeFormat("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" }).format(new Date(`${value}T12:00:00Z`));
}
export function roundAmount(value: number) { return `$${value / 1_000_000}M`; }
