"use client";

import { ChangeEvent, FormEvent, useEffect, useMemo, useRef, useState } from "react";
import { Check, FileText, LoaderCircle, LockKeyhole, RotateCcw, UploadCloud } from "lucide-react";
import { Checkbox } from "@/components/ui/checkbox";
import { Slider } from "@/components/ui/slider";

const SECTORS = ["AI", "Enterprise software", "InsurTech", "HealthTech", "FinTech", "Future of work", "Data infrastructure", "Other"];
const STAGES = ["Pre-seed", "Seed", "Series A", "Series B", "Series C", "Growth"];
const REGIONS = ["North America", "Europe", "Latin America", "Asia-Pacific", "Global / no restriction"];

type FormState = {
  name: string;
  email: string;
  organization: string;
  role: string;
  thesis: string;
  sectors: string[];
  stages: string[];
  region: string;
  geographyNotes: string;
  mustHaveKeywords: string;
  exclusions: string;
  minRoundSize: string;
  maxRoundSize: string;
  companyCount: number;
};

const INITIAL_STATE: FormState = {
  name: "",
  email: "",
  organization: "",
  role: "",
  thesis: "",
  sectors: [],
  stages: [],
  region: "North America",
  geographyNotes: "",
  mustHaveKeywords: "",
  exclusions: "",
  minRoundSize: "",
  maxRoundSize: "",
  companyCount: 25,
};

type SubmitResult = { requestId: string; status: string; message: string };

export function SourcingForm({ initialCriteria, initialFile = null }: { initialCriteria?: Partial<FormState>; initialFile?: File | null }) {
  const [form, setForm] = useState<FormState>(() => ({ ...INITIAL_STATE, ...initialCriteria }));
  const [file, setFile] = useState<File | null>(initialFile);
  const [submitState, setSubmitState] = useState<"idle" | "submitting" | "success" | "error">("idle");
  const [message, setMessage] = useState("");
  const [result, setResult] = useState<SubmitResult | null>(null);
  const fileInput = useRef<HTMLInputElement>(null);

  const criteriaCount = useMemo(() => form.sectors.length + form.stages.length, [form.sectors, form.stages]);

  useEffect(() => {
    const context = typeof document === "undefined" ? undefined : (document as Document & { modelContext?: { registerTool?: (tool: unknown, options?: { signal: AbortSignal }) => void | Promise<void> } }).modelContext;
    if (!context?.registerTool) return;

    const lifecycle = new AbortController();
    const tool = {
      name: "stage_sourcing_request",
      title: "Stage sourcing request",
      description: "Populate the visible venture sourcing form for the user to review. This does not submit or save the request.",
      inputSchema: {
        type: "object",
        properties: {
          thesis: { type: "string" },
          sectors: { type: "array", items: { type: "string", enum: SECTORS } },
          stages: { type: "array", items: { type: "string", enum: STAGES } },
          region: { type: "string", enum: REGIONS },
          companyCount: { type: "integer", minimum: 5, maximum: 100 },
        },
        additionalProperties: false,
      },
      annotations: { readOnlyHint: false, untrustedContentHint: false },
      execute(input: unknown) {
        const value = (input ?? {}) as Partial<FormState>;
        setForm((current) => ({
          ...current,
          ...(typeof value.thesis === "string" ? { thesis: value.thesis } : {}),
          ...(Array.isArray(value.sectors) ? { sectors: value.sectors.filter((item) => SECTORS.includes(item)) } : {}),
          ...(Array.isArray(value.stages) ? { stages: value.stages.filter((item) => STAGES.includes(item)) } : {}),
          ...(typeof value.region === "string" && REGIONS.includes(value.region) ? { region: value.region } : {}),
          ...(typeof value.companyCount === "number" ? { companyCount: Math.min(100, Math.max(5, Math.round(value.companyCount))) } : {}),
        }));
        return { staged: true, submitted: false };
      },
    };
    try {
      void Promise.resolve(context.registerTool(tool, { signal: lifecycle.signal })).catch(() => undefined);
    } catch {
      // WebMCP is optional and must never interrupt the visible form.
    }
    return () => lifecycle.abort();
  }, []);

  function update<K extends keyof FormState>(key: K, value: FormState[K]) {
    setForm((current) => ({ ...current, [key]: value }));
  }

  function toggleList(key: "sectors" | "stages", value: string) {
    setForm((current) => {
      const values = current[key];
      return { ...current, [key]: values.includes(value) ? values.filter((item) => item !== value) : [...values, value] };
    });
  }

  function selectFile(event: ChangeEvent<HTMLInputElement>) {
    const selected = event.target.files?.[0] ?? null;
    if (selected && selected.size > 10 * 1024 * 1024) {
      setMessage("Please choose a file smaller than 10 MB.");
      setSubmitState("error");
      event.target.value = "";
      setFile(null);
      return;
    }
    setFile(selected);
    setMessage("");
    setSubmitState("idle");
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!form.thesis.trim() && !file) {
      setMessage("Add a short thesis description or upload a thesis document.");
      setSubmitState("error");
      return;
    }
    if (!form.sectors.length || !form.stages.length) {
      setMessage("Choose at least one sector and one funding stage.");
      setSubmitState("error");
      return;
    }

    setSubmitState("submitting");
    setMessage("");
    const body = new FormData();
    for (const [key, value] of Object.entries(form)) {
      body.set(key, Array.isArray(value) ? JSON.stringify(value) : String(value));
    }
    if (file) body.set("thesisFile", file);

    try {
      const response = await fetch("/api/requests", { method: "POST", body });
      const payload = (await response.json()) as SubmitResult & { error?: string };
      if (!response.ok) throw new Error(payload.error || "We could not save the request.");
      setResult(payload);
      setSubmitState("success");
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "We could not save the request.");
      setSubmitState("error");
    }
  }

  function reset() {
    setForm(INITIAL_STATE);
    setFile(null);
    setResult(null);
    setMessage("");
    setSubmitState("idle");
    if (fileInput.current) fileInput.current.value = "";
  }

  if (submitState === "success" && result) {
    return (
      <div className="px-6 py-12 sm:px-10 sm:py-16">
        <div className="mx-auto max-w-xl text-center">
          <span className="mx-auto grid h-16 w-16 place-items-center rounded-2xl bg-[#e9f8f3] text-[#117058]"><Check size={30} /></span>
          <p className="mt-6 text-xs font-bold uppercase tracking-[0.18em] text-[#175bc7]">Request saved</p>
          <h3 className="mt-3 text-3xl font-semibold tracking-[-0.035em] text-[#071432]">Your sourcing brief is ready.</h3>
          <p className="mt-4 text-base leading-7 text-[#5b6983]">{result.message}</p>
          <div className="mt-8 rounded-xl border border-[#dce4ef] bg-[#f6f8fc] px-5 py-4 text-left">
            <span className="block text-xs font-bold uppercase tracking-[0.12em] text-[#71809a]">Request ID</span>
            <code className="mt-1 block text-sm font-bold text-[#122657]">{result.requestId}</code>
          </div>
          <button type="button" onClick={reset} className="mt-8 inline-flex items-center gap-2 rounded-xl bg-[#0b1739] px-5 py-3 text-sm font-bold text-white transition hover:bg-[#14275a] focus:outline-none focus:ring-4 focus:ring-[#9bbcff]">
            <RotateCcw size={16} /> Create another request
          </button>
        </div>
      </div>
    );
  }

  return (
    <form onSubmit={submit} className="divide-y divide-[#e2e8f1]">
      <fieldset className="p-6 sm:p-8">
        <legend className="flex w-full items-center gap-3 text-lg font-bold text-[#10234c]"><span className="step-number">1</span> Who is searching?</legend>
        <div className="mt-6 grid gap-5 sm:grid-cols-2">
          <Field label="Your name" required><input required value={form.name} onChange={(e) => update("name", e.target.value)} className="field-input" autoComplete="name" /></Field>
          <Field label="Work email" required><input required type="email" value={form.email} onChange={(e) => update("email", e.target.value)} className="field-input" autoComplete="email" /></Field>
          <Field label="Organization" required><input required value={form.organization} onChange={(e) => update("organization", e.target.value)} className="field-input" autoComplete="organization" /></Field>
          <Field label="Role"><input value={form.role} onChange={(e) => update("role", e.target.value)} className="field-input" placeholder="e.g., Investor, Strategy Lead" /></Field>
        </div>
      </fieldset>

      <fieldset className="p-6 sm:p-8">
        <legend className="flex w-full items-center gap-3 text-lg font-bold text-[#10234c]"><span className="step-number">2</span> What are you looking for?</legend>
        <div className="mt-6 space-y-6">
          <Field label="Investment thesis or search description" hint="Describe the problem areas, customers, technologies, or strategic outcomes that matter.">
            <textarea value={form.thesis} onChange={(e) => update("thesis", e.target.value)} className="field-input min-h-32 resize-y" placeholder="We are looking for early-stage companies that..." />
          </Field>

          <div>
            <span className="field-label">Or upload an existing thesis</span>
            <button type="button" onClick={() => fileInput.current?.click()} className="mt-2 flex w-full items-center gap-4 rounded-xl border border-dashed border-[#9bb0cf] bg-[#f8faff] px-5 py-5 text-left transition hover:border-[#175bc7] hover:bg-[#f1f6ff] focus:outline-none focus:ring-4 focus:ring-[#d8e5ff]">
              <span className="grid h-11 w-11 shrink-0 place-items-center rounded-xl bg-[#e8f0ff] text-[#175bc7]"><UploadCloud size={21} /></span>
              <span className="min-w-0 flex-1">
                <span className="block truncate text-sm font-bold text-[#142650]">{file ? file.name : "Choose a thesis or criteria file"}</span>
                <span className="mt-1 block text-xs text-[#72809a]">PDF, DOCX, TXT, CSV, or Markdown · 10 MB maximum</span>
              </span>
              {file && <FileText size={18} className="shrink-0 text-[#168064]" />}
            </button>
            <input ref={fileInput} onChange={selectFile} type="file" className="sr-only" accept=".pdf,.docx,.txt,.csv,.md,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/plain,text/csv,text/markdown" />
          </div>

          <ChoiceGroup label="Sectors" values={SECTORS} selected={form.sectors} onToggle={(value) => toggleList("sectors", value)} />
          <ChoiceGroup label="Funding stages" values={STAGES} selected={form.stages} onToggle={(value) => toggleList("stages", value)} />
        </div>
      </fieldset>

      <fieldset className="p-6 sm:p-8">
        <legend className="flex w-full items-center gap-3 text-lg font-bold text-[#10234c]"><span className="step-number">3</span> Refine the search</legend>
        <div className="mt-6 grid gap-5 sm:grid-cols-2">
          <Field label="Primary geography"><select value={form.region} onChange={(e) => update("region", e.target.value)} className="field-input">{REGIONS.map((region) => <option key={region}>{region}</option>)}</select></Field>
          <Field label="Geography notes"><input value={form.geographyNotes} onChange={(e) => update("geographyNotes", e.target.value)} className="field-input" placeholder="e.g., US headquarters preferred" /></Field>
          <Field label="Must-have keywords" hint="Separate terms with commas."><input value={form.mustHaveKeywords} onChange={(e) => update("mustHaveKeywords", e.target.value)} className="field-input" placeholder="benefits navigation, claims AI" /></Field>
          <Field label="Exclusions" hint="Markets or business models to avoid."><input value={form.exclusions} onChange={(e) => update("exclusions", e.target.value)} className="field-input" placeholder="consumer gaming, crypto exchange" /></Field>
          <Field label="Minimum round size"><input value={form.minRoundSize} onChange={(e) => update("minRoundSize", e.target.value)} className="field-input" placeholder="$1M" /></Field>
          <Field label="Maximum round size"><input value={form.maxRoundSize} onChange={(e) => update("maxRoundSize", e.target.value)} className="field-input" placeholder="$50M" /></Field>
        </div>

        <div className="mt-7 rounded-2xl bg-[#f3f6fb] p-5 sm:p-6">
          <div className="flex items-end justify-between gap-4">
            <div><span className="field-label">How many companies?</span><p className="mt-1 text-sm text-[#687690]">Choose your requested shortlist size.</p></div>
            <output className="rounded-xl bg-white px-4 py-2 text-2xl font-bold tabular-nums text-[#175bc7] shadow-sm">{form.companyCount}</output>
          </div>
          <Slider aria-label="Number of companies" min={5} max={100} step={5} value={[form.companyCount]} onValueChange={(value) => update("companyCount", value[0] ?? 25)} className="mt-6" />
          <div className="mt-1 flex justify-between text-xs font-semibold text-[#7a879d]"><span>5</span><span>100</span></div>
        </div>
      </fieldset>

      <div className="bg-[#f8faff] p-6 sm:p-8">
        {submitState === "error" && <p role="alert" className="mb-4 rounded-xl border border-[#f0caca] bg-[#fff5f5] px-4 py-3 text-sm font-semibold text-[#9f3030]">{message}</p>}
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <p className="flex max-w-md items-start gap-2 text-xs leading-5 text-[#6b7890]"><LockKeyhole size={15} className="mt-0.5 shrink-0 text-[#175bc7]" /> Only upload information you are authorized to share. Saving a brief records your request; personalized ranking and delivery are not yet automated.</p>
          <button disabled={submitState === "submitting"} type="submit" className="inline-flex min-h-12 items-center justify-center gap-2 rounded-xl bg-[#175bc7] px-6 py-3 text-sm font-bold text-white shadow-[0_10px_24px_rgba(23,91,199,0.24)] transition hover:bg-[#124ba8] focus:outline-none focus:ring-4 focus:ring-[#b8d0ff] disabled:cursor-wait disabled:opacity-70">
            {submitState === "submitting" ? <><LoaderCircle size={17} className="animate-spin" /> Saving request</> : <>Save sourcing request <span aria-hidden="true">→</span></>}
          </button>
        </div>
        <p className="mt-4 text-xs font-semibold text-[#8792a6]">{criteriaCount} sector and stage criteria selected</p>
      </div>
    </form>
  );
}

function Field({ label, hint, required, children }: { label: string; hint?: string; required?: boolean; children: React.ReactNode }) {
  return <label className="block"><span className="field-label">{label}{required && <span className="ml-1 text-[#175bc7]">*</span>}</span>{hint && <span className="mt-1 block text-xs leading-5 text-[#72809a]">{hint}</span>}<span className="mt-2 block">{children}</span></label>;
}

function ChoiceGroup({ label, values, selected, onToggle }: { label: string; values: string[]; selected: string[]; onToggle: (value: string) => void }) {
  return <div><span className="field-label">{label}</span><div className="mt-3 flex flex-wrap gap-2">{values.map((value) => { const active = selected.includes(value); return <label key={value} className={`flex cursor-pointer items-center gap-2 rounded-full border px-4 py-2 text-sm font-semibold transition focus-within:ring-4 focus-within:ring-[#d5e3ff] ${active ? "border-[#175bc7] bg-[#eaf1ff] text-[#104795]" : "border-[#d6deea] bg-white text-[#53627d] hover:border-[#9bb0cf]"}`}><Checkbox checked={active} onCheckedChange={() => onToggle(value)} className="sr-only" />{value}</label>; })}</div></div>;
}
