import { env } from "cloudflare:workers";
import { fundingSnapshot } from "@/lib/funding-store";
import type { Finding } from "./evidence";
import { liveShortlist, weekBounds } from "./rank";

const objectKey = (date: Date) => "weekly-shortlist/" + weekBounds(date).start + ".json";
function bucket() {
  if (!env.BUCKET) throw new Error("Weekly evidence storage unavailable");
  return env.BUCKET;
}
async function readEvidence(date: Date) {
  const item = await bucket().get(objectKey(date));
  return { items:item ? await item.json<Finding[]>() : [], etag:item?.etag };
}
export async function weeklyList() {
  const feed = await fundingSnapshot(), now = new Date(feed.generatedAt);
  const { items } = await readEvidence(now);
  return { ...liveShortlist(feed.records, now, items), truncated:feed.truncated };
}
export async function mergeEvidence(now: Date, updates: Finding[]) {
  for (let attempt = 0; attempt < 3; attempt++) {
    const { items,etag } = await readEvidence(now);
    const bySource=new Map(items.map(item=>[item.source,item]));
    for (const item of updates) {
      const prior = bySource.get(item.source);
      const merged = prior && !("exclusion" in prior) && !("exclusion" in item) && prior.website === item.website
        ? { ...prior, ...item } : item;
      bySource.set(item.source, merged);
    }
    const stored=await bucket().put(objectKey(now), JSON.stringify([...bySource.values()]), {
      onlyIf:etag ? { etagMatches:etag } : { etagDoesNotMatch:"*" },
      httpMetadata:{contentType:"application/json"}
    });
    if (stored) return true;
  }
  return false;
}
