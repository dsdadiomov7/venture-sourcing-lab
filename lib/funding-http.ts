export class SourceError extends Error {
  constructor(message: string, public status = 0, public retryAt: string | null = null) { super(message); }
}
export async function downloadSource(url: string, options: { host: string; userAgent: string; maxBytes?: number }, redirects = 0): Promise<string> {
  const parsed = new URL(url);
  if (parsed.protocol !== "https:" || parsed.hostname !== options.host || parsed.username || parsed.password || (parsed.port && parsed.port !== "443")) throw new SourceError("Source URL is outside its allowed origin");
  let response: Response;
  try { response = await fetch(url, { redirect: "manual", headers: { "User-Agent": options.userAgent, Accept: "application/rss+xml,application/atom+xml,application/xml,text/xml,text/plain" }, signal: AbortSignal.timeout(20000) }); }
  catch { throw new SourceError("Source request timed out or the network connection failed", 0, new Date(Date.now() + 15 * 60_000).toISOString()); }
  if ([301,302,303,307,308].includes(response.status)) {
    const location = response.headers.get("location");
    await response.body?.cancel();
    if (!location || redirects >= 3) throw new SourceError("Source redirect limit reached");
    return downloadSource(new URL(location, url).href, options, redirects + 1);
  }
  if (!response.ok) {
    const retry = response.headers.get("retry-after");
    const retryMs = retry && /^\d+$/.test(retry) ? Date.now() + Number(retry) * 1000 : Date.parse(retry ?? "");
    const retryAt = response.status === 403 ? "9999-01-01T00:00:00.000Z" : new Date(Math.max(Date.now() + (response.status === 429 ? 60 * 60_000 : 15 * 60_000), Number.isFinite(retryMs) ? retryMs : 0)).toISOString();
    await response.body?.cancel();
    throw new SourceError(response.status === 403 ? "Source refused access (HTTP 403). Paused for configuration review." : `Source returned HTTP ${response.status}`, response.status, retryAt);
  }
  const maxBytes = options.maxBytes ?? 8_000_000;
  if (Number(response.headers.get("content-length") ?? 0) > maxBytes) { await response.body?.cancel(); throw new SourceError("Source exceeded size limit"); }
  const reader = response.body?.getReader(); if (!reader) throw new SourceError("Empty source response");
  const chunks: Uint8Array[] = []; let size = 0;
  while (true) { const part = await reader.read(); if (part.done) break; size += part.value.length; if (size > maxBytes) { await reader.cancel(); throw new SourceError("Source exceeded size limit"); } chunks.push(part.value); }
  const bytes = new Uint8Array(size); let offset = 0;
  for (const chunk of chunks) { bytes.set(chunk, offset); offset += chunk.length; }
  return new TextDecoder().decode(bytes);
}
