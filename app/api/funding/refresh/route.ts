import { env } from "cloudflare:workers";
import { NextResponse } from "next/server";
import { getChatGPTUser } from "@/app/chatgpt-auth";
import { refreshFunding } from "@/lib/funding-collector";
import { timingSafeEqual } from "node:crypto";

function scheduledAccess(request: Request) {
  const supplied = request.headers.get("x-funding-refresh-token");
  const expected = env.FUNDING_REFRESH_TOKEN;
  if (!supplied || !expected) return false;
  const a = new TextEncoder().encode(supplied), b = new TextEncoder().encode(expected);
  return a.byteLength === b.byteLength && timingSafeEqual(a, b);
}

export async function POST(request: Request) {
  const user = await getChatGPTUser();
  const owner = user && env.FUNDING_OWNER_EMAIL && user.email.toLowerCase() === env.FUNDING_OWNER_EMAIL.toLowerCase();
  if (!owner && !scheduledAccess(request)) return NextResponse.json({ error: "Owner access required" }, { status: 403 });
  const origin = request.headers.get("origin");
  if (origin && origin !== new URL(request.url).origin) return NextResponse.json({ error: "Cross-origin refresh is not allowed" }, { status: 403 });
  try { const result = await refreshFunding(new URL(request.url).searchParams.get("source") === "sec"); return NextResponse.json(result, { status: result.busy ? 409 : 200 }); }
  catch (error) { console.error("Funding refresh failed", error); return NextResponse.json({ error: "Refresh failed. Existing records have been preserved." }, { status: 503 }); }
}
