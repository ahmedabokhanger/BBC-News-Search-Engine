
import pandas as pd

df = pd.read_csv("evaluation_results.csv")

print("=" * 60)
print("FAILURE ANALYSIS")
print("=" * 60)

for _, row in df.iterrows():
    print("\nQuery:", row["Query"])
    print("Category:", row["Category"])

    if row["Status"] != "Calculated":
        print("Status: Pending judgments")
        continue

    print("Precision@10:", row["P@10"])
    print("Recall:", row["Recall"])
    print("AP:", row["AP"])

    if row["P@10"] < 0.5:
        print("Issue: Low precision - irrelevant documents in top results.")

    if row["Recall"] < 0.5:
        print("Issue: Low recall - relevant documents were missed.")

    if row["P@10"] >= 0.8 and row["Recall"] >= 0.8:
        print("Performance: Good retrieval performance.")

print("\nAnalysis completed.")
