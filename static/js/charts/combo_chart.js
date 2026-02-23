var analysisData = JSON.parse(
    document.getElementById('analysisData').textContent
);

var menCombo = analysisData.men.combo_box;
var womenCombo = analysisData.women.combo_box;

// mapping فارسی labels
var comboTitles = {
    high_blood_pressure: "فشار خون",
    diabetes: "دیابت",
    hyperlipidemia: "چربی خون",
    smoking: "سیگار",
    family_history: "سابقه خانوادگی"
};

function sumObjectValues(obj) {
    if (!obj) return 0;
    return Object.values(obj).reduce((a, b) => a + b, 0);
}

Object.keys(comboTitles).forEach(function(comboKey){

    var menData = sumObjectValues(menCombo[comboKey]);
    var womenData = sumObjectValues(womenCombo[comboKey]);

    var ctx = document
        .getElementById("combo_" + comboKey)
        .getContext("2d");

    new Chart(ctx, {
        type: "bar",
        data: {
            labels: ["مردان", "زنان"],
            datasets: [{
                label: comboTitles[comboKey],
                data: [menData, womenData],
                backgroundColor: ["#36A2EB", "#FF6384"]
            }]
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

});