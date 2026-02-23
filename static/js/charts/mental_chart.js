var analysisData = JSON.parse(
    document.getElementById('analysisData').textContent
);

var menMental = analysisData.men.mental_health;
var womenMental = analysisData.women.mental_health;

var labels = ["نرمال", "خفیف", "متوسط", "شدید", "بسیار شدید"];

function extractData(data, key) {
    return labels.map(l => data[key][l] || 0);
}

// ---------- Depression Chart ----------
new Chart(document.getElementById("depressionChart"), {
    type: "bar",
    data: {
        labels: labels,
        datasets: [
            {
                label: "مردان - افسردگی",
                data: extractData(menMental, "depression"),
                backgroundColor: "#48A111"
            },
            {
                label: "زنان - افسردگی",
                data: extractData(womenMental, "depression"),
                backgroundColor: "#F2B50B"
            }
        ]
    },
    options: {
        responsive: true,
        scales: {
            x: { stacked: true },
            y: { stacked: true, beginAtZero: true }
        }
    }
});

// ---------- Anxiety Chart ----------
new Chart(document.getElementById("anxietyChart"), {
    type: "bar",
    data: {
        labels: labels,
        datasets: [
            {
                label: "مردان - اضطراب",
                data: extractData(menMental, "anxiety"),
                backgroundColor: "#DA3D20"
            },
            {
                label: "زنان - اضطراب",
                data: extractData(womenMental, "anxiety"),
                backgroundColor: "#8100D1"
            }
        ]
    },
    options: {
        responsive: true,
        scales: {
            x: { stacked: true },
            y: { stacked: true, beginAtZero: true }
        }
    }
});

// ---------- Stress Chart ----------
new Chart(document.getElementById("stressChart"), {
    type: "bar",
    data: {
        labels: labels,
        datasets: [
            {
                label: "مردان - استرس",
                data: extractData(menMental, "stress"),
                backgroundColor: "#1A3263"
            },
            {
                label: "زنان - استرس",
                data: extractData(womenMental, "stress"),
                backgroundColor: "#E8E2DB"
            }
        ]
    },
    options: {
        responsive: true,
        scales: {
            x: { stacked: true },
            y: { stacked: true, beginAtZero: true }
        }
    }
});