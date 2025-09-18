// Climate Data Dashboard JavaScript
// Simulated data - in a real project, this would come from your SQL queries

// Simulated climate data
const climateData = {
    monthlyRainfall: {
        'North America': [45, 38, 52, 68, 85, 95, 88, 82, 75, 58, 48, 42],
        'South America': [180, 165, 145, 85, 45, 25, 15, 18, 35, 75, 125, 165],
        'Europe': [55, 48, 52, 45, 58, 65, 72, 78, 68, 62, 58, 52],
        'Asia': [25, 32, 48, 85, 125, 185, 225, 198, 145, 85, 45, 28],
        'Africa': [125, 118, 95, 45, 15, 5, 2, 3, 8, 25, 65, 105],
        'Oceania': [95, 88, 78, 52, 35, 28, 25, 28, 42, 58, 75, 85]
    },
    yearlyDistribution: {
        2023: { 'Asia': 35, 'Africa': 22, 'North America': 18, 'South America': 15, 'Europe': 7, 'Oceania': 3 },
        2022: { 'Asia': 38, 'Africa': 20, 'North America': 17, 'South America': 16, 'Europe': 6, 'Oceania': 3 },
        2021: { 'Asia': 33, 'Africa': 24, 'North America': 19, 'South America': 14, 'Europe': 7, 'Oceania': 3 },
        2020: { 'Asia': 36, 'Africa': 21, 'North America': 18, 'South America': 15, 'Europe': 7, 'Oceania': 3 },
        2019: { 'Asia': 34, 'Africa': 23, 'North America': 17, 'South America': 16, 'Europe': 7, 'Oceania': 3 }
    },
    trends: {
        years: [2000, 2001, 2002, 2003, 2004, 2005, 2006, 2007, 2008, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023],
        'North America': [580, 595, 612, 588, 605, 618, 632, 598, 615, 628, 642, 635, 651, 618, 632, 645, 658, 632, 645, 612, 628, 655, 638, 642],
        'South America': [1250, 1285, 1198, 1312, 1275, 1298, 1185, 1268, 1295, 1218, 1342, 1275, 1258, 1285, 1298, 1268, 1325, 1288, 1275, 1298, 1312, 1285, 1295, 1268],
        'Europe': [685, 692, 678, 695, 688, 705, 692, 678, 688, 695, 702, 685, 698, 705, 688, 692, 678, 685, 698, 692, 688, 705, 695, 688],
        'Asia': [1850, 1885, 1912, 1868, 1895, 1925, 1888, 1912, 1935, 1898, 1925, 1885, 1912, 1935, 1888, 1898, 1925, 1912, 1885, 1898, 1935, 1925, 1888, 1912],
        'Africa': [925, 948, 912, 968, 935, 952, 925, 948, 965, 932, 958, 925, 942, 965, 928, 935, 952, 928, 942, 958, 932, 945, 965, 938],
        'Oceania': [385, 392, 378, 405, 388, 395, 382, 398, 405, 385, 398, 388, 392, 405, 382, 388, 395, 385, 392, 398, 388, 395, 405, 392]
    }
};

// Chart instances
let rainfallChart, distributionChart, trendsChart;

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    initializeCharts();
    setupEventListeners();
    setupSQLTabs();
    updateRangeLabels();
});

// Initialize all charts
function initializeCharts() {
    createRainfallChart();
    createDistributionChart();
    createTrendsChart();
}

// Create monthly rainfall chart
function createRainfallChart() {
    const ctx = document.getElementById('rainfall-chart').getContext('2d');
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    
    rainfallChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: months,
            datasets: [{
                label: 'All Continents Average',
                data: calculateGlobalAverage(),
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: '#667eea',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false, // This is key!
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Rainfall (mm)'
                    },
                    grid: {
                        color: 'rgba(0,0,0,0.1)'
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            },
            elements: {
                point: {
                    hoverRadius: 8
                }
            }
        }
    });
}

// Create distribution pie chart
function createDistributionChart() {
    const ctx = document.getElementById('distribution-chart').getContext('2d');
    const year = document.getElementById('pie-year-select').value;
    const data = climateData.yearlyDistribution[year];
    
    distributionChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: Object.keys(data),
            datasets: [{
                data: Object.values(data),
                backgroundColor: [
                    '#667eea',
                    '#764ba2',
                    '#f093fb',
                    '#f5576c',
                    '#4facfe',
                    '#00f2fe'
                ],
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false, // Critical for proper sizing
            plugins: {
                legend: {
                    position: 'right',
                    labels: {
                        usePointStyle: true,
                        padding: 20
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.label + ': ' + context.parsed + '%';
                        }
                    }
                }
            }
        }
    });
}

// Create trends line chart
function createTrendsChart() {
    const ctx = document.getElementById('trends-chart').getContext('2d');
    const years = climateData.trends.years;
    
    const datasets = [];
    const colors = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe'];
    let colorIndex = 0;
    
    Object.keys(climateData.trends).forEach(continent => {
        if (continent !== 'years') {
            datasets.push({
                label: continent,
                data: climateData.trends[continent],
                borderColor: colors[colorIndex],
                backgroundColor: colors[colorIndex] + '20',
                borderWidth: 2,
                fill: false,
                tension: 0.1,
                pointRadius: 3,
                pointHoverRadius: 6
            });
            colorIndex++;
        }
    });
    
    trendsChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: years,
            datasets: datasets
        },
        options: {
            responsive: true,
            maintainAspectRatio: false, // Essential for container sizing
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                }
            },
            scales: {
                y: {
                    beginAtZero: false,
                    title: {
                        display: true,
                        text: 'Annual Rainfall (mm)'
                    },
                    grid: {
                        color: 'rgba(0,0,0,0.1)'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Year'
                    },
                    grid: {
                        display: false
                    }
                }
            },
            interaction: {
                intersect: false,
                mode: 'index'
            }
        }
    });
}

// Calculate global average for all continents
function calculateGlobalAverage() {
    const months = 12;
    const continents = Object.keys(climateData.monthlyRainfall);
    const globalAverage = [];
    
    for (let month = 0; month < months; month++) {
        let total = 0;
        continents.forEach(continent => {
            total += climateData.monthlyRainfall[continent][month];
        });
        globalAverage.push(Math.round(total / continents.length));
    }
    
    return globalAverage;
}

// Setup event listeners
function setupEventListeners() {
    // Continent selection
    document.getElementById('continent-select').addEventListener('change', updateRainfallChart);
    
    // Year range sliders
    document.getElementById('start-year').addEventListener('input', updateRangeLabels);
    document.getElementById('end-year').addEventListener('input', updateRangeLabels);
    document.getElementById('start-year').addEventListener('change', updateRainfallChart);
    document.getElementById('end-year').addEventListener('change', updateRainfallChart);
    
    // Pie chart year selection
    document.getElementById('pie-year-select').addEventListener('change', updateDistributionChart);
}

// Update rainfall chart based on selected continent and year range
function updateRainfallChart() {
    const selectedContinent = document.getElementById('continent-select').value;
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    
    let data, label;
    
    if (selectedContinent === 'all') {
        data = calculateGlobalAverage();
        label = 'Global Average';
    } else {
        data = climateData.monthlyRainfall[selectedContinent];
        label = selectedContinent;
    }
    
    rainfallChart.data.datasets[0].data = data;
    rainfallChart.data.datasets[0].label = label;
    rainfallChart.update('active');
    
    // Add subtle animation effect
    setTimeout(() => {
        rainfallChart.update('none');
    }, 300);
}

// Update distribution chart based on selected year
function updateDistributionChart() {
    const selectedYear = document.getElementById('pie-year-select').value;
    const data = climateData.yearlyDistribution[selectedYear];
    
    distributionChart.data.labels = Object.keys(data);
    distributionChart.data.datasets[0].data = Object.values(data);
    distributionChart.update('active');
}

// Update range labels
function updateRangeLabels() {
    const startYear = document.getElementById('start-year').value;
    const endYear = document.getElementById('end-year').value;
    
    document.getElementById('start-year-label').textContent = startYear;
    document.getElementById('end-year-label').textContent = endYear;
    
    // Ensure start year doesn't exceed end year
    if (parseInt(startYear) > parseInt(endYear)) {
        document.getElementById('start-year').value = endYear;
        document.getElementById('start-year-label').textContent = endYear;
    }
}

// Setup SQL tabs functionality
function setupSQLTabs() {
    const tabs = document.querySelectorAll('.sql-tab');
    const queries = document.querySelectorAll('.sql-query');
    
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            // Remove active class from all tabs and queries
            tabs.forEach(t => t.classList.remove('active'));
            queries.forEach(q => q.classList.remove('active'));
            
            // Add active class to clicked tab
            tab.classList.add('active');
            
            // Show corresponding query
            const queryType = tab.getAttribute('data-query');
            document.querySelector(`[data-query="${queryType}"].sql-query`).classList.add('active');
            
            // Add subtle animation
            const activeQuery = document.querySelector(`[data-query="${queryType}"].sql-query`);
            activeQuery.style.opacity = '0';
            activeQuery.style.transform = 'translateY(10px)';
            
            setTimeout(() => {
                activeQuery.style.transition = 'all 0.3s ease';
                activeQuery.style.opacity = '1';
                activeQuery.style.transform = 'translateY(0)';
            }, 50);
        });
    });
}

// Simulate data loading with realistic delays
function simulateDataLoading() {
    const charts = [rainfallChart, distributionChart, trendsChart];
    
    charts.forEach((chart, index) => {
        if (chart && chart.canvas) {
            chart.canvas.parentElement.classList.add('loading');
            
            setTimeout(() => {
                chart.canvas.parentElement.classList.remove('loading');
            }, 500 + (index * 200));
        }
    });
}

// Responsive chart resizing
window.addEventListener('resize', () => {
    if (rainfallChart) rainfallChart.resize();
    if (distributionChart) distributionChart.resize();
    if (trendsChart) trendsChart.resize();
});

// Advanced chart interactions
function setupAdvancedInteractions() {
    // Add click handlers for trend chart to show detailed data
    if (trendsChart) {
        trendsChart.canvas.addEventListener('click', (e) => {
            const points = trendsChart.getElementsAtEventForMode(e, 'nearest', { intersect: true }, true);
            
            if (points.length) {
                const point = points[0];
                const datasetLabel = trendsChart.data.datasets[point.datasetIndex].label;
                const year = trendsChart.data.labels[point.index];
                const value = trendsChart.data.datasets[point.datasetIndex].data[point.index];
                
                showDataTooltip(datasetLabel, year, value, e);
            }
        });
    }
}

// Show custom tooltip for detailed data
function showDataTooltip(continent, year, value, event) {
    // Remove existing tooltip
    const existingTooltip = document.querySelector('.custom-tooltip');
    if (existingTooltip) {
        existingTooltip.remove();
    }
    
    // Create new tooltip
    const tooltip = document.createElement('div');
    tooltip.className = 'custom-tooltip';
    tooltip.innerHTML = `
        <div style="
            position: fixed;
            background: rgba(0,0,0,0.9);
            color: white;
            padding: 10px 15px;
            border-radius: 8px;
            font-size: 0.9rem;
            pointer-events: none;
            z-index: 1000;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            border-left: 4px solid #667eea;
        ">
            <strong>${continent}</strong><br>
            Year: ${year}<br>
            Rainfall: ${value}mm
        </div>
    `;
    
    tooltip.style.left = event.clientX + 10 + 'px';
    tooltip.style.top = event.clientY - 10 + 'px';
    
    document.body.appendChild(tooltip);
    
    // Remove tooltip after 3 seconds
    setTimeout(() => {
        tooltip.remove();
    }, 3000);
}

// Initialize advanced features after DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    setTimeout(setupAdvancedInteractions, 1000);
    setTimeout(simulateDataLoading, 500);
});