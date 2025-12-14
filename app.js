document.addEventListener('DOMContentLoaded', () => {
    const analyzeBtn = document.getElementById('analyzeBtn');
    const journalInput = document.getElementById('journalInput');
    const resultSection = document.getElementById('resultSection');
    const scoreValue = document.getElementById('scoreValue');
    const feedbackText = document.getElementById('feedbackText');
    const ctx = document.getElementById('sentimentChart').getContext('2d');

    const loadingDiv = document.getElementById('loading');

    let sentimentChart;

    // Load history on startup
    fetchHistory();

    analyzeBtn.addEventListener('click', async () => {
        const text = journalInput.value.trim();
        if (!text) return;

        // Show loading
        loadingDiv.classList.remove('hidden');
        resultSection.classList.add('hidden');

        try {
            const response = await fetch('http://localhost:5001/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ text })
            });

            const data = await response.json();

            if (data.error) {
                alert(data.error);
                return;
            }

            displayResults(data);
            fetchHistory(); // Refresh history
        } catch (error) {
            console.error('Error:', error);
            alert('分析中にエラーが発生しました。サーバーが起動しているか確認してください。');
        } finally {
            // Hide loading
            loadingDiv.classList.add('hidden');
        }
    });

    function displayResults(data) {
        resultSection.classList.remove('hidden');

        // Animate score
        animateValue(scoreValue, 0, data.score, 1000);

        feedbackText.textContent = data.feedback;

        updateChart(data.emotions);
    }

    // ... (fetchHistory, renderHistory, renderWeeklyChart, deleteEntry, escapeHtml, animateValue remain same) ...

    function updateChart(emotions) {
        if (sentimentChart) {
            sentimentChart.destroy();
        }

        const labels = ['喜び', '怒り', '悲しみ', '安心', '興奮'];
        const data = [
            emotions.joy,
            emotions.anger,
            emotions.sadness,
            emotions.relief,
            emotions.excitement
        ];

        sentimentChart = new Chart(ctx, {
            type: 'radar',
            data: {
                labels: labels,
                datasets: [{
                    label: '感情バランス',
                    data: data,
                    backgroundColor: 'rgba(108, 92, 231, 0.2)',
                    borderColor: 'rgba(108, 92, 231, 1)',
                    pointBackgroundColor: 'rgba(108, 92, 231, 1)',
                    pointBorderColor: '#fff',
                    pointHoverBackgroundColor: '#fff',
                    pointHoverBorderColor: 'rgba(108, 92, 231, 1)',
                    borderWidth: 2,
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    r: {
                        angleLines: {
                            display: true,
                            color: 'rgba(0,0,0,0.1)'
                        },
                        suggestedMin: 0,
                        suggestedMax: 100,
                        ticks: {
                            stepSize: 20,
                            backdropColor: 'transparent'
                        },
                        pointLabels: {
                            font: {
                                family: "'Noto Serif JP', serif",
                                size: 14
                            },
                            color: 'var(--text-color)'
                        }
                    }
                },
                plugins: {
                    legend: {
                        display: false
                    }
                }
            }
        });
    }
});

// Define globally to ensure access from HTML onclick
window.deleteEntry = async (id) => {
    try {
        const response = await fetch(`http://localhost:5001/history/${id}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            // We need to trigger a refresh. Since fetchHistory is inside the DOMContentLoaded scope,
            // we can reload the page or expose fetchHistory.
            // For simplicity and robustness, let's reload the page to ensure fresh state.
            // Or better, we can dispatch a custom event or make fetchHistory global.
            // Let's reload for now as it's the simplest way to ensure sync.
            window.location.reload();
        } else {
            alert('削除に失敗しました。');
        }
    } catch (error) {
        console.error('Error deleting entry:', error);
        alert('エラーが発生しました。');
    }
};
