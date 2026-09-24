import { env } from "cloudflare:workers";
import { NextResponse } from "next/server";

const MAX_FILE_SIZE = 10 * 1024 * 1024;
const ALLOWED_EXTENSIONS = new Set(["pdf", "docx", "txt", "csv", "md"]);
const ALLOWED_SECTORS = new Set(["AI", "Enterprise software", "InsurTech", "HealthTech", "FinTech", "Future of work", "Data infrastructure", "Other"]);
const ALLOWED_STAGES = new Set(["Pre-seed", "Seed", "Series A", "Series B", "Series C", "Growth"]);

function text(form: FormData, key: string, maxLength = 4000) {
  return String(form.get(key) ?? "").trim().slice(0, maxLength);
}

function list(form: FormData, key: string, allowed: Set<string>) {
  try {
    const value = JSON.parse(String(form.get(key) ?? "[]"));
    return Array.isArray(value) ? value.filter((item): item is string => typeof item === "string" && allowed.has(item)) : [];
  } catch {
    return [];
  }
}

export async function POST(request: Request) {
  if (!env.DB || !env.BUCKET) {
    return NextResponse.json({ error: "Request storage is temporarily unavailable." }, { status: 503 });
  }

  let form: FormData;
  try {
    form = await request.formData();
  } catch {
    return NextResponse.json({ error: "The request could not be read." }, { status: 400 });
  }

  const name = text(form, "name", 160);
  const email = text(form, "email", 240).toLowerCase();
  const organization = text(form, "organization", 240);
  const role = text(form, "role", 160);
  const thesis = text(form, "thesis", 8000);
  const sectors = list(form, "sectors", ALLOWED_SECTORS);
  const stages = list(form, "stages", ALLOWED_STAGES);
  const companyCount = Math.min(100, Math.max(5, Number(text(form, "companyCount", 3)) || 25));
  const upload = form.get("thesisFile");
  const file = upload instanceof File && upload.size > 0 ? upload : null;

  if (!name || !email || !organization || !email.includes("@")) {
    return NextResponse.json({ error: "Name, organization, and a valid work email are required." }, { status: 400 });
  }
  if (!thesis && !file) {
    return NextResponse.json({ error: "Add a thesis description or upload a thesis file." }, { status: 400 });
  }
  if (!sectors.length || !stages.length) {
    return NextResponse.json({ error: "Select at least one sector and one funding stage." }, { status: 400 });
  }

  let fileKey: string | null = null;
  let fileName: string | null = null;
  let fileType: string | null = null;
  let fileSize: number | null = null;

  if (file) {
    const extension = file.name.split(".").pop()?.toLowerCase() ?? "";
    if (!ALLOWED_EXTENSIONS.has(extension) || file.size > MAX_FILE_SIZE) {
      return NextResponse.json({ error: "Upload a supported file no larger than 10 MB." }, { status: 400 });
    }
    fileKey = `thesis-uploads/${crypto.randomUUID()}.${extension}`;
    fileName = file.name.slice(0, 240);
    fileType = file.type.slice(0, 120);
    fileSize = file.size;
    await env.BUCKET.put(fileKey, file.stream(), { httpMetadata: { contentType: file.type || "application/octet-stream" } });
  }

  const id = crypto.randomUUID();
  const createdAt = new Date().toISOString();
  const searchParameters = JSON.stringify({
    sectors,
    stages,
    region: text(form, "region", 120),
    geographyNotes: text(form, "geographyNotes", 500),
    mustHaveKeywords: text(form, "mustHaveKeywords", 1200),
    exclusions: text(form, "exclusions", 1200),
    minRoundSize: text(form, "minRoundSize", 120),
    maxRoundSize: text(form, "maxRoundSize", 120),
  });

  try {
    await env.DB.prepare(`
      INSERT INTO sourcing_requests (
        id, name, email, organization, role, thesis_description,
        search_parameters_json, company_count, file_key, file_name,
        file_type, file_size, status, created_at
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `).bind(
      id, name, email, organization, role || null, thesis || null,
      searchParameters, companyCount, fileKey, fileName, fileType, fileSize,
      "received", createdAt,
    ).run();
  } catch (error) {
    if (fileKey) await env.BUCKET.delete(fileKey).catch(() => undefined);
    console.error("Failed to save sourcing request", error);
    return NextResponse.json({ error: "We could not save the request. Please try again." }, { status: 500 });
  }

  return NextResponse.json({
    requestId: id,
    status: "received",
    message: `We saved your criteria for a ${companyCount}-company shortlist. Automated matching will be connected in the next release.`,
  }, { status: 201 });
}
