let absaRows = [];
let absaFilteredRows = [];
let absaPage = 1;
const absaPageSize = 8;
const absaCharts = {};

const absaSentiments = ["Positive", "Negative", "Neutral", "Mixed"];
const absaColors = {
    Positive: "#16a37a",
    Negative: "#e05252",
    Neutral: "#94a3b8",
    Mixed: "#f59e0b"
};

function absaClean(value) {
    return (value ?? "").toString().trim();
}

function absaCount(rows, key) {
    const result = {};
    rows.forEach(row => {
        const value = absaClean(row[key]) || "Unknown";
        result[value] = (result[value] || 0) + 1;
    });
    return result;
}

function absaCreateChart(id, type, labels, datasets, extraOptions = {}) {
    if (absaCharts[id]) absaCharts[id].destroy();

    absaCharts[id] = new Chart(document.getElementById(id), {
        type,
        data: { labels, datasets },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    position: "bottom",
                    labels: {
                        boxWidth: 10,
                        usePointStyle: true, padding: 16, padding: 16,
                        color: "#91a2ba", color: "#91a2ba", font: { size: 10 }
                    }
                }
            },
            scales: type === "doughnut" ? {} : {
                x: {
                    stacked: type === "bar",
                    beginAtZero: true,
                    grid: { display: false },
                    ticks: { precision: 0, color: "#91a2ba", color: "#91a2ba", font: { size: 10 } }
                },
                y: {
                    stacked: type === "bar",
                    grid: { color: "rgba(145,162,186,.12)" },
                    ticks: { color: "#91a2ba", color: "#91a2ba", font: { size: 10 } }
                }
            },
            ...extraOptions
        }
    });
}

function updateAbsaFilters() {
    if (!absaRows.length || typeof filteredRows === "undefined") return;

    const allowedIDs = new Set(filteredRows.map(row => absaClean(row.Review_ID)));

    absaFilteredRows = absaRows.filter(row =>
        allowedIDs.has(absaClean(row.Review_ID))
    );

    absaPage = 1;
    renderAbsaDashboard();
}

function updateBusinessInsightsCounts() {
    const negativeRows = absaRows.filter(row =>
        absaClean(row.Aspect_Sentiment).toLowerCase() === "negative"
    );

    const countAspect = aspect =>
        negativeRows.filter(row =>
            absaClean(row.Aspect) === aspect
        ).length;

    document.getElementById("reliabilityCount").textContent =
        `Product Functionality: ${countAspect("Product Functionality")} | Build Quality: ${countAspect("Build Quality")} | Battery: ${countAspect("Battery")}`;

    document.getElementById("serviceCount").textContent =
        `Returns & Refunds: ${countAspect("Returns & Refunds")}`;

    document.getElementById("audioCount").textContent =
        `Sound Quality: ${countAspect("Sound Quality")}`;
}
function renderAbsaDashboard() {
    const rows = absaFilteredRows;

    const sentimentCounts = absaCount(rows, "Aspect_Sentiment");
    const uniqueReviews = new Set(rows.map(row => absaClean(row.Review_ID)).filter(Boolean));

    document.getElementById("absaRecords").textContent = rows.length.toLocaleString();
    document.getElementById("absaUniqueReviews").textContent = uniqueReviews.size.toLocaleString();
    document.getElementById("absaPositive").textContent = (sentimentCounts.Positive || 0).toLocaleString();
    document.getElementById("absaNegative").textContent = (sentimentCounts.Negative || 0).toLocaleString();

    // Overall sentiment distribution
    absaCreateChart(
        "sentimentChart",
        "doughnut",
        absaSentiments,
        [{
            label: "Aspect records",
            data: absaSentiments.map(s => sentimentCounts[s] || 0),
            backgroundColor: absaSentiments.map(s => absaColors[s]),
            borderWidth: 0
        }]
    );

    // Sentiment comparison by product
    const products = [...new Set(rows.map(row => absaClean(row.Product)).filter(Boolean))].sort();

    const productDatasets = absaSentiments.map(sentiment => ({
        label: sentiment,
        data: products.map(product =>
            rows.filter(row =>
                absaClean(row.Product) === product &&
                absaClean(row.Aspect_Sentiment) === sentiment
            ).length
        ),
        backgroundColor: absaColors[sentiment],
        borderWidth: 0
    }));

    absaCreateChart(
        "productSentimentChart",
        "bar",
        products,
        productDatasets
    );

    // Aspect-level sentiment distribution
    const aspects = [...new Set(rows.map(row => absaClean(row.Aspect)).filter(Boolean))].sort();

    const aspectDatasets = absaSentiments.map(sentiment => ({
        label: sentiment,
        data: aspects.map(aspect =>
            rows.filter(row =>
                absaClean(row.Aspect) === aspect &&
                absaClean(row.Aspect_Sentiment) === sentiment
            ).length
        ),
        backgroundColor: absaColors[sentiment],
        borderWidth: 0
    }));

    absaCreateChart(
        "aspectChart",
        "bar",
        aspects,
        aspectDatasets,
        {
            indexAxis: "y",
            plugins: {
                legend: {
                    display: true,
                    position: "bottom",
                    labels: { boxWidth: 10, usePointStyle: true, padding: 16, padding: 16, color: "#91a2ba", color: "#91a2ba", font: { size: 10 } }
                }
            }
        }
    );

    renderAbsaTable();
}

function renderAbsaTable() {
    const body = document.getElementById("absaRows");
    const start = (absaPage - 1) * absaPageSize;
    const rows = absaFilteredRows.slice(start, start + absaPageSize);

    body.innerHTML = "";

    if (!rows.length) {
        body.innerHTML = '<tr><td colspan="4" class="loading">No matching aspect records found.</td></tr>';
    }

    rows.forEach(row => {
        const tr = document.createElement("tr");

        const values = [
    absaClean(row.Product) || "Unknown",
    absaClean(row.Aspect) || "Unknown",
    absaClean(row.Aspect_Context) || "Not available",
    absaClean(row.Aspect_Sentiment) || "Unknown"
];

        values.forEach((value, index) => {
            const td = document.createElement("td");
            td.textContent = value;

            if (index === 0) td.className = "product";

            if (index === 2) {
                td.className = "review-text";
                td.style.maxWidth = "360px";
                td.style.whiteSpace = "normal";
            }

            if (index === 3) {
                const tag = document.createElement("span");
                tag.className = "tag";
                tag.textContent = value;
                tag.style.backgroundColor = absaColors[value] || "#eef3ff";
                tag.style.color = value === "Neutral" ? "#263445" : "#ffffff";
                td.innerHTML = "";
                td.appendChild(tag);
            }

            if (index === 5) {
                td.style.fontSize = "10px";
            }

            tr.appendChild(td);
        });

        body.appendChild(tr);
    });

    const total = absaFilteredRows.length;
    const pages = Math.max(1, Math.ceil(total / absaPageSize));

    document.getElementById("absaTableCount").textContent = total + " aspect records";
    document.getElementById("absaPageInfo").textContent =
        total ? `Showing ${start + 1}–${Math.min(start + absaPageSize, total)} of ${total}` : "0 records";

    document.getElementById("absaPrevBtn").disabled = absaPage <= 1;
    document.getElementById("absaNextBtn").disabled = absaPage >= pages;
}

document.getElementById("absaPrevBtn").addEventListener("click", () => {
    if (absaPage > 1) {
        absaPage--;
        renderAbsaTable();
    }
});

document.getElementById("absaNextBtn").addEventListener("click", () => {
    if (absaPage < Math.ceil(absaFilteredRows.length / absaPageSize)) {
        absaPage++;
        renderAbsaTable();
    }
});

// Synchronize ABSA with the original dashboard filters
["productFilter", "sourceFilter", "ratingFilter", "searchInput"].forEach(id => {
    document.getElementById(id).addEventListener("input", updateAbsaFilters);
    document.getElementById(id).addEventListener("change", updateAbsaFilters);
});

// Load ABSA detail dataset
Papa.parse("data/absa_results_v5_candidate.csv", {
    download: true,
    header: true,
    skipEmptyLines: true,
    dynamicTyping: false,

    complete: result => {
        absaRows = result.data.filter(row =>
            absaClean(row.Review_ID) &&
            absaClean(row.Aspect) &&
            absaClean(row.Aspect_Sentiment)
        );

        updateBusinessInsightsCounts();
        updateAbsaFilters();
        console.log("ABSA dataset loaded:", absaRows.length, "aspect records");
    },

    error: error => {
        document.getElementById("absaRows").innerHTML =
            `<tr><td colspan="6" class="loading error">Could not load ABSA CSV: ${error.message}</td></tr>`;
    }
});






