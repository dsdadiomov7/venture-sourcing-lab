import { NextResponse } from "next/server";
import { fundingSnapshot } from "@/lib/funding-store";

export async function GET() {
  try { return NextResponse.json(await fundingSnapshot(), { headers: { "Cache-Control": "no-store" } }); }
  catch (error) { console.error("Funding search unavailable", error); return NextResponse.json({ error: "Funding data is temporarily unavailable. Your search criteria are preserved." }, { status: 503 }); }
}
