
# BBC News Search Engine

Information Retrieval & Web Search Project (DSC3101)

## Project Overview

A search engine built using the BBC News dataset containing 2,225 news articles across five categories.

The application supports:
- TF-IDF document ranking.
- Cosine similarity.
- Boolean AND and OR search.
- Category filtering.
- Top-10 search results.
- Relevance judgments.
- Search evaluation using Precision@10, Recall, Average Precision, and MAP.

## Dataset

The dataset contains five categories:

- Business
- Entertainment
- Politics
- Sport
- Tech

Dataset source:
https://mlg.ucd.ie/files/datasets/bbc-fulltext.zip

Files:
- data/bbc_raw.csv: downloaded original articles.
- data/bbc_processed.csv: processed articles used by the search engine.

Run the download script:

```bash
python download_data.py
```

## Project Structure

```text
BBC-News-Search-Engine/
├── backend.py
├── backend_backup.py
├── download_data.py
├── evaluation.py
├── run_evaluation.py
├── evaluation_judgments.json
├── test_queries.csv
├── evaluation_results.csv
├── requirements.txt
├── data/
│   ├── bbc_raw.csv
│   └── bbc_processed.csv
├── index/
│   ├── inverted_index.json
│   └── df_frequency.json
├── static/
│   └── script.js
└── templates/
    └── index.html
```

## Installation

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Download NLTK stopwords if required by the preprocessing environment.

## Run the Application

```bash
python backend.py
```

Open:

http://127.0.0.1:5000

## Search Methods

### TF-IDF

Documents are ranked using TF-IDF weights and cosine similarity.

### Boolean Search

Supports:
- AND: documents containing all query terms.
- OR: documents containing at least one query term.

### Category Filtering

Users can filter search results by news category.

## Evaluation

Test queries are stored in `test_queries.csv`.

Relevance judgments are stored in `evaluation_judgments.json`.

Run the evaluation:

```bash
python run_evaluation.py
```

The evaluation script generates:

```text
evaluation_results.csv
```

Metrics:
- Precision@10
- Recall
- Average Precision
- Mean Average Precision

Evaluation metrics depend on the completeness of the relevance judgments.

## Team Project

Course: Information Retrieval & Web Search (DSC3101)

Topic: News Search Engine

Institution: Badr University in Assiut
