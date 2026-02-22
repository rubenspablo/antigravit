let chart = null;

function showLoading(show) {
    document.getElementById('loading-overlay').style.display = show ? 'flex' : 'none';
}

async function fetchPrices(symbol) {
    showLoading(true);
    try {
        const response = await fetch(`/dashboard/api/prices?symbol=${symbol}`);
        if (!response.ok) throw new Error('Erro ao buscar dados');
        return await response.json();
    } catch (error) {
        console.error(error);
        alert('Não foi possível carregar os dados para ' + symbol);
        return [];
    } finally {
        showLoading(false);
    }
}

function initChart() {
    const ctx = document.getElementById('pricesChart').getContext('2d');
    chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: []
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            plugins: {
                title: {
                    display: true,
                    text: 'Comparação de Preços Normalizados (Base 100)'
                }
            },
            scales: {
                y: {
                    title: {
                        display: true,
                        text: 'Valor Normalizado'
                    }
                }
            }
        }
    });
}

function getRandomColor() {
    const colors = [
        '#2563eb', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6',
        '#ec4899', '#06b6d4', '#475569', '#1e293b', '#cc2d2d'
    ];
    // Tenta pegar uma cor que não está em uso
    const usedColors = chart.data.datasets.map(ds => ds.borderColor);
    for (let c of colors) {
        if (!usedColors.includes(c)) return c;
    }
    return '#' + Math.floor(Math.random() * 16777215).toString(16);
}

async function addSymbolToChart() {
    const symbol = document.getElementById('symbol-select').value;

    // Evitar duplicados
    if (chart.data.datasets.find(ds => ds.label === symbol)) return;

    const data = await fetchPrices(symbol);
    if (data.length === 0) return;

    const dates = data.map(d => d.date);
    const values = data.map(d => d.close);

    // Se é o primeiro dataset, define os labels das datas
    if (chart.data.datasets.length === 0) {
        chart.data.labels = dates;
    }

    const color = getRandomColor();
    chart.data.datasets.push({
        label: symbol,
        data: values,
        borderColor: color,
        backgroundColor: color + '33',
        tension: 0.1,
        fill: false
    });

    updateSymbolsUI();
    chart.update();
}

function removeSymbol(symbol) {
    chart.data.datasets = chart.data.datasets.filter(ds => ds.label !== symbol);

    // Se não sobrar nada, limpa as datas também
    if (chart.data.datasets.length === 0) {
        chart.data.labels = [];
    }

    updateSymbolsUI();
    chart.update();
}

function updateSymbolsUI() {
    const container = document.getElementById('active-symbols');
    container.innerHTML = '';

    chart.data.datasets.forEach(ds => {
        const tag = document.createElement('div');
        tag.className = 'symbol-tag';
        tag.style.borderLeft = `4px solid ${ds.borderColor}`;
        tag.innerHTML = `
            <span>${ds.label}</span>
            <button class="remove-btn" onclick="removeSymbol('${ds.label}')">×</button>
        `;
        container.appendChild(tag);
    });
}

function clearChart() {
    chart.data.labels = [];
    chart.data.datasets = [];
    updateSymbolsUI();
    chart.update();
}

document.addEventListener('DOMContentLoaded', () => {
    initChart();

    document.getElementById('add-symbol-btn').addEventListener('click', addSymbolToChart);
    document.getElementById('clear-chart-btn').addEventListener('click', clearChart);

    // Adicionar o primeiro símbolo automaticamente
    addSymbolToChart();
});
