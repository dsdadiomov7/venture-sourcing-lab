export type Evidence = { source: string; name: string; website: string; evidenceUrl: string; customer: string; product: string; workflow: string };
export function webURL(value?: string | null) {
  try { const url = new URL(value ?? ""); return ["https:", "http:"].includes(url.protocol) && !url.username && !url.password ? url.href : ""; }
  catch { return ""; }
}
export function isEvidence(value: unknown): value is Evidence {
  if (!value || typeof value !== "object") return false;
  const v=value as Partial<Evidence>;
  return [v.source,v.website,v.evidenceUrl].every(x=>typeof x==="string" && x.length<=4096 && !!webURL(x)) &&
    [v.name,v.customer,v.product,v.workflow].every(x=>typeof x==="string" && x.trim().length>0 && x.length<=1200);
}
