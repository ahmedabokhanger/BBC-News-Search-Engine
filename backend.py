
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


# TF-IDF Search

def search(query, category="All"):

    tokens = preprocess_query(query)

    if not tokens:
        return []

    query_tf = calculate_tf(tokens)

    query_vector = {
        word: count * calculate_idf(word)
        for word, count in query_tf.items()
    }

    results = []

    for doc_id, doc_vector in enumerate(tfidf_documents):

        if category != "All":
            if df.iloc[doc_id]["category"] != category:
                continue

        score = cosine_similarity(
            query_vector,
            doc_vector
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

    return {
        "doc_id": int(doc_id),
        "category": str(article["category"]),
        "score": round(float(score), 4) if score is not None else None,
        "text": str(article["processed_text"][:500])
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


if __name__ == "__main__":

    print("BBC News Search Engine is ready!")
    print("Total Documents:", N)
    print("Unique Terms:", len(inverted_index))

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
