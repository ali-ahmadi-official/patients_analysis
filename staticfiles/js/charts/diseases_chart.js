var analysisData = JSON.parse(
    document.getElementById('analysisData').textContent
);

var menDiseases = analysisData.men.diseases;
var womenDiseases = analysisData.women.diseases;

var labels = [
    "دیابت",
    "فشار خون",
    "بیماری قلبی",
    "سیگار",
    "آسم",
    "آلرژی",
    "ناتوانی جسمی"
];

var menData = [
    menDiseases.diabetes,
    menDiseases.high_blood_pressure,
    menDiseases.ischemic_heart_disease,
    menDiseases.smoking,
    menDiseases.asthma,
    menDiseases.allergy,
    menDiseases.physical_disability
];

var womenData = [
    womenDiseases.diabetes,
    womenDiseases.high_blood_pressure,
    womenDiseases.ischemic_heart_disease,
    womenDiseases.smoking,
    womenDiseases.asthma,
    womenDiseases.allergy,
    womenDiseases.physical_disability
];

var ctx = document.getElementById('diseasesChart').getContext('2d');

new Chart(ctx, {
    type: 'bar',
    data: {
        labels: labels,
        datasets: [
            {
                label: 'مردان',
                data: menData,
                backgroundColor: '#36A2EB'
            },
            {
                label: 'زنان',
                data: womenData,
                backgroundColor: '#FF6384'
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