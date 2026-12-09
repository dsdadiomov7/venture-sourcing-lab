import model from "./model.json";

const stopped = new Set(model.stop_words);
const vocabulary = new Map(Object.entries(model.vocabulary));
const patterns = model.indicator_order.map(name =>
  new RegExp(model.indicator_patterns[name as keyof typeof model.indicator_patterns])
);
const high = model.classes.indexOf("High"), medium = model.classes.indexOf("Medium");

// Mirror the frozen scikit-learn pipeline: filtered unigrams/bigrams, sublinear TF,
// IDF, L2 normalization, then the six separately weighted workflow indicators.
export function workflowScore(evidence: string) {
  const words = evidence.normalize("NFKD").replace(/\p{M}/gu, "").toLowerCase()
    .match(/[\p{L}\p{N}_]{2,}/gu)?.filter(w => !stopped.has(w)) ?? [];
  const counts = new Map<number, number>();
  function count(term: string) {
    const index = vocabulary.get(term);
    if (index !== undefined) counts.set(index, (counts.get(index) ?? 0) + 1);
  }
  words.forEach((word, i) => { count(word); if (i) count(words[i - 1] + " " + word); });
  let sum = 0;
  for (const [index, frequency] of counts) {
    const weight = (1 + Math.log(frequency)) * model.idf[index];
    counts.set(index, weight); sum += weight * weight;
  }
  const norm = Math.sqrt(sum) || 1;
  const text = evidence.toLowerCase().replace(/[^a-z0-9\n:]+/g, " ");
  const customer = text.split("product:")[0], market = text.split("market:").pop()!;
  const indicators = model.indicator_order.map((name, i) =>
    patterns[i].test(name.endsWith("buyer") ? customer : name === "benefits_market" ? market : text)
  );
  const logits = model.coefficients.map((coefs, k) => {
    let value = model.intercept[k];
    for (const [index, weight] of counts) value += weight / norm * coefs[index];
    indicators.forEach((present, i) => { if (present) value += model.indicator_weight * coefs[model.idf.length + i]; });
    return value;
  });
  const max = Math.max(...logits), exp = logits.map(s => Math.exp(s - max));
  return Number(((exp[medium] + 3 * exp[high]) / exp.reduce((a, b) => a + b, 0)).toFixed(12));
}
