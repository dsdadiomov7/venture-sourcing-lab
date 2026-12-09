import { NextResponse } from "next/server";
import { refreshFunding } from "@/lib/funding-collector";
import { mayRefresh } from "@/lib/funding-access";

export async function POST(request: Request) {
  const denied = await mayRefresh(request);
  if (denied) return denied;
  try { const result = await refreshFunding(new URL(request.url).searchParams.get("source") === "sec"); return NextResponse.json(result, { status: result.busy ? 409 : 200 }); }
  catch (error) { console.error("Funding refresh failed", error); return NextResponse.json({ error: "Refresh failed. Existing records have been preserved." }, { status: 503 }); }
}
