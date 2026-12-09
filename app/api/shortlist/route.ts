import { weeklyList, mergeEvidence } from "@/lib/shortlist/store";
import { isFinding } from "@/lib/shortlist/evidence";
import { weeklyCandidates } from "@/lib/shortlist/rank";
import { fundingSnapshot } from "@/lib/funding-store";
import { mayRefresh } from "@/lib/funding-access";

export async function GET() {
  try { return Response.json(await weeklyList(), { headers: { "Cache-Control": "no-store" } }); }
  catch (error) {
    console.error("Weekly shortlist unavailable", error);
    return Response.json({ error: "The weekly feed could not be loaded." }, { status: 503, headers: { "Cache-Control": "no-store" } });
  }
}
export async function POST(request: Request) {
  const denied = await mayRefresh(request);
  if (denied) return denied;
  const rows: unknown = await request.json().catch(()=>null);
  if (!Array.isArray(rows) || !rows.length || rows.length>100 || !rows.every(isFinding))
    return Response.json({error:"Expected 1–100 sourced findings. Dates and customer names each require a supporting URL."},{status:400});
  const feed=await fundingSnapshot(), now=new Date(feed.generatedAt);
  if (rows.some(row => "announcementDate" in row && row.announcementDate && row.announcementDate > now.toISOString().slice(0,10))) {
    return Response.json({error:"An issuer announcement date cannot be in the future."},{status:422});
  }
  const sources=new Set(weeklyCandidates(feed.records,now).map(r=>r.source_url));
  if (rows.some(r=>!sources.has(r.source))) return Response.json({error:"Source is outside this week's candidate pool."},{status:422});
  const saved=await mergeEvidence(now,rows);
  return Response.json(saved ? {saved:rows.length} : {error:"Concurrent update; retry the batch."},{status:saved?200:409});
}
