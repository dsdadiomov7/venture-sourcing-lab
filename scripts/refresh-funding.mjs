// Pass a single JSON line {token, action?: "status"} via stdin. Never use CLI secrets.
import readline from "node:readline";
const origin = "https://venture-sourcing-lab.dsdadio.chatgpt.site";
if (process.stdin.isTTY) process.stdin.setRawMode(true);
process.stdout.write("Ready for private input\n");
const input = readline.createInterface({ input: process.stdin, terminal: false });
input.once("line", async line => {
  input.close();
  if (process.stdin.isTTY) process.stdin.setRawMode(false);
  try {
    const { token, action } = JSON.parse(line);
    if (typeof token !== "string" || !token) throw new Error("Missing credential");
    const response = await fetch(origin + "/api/funding" + (action === "status" ? "" : "/refresh"), {
      method: action === "status" ? "GET" : "POST", redirect: "error",
      headers: { "OAI-Sites-Authorization": `Bearer ${token}`, "X-Funding-Refresh-Token": token }, signal: AbortSignal.timeout(300000),
    });
    const raw = await response.text();
    if (!response.headers.get("content-type")?.includes("application/json")) throw new Error(`HTTP ${response.status}; non-JSON response: ${raw.match(/<title>([^<]+)<\/title>/i)?.[1] ?? "upstream response"}`);
    const body = JSON.parse(raw);
    if (action === "status" && Array.isArray(body.records)) {
      console.log(JSON.stringify({ status: response.status, ...body, records: undefined,
        recordCount: body.records.length, currentCount: body.records.filter(r => r.kind !== "pilot").length,
        examples: body.records.filter(r => r.kind !== "pilot").slice(0, 3) }));
    } else console.log(JSON.stringify({ status: response.status, ...body }));
    process.exit(response.ok ? 0 : 1);
  } catch (error) { console.error(error.message); process.exit(1); }
});
