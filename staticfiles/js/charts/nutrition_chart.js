var analysisData = JSON.parse(
    document.getElementById('analysisData').textContent
);

var nutritionMen = analysisData.men.nutrition;
var nutritionWomen = analysisData.women.nutrition;

var labels = Object.keys({
    ...nutritionMen,
    ...nutritionWomen
});

var menData = labels.map(l => nutritionMen[l] || 0);
var womenData = labels.map(l => nutritionWomen[l] || 0);

var ctx = document.getElementById("nutritionChart").getContext("2d");

new Chart(ctx, {
    type: "bar",
    data: {
        labels: labels,
        datasets: [
            {
                label: "مردان",
                data: menData,
                backgroundColor: "#36A2EB"
            },
            {
                label: "زنان",
                data: womenData,
                backgroundColor: "#FF6384"
            }
        ]
    },
    options: {
        responsive: true,
        scales: {
            y: {
                beginAtZero: true
            }
        }
    }
});