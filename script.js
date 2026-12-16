
const searchForm = document.getElementById("searchForm");
const queryInput = document.getElementById("query");
const methodSelect = document.getElementById("method");
const operatorSelect = document.getElementById("operator");
const categorySelect = document.getElementById("category");

const resultsContainer = document.getElementById("results");
const resultCount = document.getElementById("resultCount");


function showLoading() {

    resultsContainer.innerHTML = `
        <div class="empty-state">
            <h3>Searching...</h3>
            <p>Please wait while we find the best articles.</p>
        </div>
    `;

    resultCount.textContent = "Loading results...";
}


function showError(message) {

    resultsContainer.innerHTML = `
        <div class="empty-state">
            <h3>Something went wrong</h3>
            <p>${message}</p>
        </div>
    `;

    resultCount.textContent = "Search failed";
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
            </div>
        `;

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
        title.textContent = `Document ${article.doc_id}`;

        const score = document.createElement("p");
        score.style.color = "#60A5FA";

        if (article.score !== null && article.score !== undefined) {
            score.textContent =
                `Similarity Score: ${Number(article.score).toFixed(4)}`;
        } else {
            score.textContent = "Boolean Match";
        }

        const text = document.createElement("p");
        text.style.color = "#94A3B8";
        text.style.lineHeight = "1.8";
        text.textContent = article.text;

        card.appendChild(category);
        card.appendChild(title);
        card.appendChild(score);
        card.appendChild(text);

        resultsContainer.appendChild(card);
    });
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
