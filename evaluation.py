
import pandas as pd
import backend

queries = pd.read_csv("test_queries.csv")

for _, row in queries.iterrows():
    query = row["query"]
    category = row["category"]
    operator = row["operator"]

    print("\n" + "=" * 60)
    print("Query:", query)
    print("Category:", category)
    print("Operator:", operator)

    tfidf_results = backend.search(query, category)
    boolean_results = backend.boolean_search(
        query, operator, category
    )

    print("\nTF-IDF Results:")
    for doc_id, score in tfidf_results[:10]:
        print("ID:", doc_id, "Score:", round(score, 4))
        print(backend.df.iloc[doc_id]["processed_text"][:150])

    print("\nBoolean Results:")
    for doc_id in boolean_results[:10]:
        print("ID:", doc_id)
        print(backend.df.iloc[doc_id]["processed_text"][:150])
