/** Chart.js helper utilities */
const chartDefaults = {
    responsive: true,
    maintainAspectRatio: true,
    plugins: {
        legend: { labels: { color: '#ccc', font: { size: 11 } } }
    },
    scales: {
        x: { ticks: { color: '#888' }, grid: { color: 'rgba(255,255,255,0.05)' } },
        y: { ticks: { color: '#888' }, grid: { color: 'rgba(255,255,255,0.05)' } }
    }
};

const purpleGradient = ['#8a2be2', '#c56cff', '#c04cff', '#a855f7', '#7c3aed'];

function createChart(canvasId, type, labels, data, options = {}) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;
    return new Chart(ctx, {
        type,
        data: {
            labels,
            datasets: [{
                data,
                backgroundColor: type === 'line' ? 'rgba(138,43,226,0.2)' : purpleGradient,
                borderColor: '#c56cff',
                borderWidth: type === 'line' ? 2 : 1,
                fill: type === 'line',
                tension: 0.4,
            }]
        },
        options: { ...chartDefaults, ...options }
    });
}

function createGauge(canvasId, value) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;
    return new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Score', 'Remaining'],
            datasets: [{
                data: [value, 100 - value],
                backgroundColor: ['#c56cff', '#222'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            cutout: '75%',
            plugins: { legend: { display: false } }
        }
    });
}

function createRadar(canvasId, labels, data) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;
    return new Chart(ctx, {
        type: 'radar',
        data: {
            labels,
            datasets: [{
                data,
                backgroundColor: 'rgba(138,43,226,0.2)',
                borderColor: '#c56cff',
                pointBackgroundColor: '#c56cff'
            }]
        },
        options: {
            responsive: true,
            scales: { r: { ticks: { color: '#888', backdropColor: 'transparent' }, grid: { color: 'rgba(255,255,255,0.1)' }, pointLabels: { color: '#ccc' } } },
            plugins: { legend: { display: false } }
        }
    });
}

async function loadChartsFromAPI(apiUrl) {
    try {
        const res = await fetch(apiUrl);
        const data = await res.json();
        if (typeof renderDashboardCharts === 'function') {
            renderDashboardCharts(data);
        }
        return data;
    } catch (err) {
        console.error('Chart load error:', err);
    }
}
