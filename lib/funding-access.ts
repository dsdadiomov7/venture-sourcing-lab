import { env } from "cloudflare:workers";
import { NextResponse } from "next/server";
import { getChatGPTUser } from "@/app/chatgpt-auth";
import { timingSafeEqual } from "node:crypto";

function scheduledAccess(request: Request) {
  const supplied = request.headers.get("x-funding-refresh-token");
  const expected = env.FUNDING_REFRESH_TOKEN;
  if (!supplied || !expected) return false;
  const a = new TextEncoder().encode(supplied), b = new TextEncoder().encode(expected);
  return a.byteLength === b.byteLength && timingSafeEqual(a, b);
}

export async function mayRefresh(request: Request) {
  const user = await getChatGPTUser();
  const owner = user && env.FUNDING_OWNER_EMAIL && user.email.toLowerCase() === env.FUNDING_OWNER_EMAIL.toLowerCase();
  if (!owner && !scheduledAccess(request)) return NextResponse.json({ error: "Owner access required" }, { status: 403 });
  const origin = request.headers.get("origin");
  if (origin && origin !== new URL(request.url).origin) return NextResponse.json({ error: "Cross-origin refresh is not allowed" }, { status: 403 });
  return null;
}
