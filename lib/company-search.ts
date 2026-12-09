import pilot from "../research/data/pilot/announcements.json";
import enrichment from "../research/data/enrichment/company_profiles.json";

export type SearchFilters = {
  query: string; sectors: string[]; stages: string[];
  minAmount: string; maxAmount: string; after: string; before: string;
  investor: string; founder: string; exclude: string; profilesOnly: boolean;
};
export const EMPTY_FILTERS: SearchFilters = {
  query: "", sectors: [], stages: [], minAmount: "", maxAmount: "", after: "", before: "",
  investor: "", founder: "", exclude: "", profilesOnly: false,
};
type Announcement = (typeof pilot.records)[number];
const latest = new Map<string, Announcement>();
for (const record of pilot.records) {
  const previous = latest.get(record.company);
  if (!previous || record.date > previous.date) latest.set(record.company, record);
}
export const companies = [...latest.values()].map(record => ({
  ...record, profile: enrichment.profiles.find(p => p.name === record.company),
  capabilityText: pilot.records.filter(r => r.company === record.company).map(r => r.summary).join(" "),
}));
export type SearchCompany = {
  id: string; company: string; date: string; stage: string; sector: string; summary: string;
  amount_millions: number | null; currency: string | null; amount_basis: string; source_url: string;
  profile?: (typeof enrichment.profiles)[number]; capabilityText?: string;
  kind?: "announcement" | "sec_filing" | "pilot"; title?: string;
  amendment?: boolean; firstSaleDate?: string | null; offeringAmount?: number | null;
  discoveredAt?: string; companyKey?: string; extractionNote?: string;
};
export const SEARCH_SECTORS = [...new Set(companies.map(c => c.sector))].sort();
export const SEARCH_STAGES = ["Seed", "Seed extension", "Series A", "Series B", "Series E", "Growth"].filter(s => companies.some(c => c.stage === s));
const SECTOR_ALIASES: Record<string, string> = { Healthcare: "healthtech health care", "Insurance technology": "insurtech insurance", "Employee benefits": "benefits", "Workforce software": "future of work" };
const comparableBases = new Set(["round", "round_total_update", "round_component"]);
function normalize(text: string) { return text.normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim(); }
function contains(text: string, query: string) {
  const haystack = normalize(text);
  return normalize(query).split(" ").filter(Boolean).every(term => term.length <= 2 ? haystack.split(" ").includes(term) : haystack.includes(term));
}
export function filterError(f: SearchFilters): string | null {
  if ([f.minAmount, f.maxAmount].some(v => v !== "" && (!Number.isFinite(Number(v)) || Number(v) < 0))) return "Enter a valid round size of zero or more.";
  if (f.minAmount !== "" && f.maxAmount !== "" && Number(f.minAmount) > Number(f.maxAmount)) return "Minimum round size must be less than or equal to the maximum.";
  if (f.after && f.before && f.after > f.before) return "The start date must be on or before the end date.";
  return null;
}
export function searchCompanies(f: SearchFilters, dataset: SearchCompany[] = companies): SearchCompany[] {
  if (filterError(f)) return [];
  return dataset.filter(c => {
    const founders = c.profile?.founders.map(p => `${p.name} ${p.bio}`).join(" ") ?? "";
    const investors = c.profile?.investors.map(i => i.name).join(" ") ?? "";
    const text = `${c.company} ${c.sector} ${SECTOR_ALIASES[c.sector] ?? ""} ${c.stage} ${c.summary} ${founders} ${investors}`;
    // Theme discovery uses business descriptions, not company or people names.
    // Retain descriptions from earlier announcements when the latest is a round update.
    const capabilityText = `${c.sector} ${SECTOR_ALIASES[c.sector] ?? ""} ${c.profile?.description ?? ""} ${c.capabilityText ?? c.summary}`;
    if (!contains(capabilityText, f.query)) return false;
    if (f.sectors.length && !f.sectors.includes(c.sector)) return false;
    if (f.stages.length && !f.stages.includes(c.stage)) return false;
    if ((f.after && c.date < f.after) || (f.before && c.date > f.before)) return false;
    if (f.profilesOnly && !c.profile) return false;
    if (f.founder && !contains(founders, f.founder)) return false;
    if (f.investor && !contains(investors, f.investor)) return false;
    if (f.exclude.split(",").map(s => s.trim()).filter(Boolean).some(t => contains(text, t))) return false;
    if (f.minAmount !== "" || f.maxAmount !== "") {
      if (c.currency !== "USD" || c.amount_millions === null || !comparableBases.has(c.amount_basis)) return false;
      if (f.minAmount !== "" && c.amount_millions < Number(f.minAmount)) return false;
      if (f.maxAmount !== "" && c.amount_millions > Number(f.maxAmount)) return false;
    }
    return true;
  });
}
export function fundingLabel(c: SearchCompany) {
  if (c.amount_millions === null) return c.kind === "announcement" ? "Amount unverified" : "Not disclosed";
  const prefix = c.currency === "USD" ? "$" : c.currency === "EUR" ? "€" : "";
  return `${c.amount_basis.startsWith("lower_bound") ? "Over " : ""}${prefix}${c.amount_millions}M${!c.currency ? " · currency unconfirmed" : ""}`;
}
export function fundingBasis(c: SearchCompany) {
  const labels: Record<string, string> = { sec_amount_sold: "SEC amount sold · cumulative", round: "Announced round", round_total_update: "Updated round total", round_component: "Disclosed round component", mixed_debt_equity: "Combined debt & equity", prior_year_round: "Prior-year round", incremental_extension: "Additional funding", lower_bound: "Reported lower bound", lower_bound_round_update: "Updated lower bound", undisclosed: "Amount unavailable" };
  return labels[c.amount_basis] ?? "Reported funding";
}
