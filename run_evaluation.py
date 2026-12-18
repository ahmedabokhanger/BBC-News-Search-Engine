
import json
import pandas as pd
import backend

queries = pd.read_csv("test_queries.csv")
with open("evaluation_judgments.json", "r") as f:
    judgments = json.load(f)

rows = []
aps = []

for _, row in queries.iterrows():
    query = row["query"].strip()
    category = row["category"].strip().lower()
    operator = row["operator"].strip().upper()

    key = json.dumps([query.lower(), category])
    judged = judgments.get(key, {})

    print("\n" + "=" * 60)
    print("Query:", query)

    if not judged:
        print("PENDING: No relevance judgments available")
        rows.append({
            "Query": query,
            "Category": category,
            "P@10": None,
            "Recall": None,
            "AP": None,
            "Judged Documents": 0,
            "Status": "Pending judgments"
        })
        continue

    relevant_ids = {
        int(doc_id)
        for doc_id, relevant in judged.items()
        if relevant is True
    }

    results = backend.search(query, category)
    ranked_ids = [doc_id for doc_id, score in results[:10]]

    relevant_found = 0
    precision_sum = 0

    for rank, doc_id in enumerate(ranked_ids, start=1):
        if doc_id in relevant_ids:
            relevant_found += 1
            precision_sum += relevant_found / rank

    p10 = relevant_found / 10

    recall = (
        relevant_found / len(relevant_ids)
        if relevant_ids else 0
    )

    ap = (
        precision_sum / len(relevant_ids)
        if relevant_ids else 0
    )

    aps.append(ap)

    print("Relevant judgments:", len(relevant_ids))
    print("Relevant retrieved:", relevant_found)
    print("P@10:", round(p10, 4))
    print("Recall:", round(recall, 4))
    print("AP:", round(ap, 4))

    rows.append({
        "Query": query,
        "Category": category,
        "P@10": round(p10, 4),
        "Recall": round(recall, 4),
        "AP": round(ap, 4),
        "Judged Documents": len(judged),
        "Status": "Calculated"
    })

results_df = pd.DataFrame(rows)
results_df.to_csv("evaluation_results.csv", index=False)

print("\n" + "=" * 60)
print("EVALUATION RESULTS")
print(results_df.to_string(index=False))

if aps:
    map_score = sum(aps) / len(aps)
    print("\nMAP:", round(map_score, 4))
    print("Evaluated queries:", len(aps))
else:
    print("\nMAP: Not available - no judged queries")

print("\nResults saved to evaluation_results.csv")
