# BBC News Search Engine

**Information Retrieval & Web Search Project (DSC3101)**

An Information Retrieval (IR) project that searches a collection of **2,225 BBC news articles** using two retrieval approaches:

- **TF-IDF with Cosine Similarity** for ranked retrieval.
- **Boolean Retrieval** using `AND` and `OR` operators.

The project includes text preprocessing, an inverted index, document-frequency data, a Flask backend, and a browser-based search interface.

---

## Table of Contents

1. Project Overview
2. Objectives
3. Dataset
4. Technologies
5. Text Preprocessing
6. Information Retrieval Methods
7. Search Evaluation
8. Web Application
9. Project Architecture
10. Project Structure
11. Installation
12. Running the Application
13. API Usage
14. Testing
15. Important Notes
16. Team

---

## 1. Project Overview

The system allows users to search BBC news articles by entering keywords and selecting a retrieval method.

For ranked search, the system calculates TF-IDF weights and compares the query vector with document vectors using cosine similarity. The most similar documents are returned first.

For Boolean search, the system uses an inverted index to retrieve documents that contain either **all** query terms (`AND`) or **at least one** query term (`OR`).

Users can also filter results by news category.

The application returns up to 10 search results and provides relevance evaluation functionality.

## 2. Objectives

- Prepare and normalize BBC news text.
- Build an inverted index mapping terms to document IDs.
- Calculate Document Frequency (DF) for indexed terms.
- Implement TF-IDF document and query representations.
- Rank documents using cosine similarity.
- Implement Boolean AND and OR retrieval.
- Provide category filtering.
- Develop a Flask backend and web-based search interface.
- Evaluate search performance using standard IR metrics.

## 3. Dataset

The project uses the BBC News dataset containing **2,225 articles** across five categories:

- `business`
- `entertainment`
- `politics`
- `sport`
- `tech`

## Dataset

The project uses the BBC News Dataset containing 2,225 articles
across five categories.

- Original dataset: `bbc-text.csv`
- Processed dataset: `data/bbc_processed.csv`

[Download BBC News Dataset](https://storage.googleapis.com/download.tensorflow.org/data/bbc-text.csv)
### Processed Dataset

The processed dataset is included in:

`data/bbc_processed.csv`

It contains two columns:

| Column | Description |
|---|---|
| `category` | Article category |
| `processed_text` | Preprocessed and stemmed article text |

The processed dataset is used directly by the search engine.

The original dataset is an input to the preprocessing workflow and is not required to run the already-built search application.

## 4. Technologies

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pandas | Dataset loading and manipulation |
| NLTK | Stop-word removal and stemming |
| PorterStemmer | Word stemming |
| Regular Expressions | Text tokenization |
| JSON | Storing inverted index and DF |
| Flask | Backend web server and API |
| HTML | Search page structure |
| CSS | User interface styling |
| JavaScript | Search interaction and result display |
| Google Colab | Notebook development and testing |
| Git & GitHub | Version control and project hosting |

## 5. Text Preprocessing

The text preprocessing workflow consists of the following steps:

### A. Case Folding

Convert all text to lowercase so words such as `Football` and `football` are treated as the same term.

### B. Tokenization

Extract alphabetic tokens using regular expressions:

```python
re.findall(r"\b[a-z]+\b", text)
```

### C. Stop-word Removal

Remove common English words using the NLTK English stop-word list.

### D. Stemming

Apply NLTK's `PorterStemmer` to reduce words to their stems.

### E. Save Processed Data

The processed text is joined into a single string and saved in:

`data/bbc_processed.csv`

Only the category and processed text are retained.

## 6. Information Retrieval Methods

### A. Inverted Index

The inverted index maps each term to the list of document IDs containing that term.

Example:

```text
football -> [8, 14, 25, 77]
world    -> [8, 14, 108, 119]
```

The system also calculates Document Frequency (DF), which represents the number of documents containing a particular term.

The index files are:

- `index/inverted_index.json`
- `index/df_frequency.json`

### B. TF-IDF

Term Frequency measures how often a term appears in a document.

Inverse Document Frequency measures how important a term is across the document collection.

The system uses:

\[
IDF(t)=\log\left(\frac{N}{DF(t)}\right)
\]

\[
TFIDF(t,d)=TF(t,d)\times IDF(t)
\]

Where:

- \(N\) is the total number of documents.
- \(DF(t)\) is the number of documents containing term \(t\).

### C. Cosine Similarity

Cosine similarity measures the similarity between the query vector and document vectors.

\[
Cosine(A,B)=\frac{A\cdot B}{\|A\|\|B\|}
\]

Documents are sorted by similarity score in descending order.

### D. Boolean Retrieval

Boolean search uses the inverted index.

**AND**

Returns documents containing all query terms.

**OR**

Returns documents containing at least one query term.

Boolean results are ordered by document ID in the current implementation.

### E. Category Filtering

Users can restrict their search to one of the five news categories or search across all categories.

## 7. Search Evaluation

The project includes an evaluation system to measure search effectiveness.

### Test Queries

The project contains 10 search queries stored in:

`test_queries.csv`

### Relevance Judgments

Relevance judgments are stored in:

`evaluation_judgments.json`

Users can mark retrieved articles as:

- Relevant
- Not Relevant

These judgments are used to evaluate retrieval performance.

### Evaluation Metrics

**Precision@10**

Measures the proportion of relevant documents among the top 10 retrieved results.

**Recall**

Measures the proportion of all judged relevant documents that were retrieved.

**Average Precision (AP)**

Measures the average precision at the positions where relevant documents appear.

**Mean Average Precision (MAP)**

Calculates the mean of Average Precision across evaluated queries.

### Evaluation Files

| File | Purpose |
|---|---|
| `test_queries.csv` | Test queries |
| `evaluation_judgments.json` | Relevance judgments |
| `evaluation_results.csv` | Evaluation metrics |
| `run_evaluation.py` | Runs evaluation |
| `failure_analysis.py` | Analyzes weaker retrieval results |

### Evaluation Results

The latest recorded evaluation produced:

| Metric | Result |
|---|---:|
| Mean Average Precision (MAP) | 0.8661 |
| Evaluated Queries | 10 |

The results depend on the relevance judgments recorded for each query.

To run the evaluation:

```bash
python run_evaluation.py
```

To run failure analysis:

```bash
python failure_analysis.py
```

## 8. Web Application

The project uses Flask as its backend and HTML, CSS, and JavaScript for the frontend.

### Main Features

- Search input.
- TF-IDF and Boolean search selection.
- Boolean AND and OR operators.
- Category filtering.
- Top-10 search results.
- Automatically generated article titles from processed text.
- Similarity scores for TF-IDF results.
- Boolean Match labels for Boolean results.
- Relevance judgment buttons.

### See More / See Less

Each search result initially displays a preview of the article.

Users can click **See More** to display the full processed article text.

The button changes to **See Less** to collapse the article back to its preview.

This feature is implemented independently for each search result.

**Note:** The displayed text is the preprocessed and stemmed version, not the original BBC article wording.

## 9. Project Architecture

The system follows this workflow:

```mermaid
flowchart TD
    A[BBC News Dataset] --> B[Text Preprocessing]
    B --> C[Processed CSV]
    C --> D[Inverted Index and DF]
    C --> E[TF-IDF Document Vectors]
    D --> F[Boolean Retrieval]
    E --> G[TF-IDF Search]
    H[User Search Query] --> I[Flask Backend]
    F --> I
    G --> I
    I --> J[Category Filtering]
    J --> K[Top 10 Results]
    K --> L[HTML CSS JavaScript Interface]
    L --> M[Relevant / Not Relevant]
    M --> N[Evaluation]
    N --> O[Precision Recall AP MAP]
```

### Main Components

1. Dataset: Contains the BBC news articles.
2. Preprocessing: Cleans and normalizes the text.
3. Indexing: Builds the inverted index and DF dictionary.
4. Retrieval: Implements TF-IDF and Boolean search.
5. Backend: Handles requests using Flask.
6. Frontend: Displays search results and user interactions.
7. Evaluation: Measures retrieval effectiveness.

## 10. Project Structure

```text
BBC-News-Search-Engine/
│
├── backend.py
├── build_index.py
├── download_data.py
├── evaluation.py
├── run_evaluation.py
├── failure_analysis.py
│
├── evaluation_judgments.json
├── evaluation_results.csv
├── test_queries.csv
├── requirements.txt
├── README.md
│
├── data/
│   └── bbc_processed.csv
│
├── index/
│   ├── inverted_index.json
│   └── df_frequency.json
│
├── static/
│   ├── script.js
│   └── style.css
│
└── templates/
    └── index.html
```

## 11. Installation

### Requirements

- Python 3.10 or newer recommended.
- pip.
- Project files and processed dataset.

### 1. Clone the Repository

```bash
git clone https://github.com/ahmedabokhanger/BBC-News-Search-Engine.git
cd BBC-News-Search-Engine
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate on Linux/macOS:

```bash
source venv/bin/activate
```

Activate on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download NLTK Stop Words

If required:

```bash
python -c "import nltk; nltk.download('stopwords')"
```

## 12. Running the Application

Make sure the following files exist:

- `data/bbc_processed.csv`
- `index/inverted_index.json`
- `index/df_frequency.json`

Run the Flask backend:

```bash
python backend.py
```

The application listens on port 5000 by default.

Open the local application at:

```text
http://127.0.0.1:5000
```

The project is also deployed on PythonAnywhere. The public deployment URL can be added here:

`[Insert PythonAnywhere application URL]`

## 13. API Usage

### Endpoint

```http
POST /api/search
Content-Type: application/json
```

### Request Fields

| Field | Description | Example |
|---|---|---|
| `query` | Search terms | `football world cup` |
| `method` | `tfidf` or `boolean` | `tfidf` |
| `operator` | Boolean operator | `AND` |
| `category` | Category or `All` | `sport` |

### Example: TF-IDF Search

```bash
curl -X POST http://127.0.0.1:5000/api/search \
-H "Content-Type: application/json" \
-d '{
  "query": "football world cup",
  "method": "tfidf",
  "operator": "AND",
  "category": "All"
}'
```

### Example: Boolean AND Search

```bash
curl -X POST http://127.0.0.1:5000/api/search \
-H "Content-Type: application/json" \
-d '{
  "query": "football world",
  "method": "boolean",
  "operator": "AND",
  "category": "sport"
}'
```

The API returns JSON containing search information and the retrieved articles.

## 14. Testing

The project was tested using Flask's test client.

Example tests include:

- TF-IDF search for `oil prices rise`.
- Boolean AND search for `football world`.
- Boolean OR search for `football world`.
- Category filtering using `sport` and `business`.

The tests verify HTTP responses, result counts, document IDs, categories, titles, and similarity scores.

The evaluation scripts also test retrieval effectiveness using the saved relevance judgments.

## 15. Important Notes

- The processed dataset contains 2,225 articles.
- The backend uses the processed CSV and JSON index files.
- Document IDs correspond to zero-based row positions in the processed dataset.
- Keep the CSV row order unchanged after building the index.
- The inverted index and DF dictionary must be generated from the same processed dataset.
- Boolean results are ordered by document ID, not by similarity score.
- Article titles are generated from the first words of processed text.
- See More displays the full processed article text.
- Evaluation metrics depend on the completeness and correctness of relevance judgments.
- The raw dataset is not required to run the application when the processed dataset and index files are already included.

## 16. Team

- Ahmed Mahmoud Ahmed
- Ahmed Ehab Abou El-Yazid
- Ahmed Ali Ahmed
- Ahmed Abokhanger

**Course:** Information Retrieval & Web Search (DSC3101)

**Project:** BBC News Search Engine

**University:** Badr University in Assiut

**School:** Artificial Intelligence & Data Management

---

## License

This repository was prepared as an academic course project. Add a license file if you intend to distribute or reuse the project under specific terms.
