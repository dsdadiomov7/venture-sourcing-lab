"""Apply the saved TF-IDF classifier to company descriptions."""

import re

import numpy as np
from scipy.sparse import csr_matrix, hstack
from scipy.special import softmax
from sklearn.feature_extraction.text import TfidfVectorizer


CL = ["Low", "Medium", "High"]


def workflow_indicators(description, model):
    text = re.sub("[^a-z0-9\n:]+", " ", description.lower())
    customer = text.partition("product:")[0]
    market = text.rsplit("market:", 1)[-1]

    # A product can mention an insurer even when the buyer is a hospital.
    indicators = []
    for name in model["indicator_order"]:
        section = text
        if name.endswith("buyer"):
            section = customer
        elif name == "benefits_market":
            section = market
        pattern = model["indicator_patterns"][name]
        indicators.append(int(re.search(pattern, section) is not None))
    return indicators


def predict(model, rows):
    descriptions = [row["evidence_description"] for row in rows]
    options = dict(model["vectorizer"])
    options["ngram_range"] = tuple(options["ngram_range"])
    vectorizer = TfidfVectorizer(vocabulary=model["vocabulary"], **options)
    vectorizer.idf_ = np.asarray(model["idf"])
    features = vectorizer.transform(descriptions)

    if model["indicator_weight"]:
        indicators = [workflow_indicators(text, model) for text in descriptions]
        weighted = np.asarray(indicators) * model["indicator_weight"]
        features = hstack([features, csr_matrix(weighted)])

    logits = features @ np.asarray(model["coefficients"]).T + np.asarray(model["intercept"])
    probabilities = softmax(logits, axis=1)
    return probabilities[:, [model["classes"].index(grade) for grade in CL]]
