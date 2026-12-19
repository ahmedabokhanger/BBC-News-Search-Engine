
const searchForm = document.getElementById("searchForm");
const queryInput = document.getElementById("query");
const methodSelect = document.getElementById("method");
const operatorSelect = document.getElementById("operator");
const categorySelect = document.getElementById("category");
const resultsContainer = document.getElementById("results");
const resultCount = document.getElementById("resultCount");

let currentSearchData = null;

function showLoading() {
    resultsContainer.innerHTML = `
        <div class="empty-state">
            <h3>Searching...</h3>
            <p>Please wait while we find the best articles.</p>
        </div>`;
    resultCount.textContent = "Loading results...";
}

function showError(message) {
    resultsContainer.textContent = message;
    resultCount.textContent = "Search failed";
}

async function saveJudgment(docId, relevant, button) {
    const payload = {
        query: currentSearchData.query,
        category: currentSearchData.category,
        doc_id: docId,
        relevant: relevant
    };

    try {
        const response = await fetch("/api/evaluation/label", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Could not save judgment");
        }

        const card = button.closest(".search-section");
        card.querySelectorAll(".judgment-button").forEach(btn => {
            btn.style.opacity = "0.5";
        });

        button.style.opacity = "1";
        button.textContent = relevant ? "✓ Relevant" : "✓ Not Relevant";

    } catch (error) {
        alert(error.message);
    }
}

async function calculateEvaluation() {
    const output = document.getElementById("evaluationOutput");

    output.textContent = "Calculating evaluation...";

    try {
        const response = await fetch("/api/evaluation/calculate", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(currentSearchData)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Evaluation failed");
        }

        output.innerHTML = "";

        const metrics = [
            ["Precision@10", data.precision_at_10],
            ["Recall", data.recall],
            ["Average Precision", data.average_precision]
        ];

        metrics.forEach(([name, value]) => {
            const item = document.createElement("div");
            item.className = "search-section";
            item.style.display = "inline-block";
            item.style.margin = "8px";
            item.style.padding = "15px";

            const heading = document.createElement("h3");
            heading.textContent = name;

            const result = document.createElement("p");
            result.textContent = `${(value * 100).toFixed(2)}%`;

            item.appendChild(heading);
            item.appendChild(result);
            output.appendChild(item);
        });

        const note = document.createElement("p");
        note.textContent =
            "Metrics are based on the documents judged for this query.";
        output.appendChild(note);

    } catch (error) {
        output.textContent = error.message;
    }
}

function displayResults(data) {
    const results = data.results || [];

    resultCount.textContent =
        `${data.total_results} results found`;

    if (results.length === 0) {
        resultsContainer.innerHTML = `
            <div class="empty-state">
                <h3>No Results Found</h3>
                <p>Try another search query.</p>
            </div>`;
        return;
    }

    resultsContainer.innerHTML = "";

    results.forEach(article => {
        const card = document.createElement("div");
        card.className = "search-section";
        card.style.marginBottom = "20px";

        const category = document.createElement("span");
        category.className = "status";
        category.textContent = article.category.toUpperCase();

        const title = document.createElement("h3");
        title.style.margin = "15px 0";
        title.textContent = article.title || `Document ${article.doc_id}`;

        const score = document.createElement("p");
        score.style.color = "#60A5FA";

        score.textContent = article.score !== null &&
            article.score !== undefined
            ? `Similarity Score: ${Number(article.score).toFixed(4)}`
            : "Boolean Match";

        const text = document.createElement("p");
        text.style.color = "#94A3B8";
        text.style.lineHeight = "1.8";

        const fullText = article.text || "";
        const previewLength = 300;
        let expanded = false;

        text.textContent = fullText.length > previewLength
            ? fullText.substring(0, previewLength) + "..."
            : fullText;

        const moreButton = document.createElement("button");
        moreButton.className = "judgment-button";
        moreButton.textContent = "See More";

        moreButton.onclick = () => {
            expanded = !expanded;

            text.textContent = expanded
                ? fullText
                : fullText.substring(0, previewLength) + "...";

            moreButton.textContent = expanded
                ? "See Less"
                : "See More";
        };

        const relevantButton = document.createElement("button");
        relevantButton.className = "judgment-button";
        relevantButton.textContent = "Relevant";
        relevantButton.style.margin = "10px 5px";
        relevantButton.onclick = () =>
            saveJudgment(article.doc_id, true, relevantButton);

        const notRelevantButton = document.createElement("button");
        notRelevantButton.className = "judgment-button";
        notRelevantButton.textContent = "Not Relevant";
        notRelevantButton.style.margin = "10px 5px";
        notRelevantButton.onclick = () =>
            saveJudgment(article.doc_id, false, notRelevantButton);

        card.appendChild(category);
        card.appendChild(title);
        card.appendChild(score);
        card.appendChild(text);

        if (fullText.length > previewLength) {
            card.appendChild(moreButton);
        }

        card.appendChild(relevantButton);
        card.appendChild(notRelevantButton);

        resultsContainer.appendChild(card);
    });

    const evaluationSection = document.createElement("section");
    evaluationSection.className = "search-section";
    evaluationSection.style.marginTop = "25px";
    evaluationSection.style.padding = "20px";

    const heading = document.createElement("h2");
    heading.textContent = "Search Evaluation";

    const description = document.createElement("p");
    description.textContent =
        "Mark the retrieved articles as Relevant or Not Relevant, then calculate the evaluation metrics.";

    const calculateButton = document.createElement("button");
    calculateButton.textContent = "Calculate Evaluation";
    calculateButton.onclick = calculateEvaluation;

    const output = document.createElement("div");
    output.id = "evaluationOutput";
    output.style.marginTop = "15px";

    evaluationSection.appendChild(heading);
    evaluationSection.appendChild(description);
    evaluationSection.appendChild(calculateButton);
    evaluationSection.appendChild(output);

    resultsContainer.appendChild(evaluationSection);
}

searchForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const query = queryInput.value.trim();

    if (!query) {
        showError("Please enter a search query.");
        return;
    }

    const requestData = {
        query: query,
        method: methodSelect.value,
        operator: operatorSelect.value,
        category: categorySelect.value
    };

    currentSearchData = requestData;

    showLoading();

    try {
        const response = await fetch("/api/search", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(requestData)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Server error");
        }

        displayResults(data);

    } catch (error) {
        showError(error.message);
    }
});
