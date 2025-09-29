from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()

@router.get("/", response_class=HTMLResponse)
async def frontend():
    """Simple web interface for testing with pie and line chart visualization"""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>MCP Portfolio Server</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 1200px; margin: 50px auto; padding: 20px; }
            .upload-area { border: 2px dashed #ccc; padding: 20px; text-align: center; margin: 20px 0; }
            .query-area { margin: 20px 0; }
            input[type="file"] { margin: 10px 0; }
            textarea { width: 100%; height: 100px; margin: 10px 0; padding: 10px; border: 1px solid #ccc; border-radius: 4px; }
            button { background: #007cba; color: white; padding: 10px 20px; border: none; cursor: pointer; border-radius: 4px; font-size: 14px; }
            button:hover { background: #005a8b; }
            .result { background: #f5f5f5; padding: 15px; margin: 10px 0; border-radius: 5px; }
            .chart-container {display: flex; gap: 40px; margin-top: 20px; justify-content: center; flex-wrap: nowrap; flex-direction: column; align-items: flex-start; }
            .chart-canvas { flex: 1; min-width: 300px; max-width: 500px; margin-left: 250px; margin-top: 20px; }
            .chart-wrapper { text-align: start; }
            .metrics-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin: 15px 0; }
            .metric-card { background: white; padding: 15px; border-radius: 8px; border: 1px solid #ddd; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            .metric-value { font-size: 24px; font-weight: bold; color: #007cba; }
            .metric-label { font-size: 12px; color: #666; margin-top: 5px; }
            .summary-box { background: white; padding: 20px; border-radius: 8px; border-left: 4px solid #007cba; margin: 20px 0; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            chart-title { font-size: 16px; font-weight: bold; color: #007cba; margin-bottom: 10px; text-align: center; }
        </style>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/3.9.1/chart.min.js"></script>
    </head>
    <body>
        <p>Upload your portfolio CSV and get AI-powered insights with visualizations!</p>
        
        <div class="upload-area">
            <h3>Upload Portfolio CSV</h3>
            <input type="file" id="fileInput" accept=".csv" />
            <button onclick="uploadFile()">Upload</button>
            <div id="uploadResult"></div>
        </div>

        <div class="query-area">
            <h3>Ask Questions About Your Portfolio</h3>
            <textarea id="questionInput" placeholder="Ask questions like: 'What is my portfolio composition?' or 'Which stocks have the highest risk?'"></textarea>
            <button onclick="askQuestion()">Ask Question</button>
            <div id="queryResult"></div>
        </div>

        <script>
            let chartsMap = {};

            function formatNumber(value) {
                if (typeof value !== 'number') return value;
                if (value >= 10000000) return '₹' + (value / 10000000).toFixed(2) + ' Cr';
                if (value >= 100000) return '₹' + (value / 100000).toFixed(2) + ' L';
                if (value >= 1000) return '₹' + (value / 1000).toFixed(2) + 'K';
                if (value < 1 && value > 0) return (value * 100).toFixed(2) + '%';
                return value.toFixed(2);
            }

            function createPieChart(labels, values, containerId) {
                const ctx = document.getElementById(containerId).getContext('2d');
                if (chartsMap[containerId]) chartsMap[containerId].destroy();
                const colors = ['#FF6384','#36A2EB','#FFCE56','#4BC0C0','#9966FF','#FF9F40'];
                const backgroundColor = colors.slice(0, labels.length);
                chartsMap[containerId] = new Chart(ctx, {
                    type: 'pie',
                    data: { labels: labels, datasets: [{ data: values, backgroundColor: backgroundColor }] },
                    options: {
                        responsive: true,
                        plugins: { legend: { position: 'bottom' } }
                    }
                });
            }

            function createLineChart(labels, portfolioValues, indexValues, containerId) {
                const ctx = document.getElementById(containerId).getContext('2d');
                if (chartsMap[containerId]) chartsMap[containerId].destroy();
                chartsMap[containerId] = new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: labels,
                        datasets: [
                            { label: 'Portfolio', data: portfolioValues, borderColor: '#007cba', backgroundColor: 'rgba(0,124,186,0.2)', fill: true, tension: 0.2 },
                            { label: 'Composite Index', data: indexValues, borderColor: '#ff6384', backgroundColor: 'rgba(255,99,132,0.2)', fill: true, tension: 0.2 }
                        ]
                    },
                    options: {
                        responsive: true,
                        plugins: { legend: { position: 'bottom' } },
                        scales: { y: { beginAtZero: false } }
                    }
                });
            }

            async function uploadFile() {
                const fileInput = document.getElementById('fileInput');
                const file = fileInput.files[0];

                if (!file) {
                    alert('Please select a CSV file first.');
                    return;
                }

                const formData = new FormData();
                formData.append('file', file);

                try {
                    const response = await fetch('/upload', {
                        method: 'POST',
                        body: formData
                    });

                    const result = await response.json();

                    document.getElementById('uploadResult').innerHTML = `
                        <div class="result">
                            <h4>Uploaded Successfully</h4>
                        </div>
                    `;

                } catch (error) {
                    document.getElementById('uploadResult').innerHTML = `
                        <div class="result" style="background: #ffebee;">
                            <h4>Error:</h4>
                            <pre>${error.message}</pre>
                        </div>
                    `;
                }
            }

            async function askQuestion() {
                const question = document.getElementById('questionInput').value;
                if (!question.trim()) { alert('Please enter a question'); return; }
                document.getElementById('queryResult').innerHTML = '<div class="result"><h4>Analyzing...</h4><p>Please wait while we process your portfolio data...</p></div>';

                try {
                    const response = await fetch('/query', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question: question }) });
                    const result = await response.json();
                    const answer = result.answer || {};
                    const metrics = answer.metrics || {};
                    const summary = answer.summary || "No summary available.";
                    const charts = answer.charts || {};

                    // Metrics HTML
                    let metricsHtml = '';
                    if (Object.keys(metrics).length > 0) {
                        metricsHtml = '<h4>Key Metrics:</h4><div class="metrics-grid">';
                        for (let key in metrics) {
                            const value = metrics[key];
                            const formattedValue = formatNumber(value);
                            const label = key.replace(/_/g, ' ').replace(/\\b\\w/g, l => l.toUpperCase());
                            metricsHtml += `<div class="metric-card"><div class="metric-value">${formattedValue}</div><div class="metric-label">${label}</div></div>`;
                        }
                        metricsHtml += '</div>';
                    } else { metricsHtml = '<h4>Metrics:</h4><p>No metrics available.</p>'; }

                    // Chart HTML
                    let chartHtml = '';
                    if (charts.top_holdings && charts.sector_allocation && charts.performance_vs_index) {
                        chartHtml = `
                            <div class="chart-container">
                                <div class="chart-wrapper">
                                    <div class="chart-title">Top Holdings</div>
                                    <div class= "chart-canvas">
                                        <canvas id="topHoldingsChart"></canvas>
                                    </div>
                                </div>
                                <div class="chart-wrapper">
                                    <div class="chart-title">Sector Allocation</div>
                                    <div class= "chart-canvas">
                                    <canvas id="sectorChart"></canvas>
                                    </div>
                                </div>
                                <div class="chart-wrapper">
                                    <div class="chart-title">Performance vs Index</div>
                                    <div class= "chart-canvas">
                                    <canvas id="performanceChart"></canvas>
                                    </div>
                                </div>
                            </div>
                        `;
                    }


                    // Render result
                    document.getElementById('queryResult').innerHTML = `
                        <div class="result">
                            <div class="summary-box">
                                <h4>Analysis Summary:</h4>
                                <p style="white-space: pre-wrap; line-height: 1.6;">${summary}</p>
                            </div>
                            ${metricsHtml}
                            ${chartHtml}
                        </div>
                    `;

                    // Top Holdings
                    if (charts.top_holdings && charts.top_holdings.labels && charts.top_holdings.values) {
                        createPieChart(charts.top_holdings["labels"], charts.top_holdings["values"], 'topHoldingsChart');
                    }

                    // Sector Allocation
                    if (charts.sector_allocation && charts.sector_allocation.labels && charts.sector_allocation.values) {
                        createPieChart(charts.sector_allocation["labels"], charts.sector_allocation["values"], 'sectorChart');
                    }

                    // Performance vs Index
                    if (charts.performance_vs_index 
                        && charts.performance_vs_index.labels 
                        && charts.performance_vs_index.portfolio_values 
                        && charts.performance_vs_index.index_values) {
                        createLineChart(
                            charts.performance_vs_index["labels"],
                            charts.performance_vs_index["portfolio_values"],
                            charts.performance_vs_index["index_values"],
                            'performanceChart'
                        );
                    }


                } catch (error) {
                    console.error('Error:', error);
                    document.getElementById('queryResult').innerHTML = `<div class="result" style="background: #ffebee;"><h4>❌ Error:</h4><pre>${error.message}</pre></div>`;
                }
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)
