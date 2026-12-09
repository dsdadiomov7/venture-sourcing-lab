export type Founder = { name: string; linkedinUrl: string; sourceUrl: string };
export type Evidence = {
  source: string; name: string; website: string; evidenceUrl: string;
  customer: string; product: string; workflow: string;
  founders?: Founder[];
  announcementDate?: string; announcementUrl?: string;
  customerName?: string; customerStoryUrl?: string;
};
export type Exclusion = { source: string; name: string; exclusion: "not-financing" | "listed-issuer" | "post-series-b"; exclusionUrl: string };
export type Finding = Evidence | Exclusion;
export function webURL(value?: string | null) {
  try { const url = new URL(value ?? ""); return ["https:", "http:"].includes(url.protocol) && !url.username && !url.password ? url.href : ""; }
  catch { return ""; }
}
const shortText = (value: unknown) => typeof value === "string" && value.trim().length > 0 && value.length <= 1200;
const link = (value: unknown) => typeof value === "string" && value.length <= 4096 && Boolean(webURL(value));
function isFounder(value: unknown): value is Founder {
  if (!value || typeof value !== "object") return false;
  const founder = value as Record<string, unknown>;
  if (!shortText(founder.name) || !link(founder.sourceUrl) || typeof founder.linkedinUrl !== "string") return false;
  const profile = webURL(founder.linkedinUrl);
  if (!profile) return false;
  const url = new URL(profile);
  return url.protocol === "https:" && !url.port && !url.search && !url.hash &&
    /^(?:(?:www|[a-z]{2})\.)?linkedin\.com$/.test(url.hostname) &&
    /^\/in\/(?:[a-zA-Z0-9_-]|%[a-fA-F0-9]{2})+\/?$/.test(url.pathname) && !/%2f|%5c/i.test(url.pathname);
}
export function isCalendarDate(value: unknown): value is string {
  if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
  const parsed = new Date(value + "T00:00:00Z");
  return Number.isFinite(parsed.getTime()) && parsed.toISOString().slice(0,10) === value;
}
export function isFinding(value: unknown): value is Finding {
  if (!value || typeof value !== "object") return false;
  const v = value as Record<string,unknown>;
  if (!link(v.source) || !shortText(v.name)) return false;
  if ("exclusion" in v) return ["not-financing","listed-issuer","post-series-b"].some(reason=>reason===v.exclusion) && link(v.exclusionUrl);
  const datesValid = (v.announcementDate === undefined && v.announcementUrl === undefined) ||
    (isCalendarDate(v.announcementDate) && link(v.announcementUrl));
  const storyValid = (v.customerName === undefined && v.customerStoryUrl === undefined) ||
    (shortText(v.customerName) && link(v.customerStoryUrl));
  const foundersValid = v.founders === undefined || (Array.isArray(v.founders) && v.founders.every(isFounder));
  return foundersValid && datesValid && storyValid && link(v.website) && link(v.evidenceUrl) && [v.customer,v.product,v.workflow].every(shortText);
}
