function drawChart(data, labels, title) {
    return new Chart(document.getElementById('myChart'), {
        type: 'doughnut',
        data: {
            labels,
            datasets: [{
                label: title,
                data,
                backgroundColor: ['#52796f', '#91b3a2', '#d5b78f', '#8fa5b1', '#cbdbd4', '#769b84'],
                borderWidth: 1
            }]
        },
        options: { responsive: true, maintainAspectRatio: false }
    });
}
