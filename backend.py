
from flask import Flask, render_template, request, jsonify
import pandas as pd
import json
import math
import re
import os

from nltk.corpus import stopwords
from nltk.stem import PorterStemmer

import nltk
nltk.download("stopwords", quiet=True)


app = Flask(__name__)

BASE_PATH = os.path.dirname(os.path.abspath(__file__))


# Load dataset and index

df = pd.read_csv(BASE_PATH + "/data/bbc_processed.csv")

with open(BASE_PATH + "/index/inverted_index.json", "r") as f:
    inverted_index = json.load(f)

with open(BASE_PATH + "/index/df_frequency.json", "r") as f:
    df_frequency = json.load(f)


documents = [
    text.split() for text in df["processed_text"]
]

N = len(documents)

stop_words = set(stopwords.words("english"))
stemmer = PorterStemmer()


# Query preprocessing

def preprocess_query(query):

    query = query.lower()

    tokens = re.findall(r"\b[a-z]+\b", query)

    tokens = [
        word for word in tokens
        if word not in stop_words
    ]

    return [stemmer.stem(word) for word in tokens]


# TF calculation

def calculate_tf(document):

    tf = {}

    for word in document:
        tf[word] = tf.get(word, 0) + 1

    return tf


# IDF calculation

def calculate_idf(word):

    frequency = df_frequency.get(word, 0)

    if frequency == 0:
        return 0

    return math.log(N / frequency)


# TF-IDF calculation

def calculate_tfidf(document):

    tf = calculate_tf(document)

    return {
        word: count * calculate_idf(word)
        for word, count in tf.items()
    }


# Build document vectors once

tfidf_documents = [
    calculate_tfidf(document)
    for document in documents
]


# Cosine Similarity

def cosine_similarity(vec1, vec2):

    dot_product = sum(
        vec1[word] * vec2.get(word, 0)
        for word in vec1
    )

    norm1 = math.sqrt(
        sum(value ** 2 for value in vec1.values())
    )

    norm2 = math.sqrt(
        sum(value ** 2 for value in vec2.values())
    )

    if norm1 == 0 or norm2 == 0:
        return 0

    return dot_product / (norm1 * norm2)


# TF-IDF Search using Inverted Index

def search(query, category="All"):

    tokens = preprocess_query(query)

    if not tokens:
        return []

    query_tf = calculate_tf(tokens)

    query_vector = {
        word: count * calculate_idf(word)
        for word, count in query_tf.items()
    }

    candidate_ids = set()

    for word in query_vector:
        candidate_ids.update(inverted_index.get(word, []))

    category = category.strip().lower()

    results = []

    for doc_id in candidate_ids:

        if category != "all":
            if str(df.iloc[doc_id]["category"]).lower() != category:
                continue

        score = cosine_similarity(
            query_vector,
            tfidf_documents[doc_id]
        )

        if score > 0:
            results.append((doc_id, score))

    results.sort(key=lambda x: x[1], reverse=True)

    return results[:10]


# Boolean Search

def boolean_search(query, operator, category="All"):

    tokens = list(set(preprocess_query(query)))

    if not tokens:
        return []

    postings = [
        set(inverted_index.get(word, []))
        for word in tokens
    ]

    if operator == "AND":
        result = set.intersection(*postings)

    elif operator == "OR":
        result = set.union(*postings)

    else:
        return []

    results = sorted(result)

    if category != "All":
        results = [
            doc_id for doc_id in results
            if df.iloc[doc_id]["category"] == category
        ]

    return results[:10]


# Prepare article response

def prepare_article(doc_id, score=None):

    article = df.iloc[doc_id]

    article_text = str(article["processed_text"])
    title = " ".join(article_text.split()[:8]).title()

    return {
        "doc_id": int(doc_id),
        "title": title,
        "category": str(article["category"]),
        "score": round(float(score), 4) if score is not None else None,
        "text": article_text
    }


# Home Page

@app.route("/")
def home():

    return render_template("index.html")


# Search API

@app.route("/api/search", methods=["POST"])
def api_search():

    data = request.get_json(silent=True) or {}

    query = data.get("query", "").strip()
    method = data.get("method", "tfidf").lower()
    operator = data.get("operator", "AND").upper()
    category = data.get("category", "All").lower()

    if not query:
        return jsonify({"error": "Search query is required"}), 400

    if method not in ["tfidf", "boolean"]:
        return jsonify({"error": "Invalid search method"}), 400

    if operator not in ["AND", "OR"]:
        return jsonify({"error": "Invalid Boolean operator"}), 400

    if category != "all":
        if category not in set(df["category"].unique()):
            return jsonify({"error": "Invalid category"}), 400

    if category == "all":
        category = "All"

    if method == "tfidf":

        results = search(query, category)

        articles = [
            prepare_article(doc_id, score)
            for doc_id, score in results
        ]

    else:

        results = boolean_search(query, operator, category)

        articles = [
            prepare_article(doc_id)
            for doc_id in results
        ]

    return jsonify({
        "query": query,
        "method": method,
        "total_results": len(articles),
        "results": articles
    })


import json
import os
from flask import request, jsonify

EVALUATION_FILE = os.path.join(BASE_PATH, "evaluation_judgments.json")


def load_judgments():
    if not os.path.exists(EVALUATION_FILE):
        return {}
    with open(EVALUATION_FILE, "r") as f:
        return json.load(f)


def save_judgments(data):
    with open(EVALUATION_FILE, "w") as f:
        json.dump(data, f, indent=4)


@app.route("/api/evaluation/label", methods=["POST"])
def evaluation_label():
    data = request.get_json() or {}
    query = data.get("query", "").strip().lower()
    category = data.get("category", "All").lower()
    doc_id = data.get("doc_id")
    relevant = data.get("relevant")

    if not query or not isinstance(relevant, bool):
        return jsonify({"error": "Invalid data"}), 400

    try:
        doc_id = int(doc_id)
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid document ID"}), 400

    if not 0 <= doc_id < N:
        return jsonify({"error": "Document not found"}), 404

    key = json.dumps([query, category])
    judgments = load_judgments()
    judgments.setdefault(key, {})[str(doc_id)] = relevant
    save_judgments(judgments)

    return jsonify({"message": "Judgment saved"})


@app.route("/api/evaluation/calculate", methods=["POST"])
def calculate_evaluation():
    data = request.get_json() or {}
    query = data.get("query", "").strip()
    method = data.get("method", "tfidf").lower()
    category = data.get("category", "All")
    operator = data.get("operator", "AND").upper()

    if not query or method not in ["tfidf", "boolean"]:
        return jsonify({"error": "Invalid input"}), 400

    if method == "tfidf":
        results = search(query, category)
        ranked_ids = [doc_id for doc_id, score in results[:10]]
    else:
        ranked_ids = boolean_search(query, operator, category)[:10]

    key = json.dumps([query.lower(), category.lower()])
    judgments = load_judgments().get(key, {})

    if not judgments:
        return jsonify({"error": "Judge documents first"}), 400

    relevant_ids = {
        int(doc_id) for doc_id, value in judgments.items()
        if value is True
    }

    relevant_retrieved = [
        doc_id for doc_id in ranked_ids if doc_id in relevant_ids
    ]

    p10 = len(relevant_retrieved) / 10
    recall = (
        len(relevant_retrieved) / len(relevant_ids)
        if relevant_ids else 0
    )

    count = 0
    precision_sum = 0

    for rank, doc_id in enumerate(ranked_ids, 1):
        if doc_id in relevant_ids:
            count += 1
            precision_sum += count / rank

    ap = precision_sum / len(relevant_ids) if relevant_ids else 0

    return jsonify({
        "precision_at_10": round(p10, 4),
        "recall": round(recall, 4),
        "average_precision": round(ap, 4)
    })



if __name__ == "__main__":

    print("BBC News Search Engine is ready!")
    print("Total Documents:", N)
    print("Unique Terms:", len(inverted_index))

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
