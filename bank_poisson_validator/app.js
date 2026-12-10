/**
 * Bank Customer Arrival Poisson Validation Application
 * Connects UI, statistical engine, visualizations, and queue simulator
 */

document.addEventListener('DOMContentLoaded', () => {
    const engine = new PoissonChiSquareEngine();

    // Standard Bank Arrival Datasets
    const PRESETS = {
        morning: {
            name: "Morning Steady Flow (9:30 AM - 12:30 PM)",
            description: "120 ten-minute observation windows across 4 business days. Customers enter individually and randomly. Equidispersed (VMR ≈ 0.81). Ideal Poisson candidate.",
            intervalMins: 10,
            data: [
                { k: 0, count: 5 },
                { k: 1, count: 15 },
                { k: 2, count: 28 },
                { k: 3, count: 31 },
                { k: 4, count: 21 },
                { k: 5, count: 12 },
                { k: 6, count: 6 },
                { k: 7, count: 2 }
            ]
        },
        afternoon: {
            name: "Afternoon Business Hours (2:00 PM - 4:30 PM)",
            description: "90 ten-minute observation windows. Moderate customer foot-traffic, individual retail banking needs. High Poisson goodness-of-fit.",
            intervalMins: 10,
            data: [
                { k: 0, count: 13 },
                { k: 1, count: 26 },
                { k: 2, count: 25 },
                { k: 3, count: 16 },
                { k: 4, count: 7 },
                { k: 5, count: 3 }
            ]
        },
        lunch_rush: {
            name: "Downtown Branch - Lunch Rush Peak (12:00 PM - 2:00 PM)",
            description: "120 ten-minute windows during lunch hours. Overdispersed (VMR ≈ 1.72) due to batch arrivals (co-workers, couples entering together). Fails Poisson fit!",
            intervalMins: 10,
            data: [
                { k: 0, count: 25 },
                { k: 1, count: 10 },
                { k: 2, count: 12 },
                { k: 3, count: 15 },
                { k: 4, count: 14 },
                { k: 5, count: 18 },
                { k: 6, count: 14 },
                { k: 7, count: 12 }
            ]
        },
        appointments: {
            name: "Wealth Advisory Desk (Scheduled Appointments)",
            description: "80 fifteen-minute slots. Customers arrive at scheduled intervals, leading to underdispersion (VMR ≈ 0.44). Fails Poisson fit due to artificial pacing.",
            intervalMins: 15,
            data: [
                { k: 0, count: 2 },
                { k: 1, count: 48 },
                { k: 2, count: 26 },
                { k: 3, count: 4 }
            ]
        }
    };

    // State
    let currentPresetKey = 'morning';
    let currentData = JSON.parse(JSON.stringify(PRESETS[currentPresetKey].data));
    let currentAlpha = 0.05;
    let currentIntervalMins = PRESETS[currentPresetKey].intervalMins;
    let tellerCount = 3;
    let serviceMins = 5.0;

    // Initialize Simulator
    const simulator = new BankQueueSimulator('queueSimContainer', {
        tellers: tellerCount,
        arrivalRatePerHour: 18,
        serviceMinutesPerCustomer: serviceMins,
        speedMultiplier: 1.5
    });
    simulator.render();

    // DOM Elements
    const datasetSelect = document.getElementById('datasetSelect');
    const alphaSelect = document.getElementById('alphaSelect');
    const intervalSelect = document.getElementById('intervalSelect');
    const presetDesc = document.getElementById('presetDesc');
    const customDataEditor = document.getElementById('customDataEditor');
    const dataTableBody = document.getElementById('dataTableBody');
    const addRowBtn = document.getElementById('addRowBtn');

    // KPI Elements
    const kpiLambda = document.getElementById('kpiLambda');
    const kpiVmr = document.getElementById('kpiVmr');
    const kpiChi2 = document.getElementById('kpiChi2');
    const kpiDf = document.getElementById('kpiDf');
    const kpiCrit = document.getElementById('kpiCrit');
    const kpiPVal = document.getElementById('kpiPVal');
    const verdictBanner = document.getElementById('verdictBanner');
    const verdictTitle = document.getElementById('verdictTitle');
    const verdictExplanation = document.getElementById('verdictExplanation');

    // Calculation Table Elements
    const calcTableBody = document.getElementById('calcTableBody');
    const calcTableFoot = document.getElementById('calcTableFoot');

    // Queuing Elements
    const tellersInput = document.getElementById('tellersInput');
    const tellersValDisplay = document.getElementById('tellersValDisplay');
    const serviceInput = document.getElementById('serviceInput');
    const serviceValDisplay = document.getElementById('serviceValDisplay');
    const qUtil = document.getElementById('qUtil');
    const qWait = document.getElementById('qWait');
    const qQueueLen = document.getElementById('qQueueLen');
    const qTotalTime = document.getElementById('qTotalTime');
    const qProbWait = document.getElementById('qProbWait');
    const queueAdvisory = document.getElementById('queueAdvisory');

    // Charts SVG Containers
    const fitChartSvg = document.getElementById('fitChartSvg');
    const chiDistSvg = document.getElementById('chiDistSvg');
    const dispersionMeterFill = document.getElementById('dispersionMeterFill');
    const dispersionLabel = document.getElementById('dispersionLabel');

    /**
     * Main Recompute and Render Routine
     */
    function updateAll() {
        try {
            // Run chi-square analysis
            const result = engine.analyze(currentData, currentAlpha, 5.0);

            // Update KPI cards
            kpiLambda.textContent = result.lambda.toFixed(3);
            kpiVmr.textContent = result.vmr.toFixed(3);
            kpiChi2.textContent = result.chiSquareStat.toFixed(3);
            kpiDf.textContent = result.df;
            kpiCrit.textContent = result.criticalValue.toFixed(3);
            kpiPVal.textContent = result.pValue < 0.0001 ? '< 0.0001' : result.pValue.toFixed(4);

            // Update Verdict Banner
            if (result.isHypothesisRejected) {
                verdictBanner.className = 'verdict-card rejected';
                verdictTitle.innerHTML = `❌ Null Hypothesis Rejected (p = ${result.pValue.toFixed(4)} < α = ${currentAlpha})`;
                verdictExplanation.innerHTML = `
                    <strong>Conclusion:</strong> The customer arrivals <strong>do not</strong> follow a standard stationary Poisson process. 
                    <br><strong>Operational Diagnosis:</strong> The Variance-to-Mean Ratio (VMR) is <strong>${result.vmr.toFixed(2)}</strong>. 
                    ${result.vmr > 1.2 
                        ? 'Noticeable <strong>overdispersion (clustering)</strong> is present. Customers likely arrive in batches (e.g. lunch crowds or family groups) or arrival rates fluctuate strongly over time. Recommended model: <em>Negative Binomial</em> or <em>Non-Homogeneous Poisson Process (NHPP)</em>.'
                        : 'Noticeable <strong>underdispersion (pacing)</strong> is present. Arrivals are more regular than purely random, likely due to appointment booking or paced reception.'}
                `;
            } else {
                verdictBanner.className = 'verdict-card validated';
                verdictTitle.innerHTML = `✅ Poisson Model Validated (p = ${result.pValue.toFixed(4)} ≥ α = ${currentAlpha})`;
                verdictExplanation.innerHTML = `
                    <strong>Conclusion:</strong> Fail to reject H₀. There is <strong>no statistically significant evidence</strong> that customer arrivals deviate from a Poisson distribution.
                    <br><strong>Operational Impact:</strong> The bank branch management can safely apply standard Erlang-C and <strong>M/M/c queuing models</strong> for teller capacity planning, wait-time prediction, and customer service level agreements.
                `;
            }

            // Update Dispersion Meter
            updateDispersionMeter(result.vmr);

            // Render Goodness-of-Fit Table
            renderCalculationTable(result);

            // Render Custom Data Table (if visible)
            renderCustomDataTable();

            // Render SVG Visualizations
            renderFitChart(result);
            renderChiSquareDistributionChart(result);

            // Update Queueing & Simulator
            updateQueuingMetrics(result.lambda);

        } catch (err) {
            console.error("Analysis calculation error:", err);
            alert("Error in calculation: " + err.message);
        }
    }

    /**
     * Renders the step-by-step goodness of fit table
     */
    function renderCalculationTable(res) {
        calcTableBody.innerHTML = '';

        let sumO = 0;
        let sumE = 0;
        let sumChi = 0;

        res.computationSteps.forEach((step, idx) => {
            sumO += step.observed;
            sumE += step.expected;
            sumChi += step.chiComponent;

            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td><span class="bin-badge">${step.binLabel}</span></td>
                <td><strong>${step.observed}</strong></td>
                <td>${(step.prob * 100).toFixed(2)}%</td>
                <td>${step.expected.toFixed(2)}</td>
                <td class="${step.diff >= 0 ? 'text-positive' : 'text-negative'}">
                    ${step.diff >= 0 ? '+' : ''}${step.diff.toFixed(2)}
                </td>
                <td>${step.diffSq.toFixed(2)}</td>
                <td><strong class="highlight-val">${step.chiComponent.toFixed(3)}</strong></td>
            `;
            calcTableBody.appendChild(tr);
        });

        calcTableFoot.innerHTML = `
            <tr class="table-total-row">
                <td><strong>Total (Pooled k' = ${res.pooledBinCount})</strong></td>
                <td><strong>${sumO}</strong></td>
                <td><strong>100.00%</strong></td>
                <td><strong>${sumE.toFixed(2)}</strong></td>
                <td>0.00</td>
                <td>-</td>
                <td><strong class="total-chi-stat">χ² = ${sumChi.toFixed(3)}</strong></td>
            </tr>
        `;
    }

    /**
     * Updates Dispersion Gauge UI
     */
    function updateDispersionMeter(vmr) {
        // VMR ranges roughly 0 to 2.5
        // 1.0 is center (50%)
        let percent = 50;
        if (vmr < 1.0) {
            percent = Math.max(5, (vmr / 1.0) * 50);
        } else {
            percent = Math.min(95, 50 + ((vmr - 1.0) / 1.5) * 50);
        }

        dispersionMeterFill.style.left = `${percent}%`;

        if (vmr > 1.25) {
            dispersionLabel.innerHTML = `<span class="badge badge-warning">Overdispersion (VMR = ${vmr.toFixed(2)})</span> — Customer clustering or batch arrivals detected.`;
        } else if (vmr < 0.75) {
            dispersionLabel.innerHTML = `<span class="badge badge-info">Underdispersion (VMR = ${vmr.toFixed(2)})</span> — Paced, regular arrivals (e.g. appointment scheduling).`;
        } else {
            dispersionLabel.innerHTML = `<span class="badge badge-success">Equidispersion (VMR = ${vmr.toFixed(2)})</span> — Variance closely matches Mean, upholding the core Poisson property.`;
        }
    }

    /**
     * Draw SVG Observed vs Theoretical Poisson Distribution Chart
     */
    function renderFitChart(res) {
        if (!fitChartSvg) return;
        const width = 640;
        const height = 300;
        const padding = { top: 30, right: 30, bottom: 50, left: 60 };
        const plotWidth = width - padding.left - padding.right;
        const plotHeight = height - padding.top - padding.bottom;

        const unpooled = res.unpooledRows;
        const maxFreq = Math.max(...unpooled.map(u => Math.max(u.observed, u.expected))) * 1.15;
        const barGroupWidth = plotWidth / unpooled.length;
        const barWidth = Math.max(8, barGroupWidth * 0.35);

        let svgContent = `
            <!-- Grid Lines & Y-Axis -->
        `;

        // 4 Horizontal Grid Lines
        for (let i = 0; i <= 4; i++) {
            const val = (maxFreq * i / 4).toFixed(1);
            const y = padding.top + plotHeight - (plotHeight * i / 4);
            svgContent += `
                <line x1="${padding.left}" y1="${y}" x2="${width - padding.right}" y2="${y}" stroke="#e2e8f0" stroke-dasharray="3,3" />
                <text x="${padding.left - 10}" y="${y + 4}" text-anchor="end" font-size="11" fill="#64748b">${val}</text>
            `;
        }

        // Draw Bars for Observed vs Expected
        let polylinePoints = [];

        unpooled.forEach((item, idx) => {
            const centerX = padding.left + (idx + 0.5) * barGroupWidth;
            const xObs = centerX - barWidth - 2;
            const xExp = centerX + 2;

            const hObs = (item.observed / maxFreq) * plotHeight;
            const yObs = padding.top + plotHeight - hObs;

            const hExp = (item.expected / maxFreq) * plotHeight;
            const yExp = padding.top + plotHeight - hExp;

            polylinePoints.push(`${centerX},${yExp}`);

            // Observed Bar (Blue)
            svgContent += `
                <rect x="${xObs}" y="${yObs}" width="${barWidth}" height="${hObs}" fill="#2563eb" rx="3">
                    <title>k = ${item.label}: Observed = ${item.observed}</title>
                </rect>
                <text x="${xObs + barWidth/2}" y="${yObs - 4}" text-anchor="middle" font-size="10" font-weight="600" fill="#1e40af">${item.observed}</text>
            `;

            // Expected Bar (Emerald / Outline)
            svgContent += `
                <rect x="${xExp}" y="${yExp}" width="${barWidth}" height="${hExp}" fill="#10b981" fill-opacity="0.85" rx="3">
                    <title>k = ${item.label}: Expected = ${item.expected.toFixed(2)}</title>
                </rect>
                <text x="${xExp + barWidth/2}" y="${yExp - 4}" text-anchor="middle" font-size="10" font-weight="600" fill="#065f46">${item.expected.toFixed(1)}</text>
            `;

            // X-Axis labels
            svgContent += `
                <text x="${centerX}" y="${height - padding.bottom + 20}" text-anchor="middle" font-size="11" font-weight="500" fill="#334155">${item.label}</text>
            `;
        });

        // Overlay Theoretical Poisson Curve
        if (polylinePoints.length > 1) {
            svgContent += `
                <polyline points="${polylinePoints.join(' ')}" fill="none" stroke="#f59e0b" stroke-width="2.5" stroke-dasharray="4,2" />
            `;
        }

        // Axis Titles
        svgContent += `
            <text x="${width / 2}" y="${height - 10}" text-anchor="middle" font-size="12" font-weight="600" fill="#475569">Number of Customer Arrivals per Interval (k)</text>
            <text transform="rotate(-90)" x="${-height / 2}" y="18" text-anchor="middle" font-size="12" font-weight="600" fill="#475569">Interval Frequency</text>
        `;

        fitChartSvg.innerHTML = svgContent;
    }

    /**
     * Draw SVG Chi-Square Probability Density Curve with Shaded Rejection Region
     */
    function renderChiSquareDistributionChart(res) {
        if (!chiDistSvg) return;
        const df = res.df;
        if (df <= 0) {
            chiDistSvg.innerHTML = `<text x="50%" y="50%" text-anchor="middle" fill="#ef4444">Insufficient degrees of freedom for Chi-Square curve</text>`;
            return;
        }

        const width = 640;
        const height = 260;
        const padding = { top: 30, right: 30, bottom: 45, left: 50 };
        const plotWidth = width - padding.left - padding.right;
        const plotHeight = height - padding.top - padding.bottom;

        const maxChi = Math.max(res.criticalValue * 1.5, res.chiSquareStat * 1.3, df + 4 * Math.sqrt(2 * df), 15);
        const steps = 120;
        const curvePoints = [];
        let maxPdf = 0;

        for (let i = 0; i <= steps; i++) {
            const x = (i / steps) * maxChi;
            const pdf = engine.chiSquarePdf(x, df);
            if (pdf > maxPdf) maxPdf = pdf;
            curvePoints.push({ x, pdf });
        }
        maxPdf = maxPdf * 1.15 || 0.2;

        function toScreen(x, pdf) {
            const sx = padding.left + (x / maxChi) * plotWidth;
            const sy = padding.top + plotHeight - (pdf / maxPdf) * plotHeight;
            return { sx, sy };
        }

        // Build path strings
        let fullPath = '';
        let rejectionPath = '';
        const crit = res.criticalValue;

        curvePoints.forEach((pt, idx) => {
            const { sx, sy } = toScreen(pt.x, pt.pdf);
            if (idx === 0) fullPath += `M ${sx} ${sy}`;
            else fullPath += ` L ${sx} ${sy}`;

            if (pt.x >= crit) {
                if (!rejectionPath) {
                    const startPos = toScreen(crit, engine.chiSquarePdf(crit, df));
                    const basePos = toScreen(crit, 0);
                    rejectionPath += `M ${basePos.sx} ${basePos.sy} L ${startPos.sx} ${startPos.sy}`;
                }
                rejectionPath += ` L ${sx} ${sy}`;
            }
        });

        // Close rejection region polygon
        const endBase = toScreen(maxChi, 0);
        rejectionPath += ` L ${endBase.sx} ${endBase.sy} Z`;

        // Screen positions for critical value line and stat line
        const critPos = toScreen(crit, engine.chiSquarePdf(crit, df));
        const statPos = toScreen(res.chiSquareStat, engine.chiSquarePdf(res.chiSquareStat, df));
        const groundY = padding.top + plotHeight;

        let svg = `
            <!-- Shaded Rejection Region (Alpha) -->
            <path d="${rejectionPath}" fill="#fee2e2" stroke="none" />

            <!-- Main Chi2 PDF Curve -->
            <path d="${fullPath}" fill="none" stroke="#3b82f6" stroke-width="2.5" />

            <!-- Baseline -->
            <line x1="${padding.left}" y1="${groundY}" x2="${width - padding.right}" y2="${groundY}" stroke="#94a3b8" stroke-width="1.5" />

            <!-- Critical Value Line (Threshold) -->
            <line x1="${critPos.sx}" y1="${groundY}" x2="${critPos.sx}" y2="${padding.top}" stroke="#ef4444" stroke-width="2" stroke-dasharray="4,3" />
            <text x="${critPos.sx}" y="${padding.top - 8}" text-anchor="middle" font-size="11" font-weight="700" fill="#dc2626">
                Critical χ² = ${crit.toFixed(2)} (α=${res.alpha})
            </text>

            <!-- Test Statistic Pin -->
            <line x1="${statPos.sx}" y1="${groundY}" x2="${statPos.sx}" y2="${padding.top + 20}" stroke="#059669" stroke-width="2.5" />
            <circle cx="${statPos.sx}" cy="${statPos.sy}" r="5" fill="#059669" />
            <rect x="${Math.min(width - 140, Math.max(padding.left, statPos.sx - 60))}" y="${padding.top + 25}" width="120" height="24" rx="4" fill="#065f46" />
            <text x="${Math.min(width - 80, Math.max(padding.left + 60, statPos.sx))}" y="${padding.top + 41}" text-anchor="middle" font-size="11" font-weight="bold" fill="#ffffff">
                Calc χ² = ${res.chiSquareStat.toFixed(2)}
            </text>

            <!-- Labels -->
            <text x="${width / 2}" y="${height - 10}" text-anchor="middle" font-size="12" font-weight="600" fill="#475569">
                Chi-Square Statistic (df = ${df})
            </text>
            <text x="${width - padding.right - 10}" y="${groundY - 12}" text-anchor="end" font-size="11" font-weight="600" fill="#dc2626">
                Rejection Zone (α = ${res.alpha})
            </text>
        `;

        chiDistSvg.innerHTML = svg;
    }

    /**
     * Compute and update M/M/c Queuing parameters
     */
    function updateQueuingMetrics(lambdaPerInterval) {
        // Convert interval arrival rate to hourly rate
        const intervalsPerHour = 60 / currentIntervalMins;
        const arrivalRatePerHour = lambdaPerInterval * intervalsPerHour;
        const serviceRatePerHour = 60 / serviceMins;

        tellersValDisplay.textContent = `${tellerCount} ${tellerCount === 1 ? 'Teller' : 'Tellers'}`;
        serviceValDisplay.textContent = `${serviceMins.toFixed(1)} mins (${serviceRatePerHour.toFixed(0)} cust/hr)`;

        const qMetrics = engine.calculateQueueMetrics(arrivalRatePerHour, serviceRatePerHour, tellerCount);

        if (!qMetrics.isStable) {
            qUtil.textContent = `${(qMetrics.utilization * 100).toFixed(0)}% (OVERLOAD)`;
            qWait.textContent = '∞ mins';
            qQueueLen.textContent = 'Exploding';
            qTotalTime.textContent = '∞ mins';
            qProbWait.textContent = '100%';
            queueAdvisory.innerHTML = `
                <div class="advisory-box alert-danger">
                    <strong>⚠️ Critical Bank Bottleneck:</strong> Offered arrival load (${arrivalRatePerHour.toFixed(1)} cust/hr) exceeds total teller service capacity (${(tellerCount * serviceRatePerHour).toFixed(1)} cust/hr). 
                    Please allocate at least <strong>${Math.ceil(arrivalRatePerHour / serviceRatePerHour)} tellers</strong> to achieve branch stability.
                </div>
            `;
        } else {
            qUtil.textContent = `${(qMetrics.utilization * 100).toFixed(1)}%`;
            qWait.textContent = `${qMetrics.WqMinutes.toFixed(2)} mins`;
            qQueueLen.textContent = `${qMetrics.Lq.toFixed(2)} customers`;
            qTotalTime.textContent = `${qMetrics.WMinutes.toFixed(2)} mins`;
            qProbWait.textContent = `${(qMetrics.probWait * 100).toFixed(1)}%`;

            let adviceClass = 'alert-success';
            let adviceIcon = '✅';
            let adviceText = '';

            if (qMetrics.utilization > 0.85) {
                adviceClass = 'alert-warning';
                adviceIcon = '⚠️';
                adviceText = `High teller utilization (${(qMetrics.utilization * 100).toFixed(0)}%). Peak rushes could cause surge queues. Adding 1 backup counter is recommended.`;
            } else if (qMetrics.WqMinutes <= 3.0) {
                adviceText = `Excellent bank service levels! Average customer queue wait is just ${qMetrics.WqMinutes.toFixed(1)} minutes, well under standard SLA thresholds (5.0 mins).`;
            } else {
                adviceText = `Stable branch operations. Tellers are efficiently engaged (${(qMetrics.utilization * 100).toFixed(0)}% utilization) with manageable wait times.`;
            }

            queueAdvisory.innerHTML = `
                <div class="advisory-box ${adviceClass}">
                    <strong>${adviceIcon} Branch Capacity Insights:</strong> ${adviceText}
                </div>
            `;
        }

        // Sync simulator parameters
        simulator.setTellers(tellerCount);
        simulator.setServiceTime(serviceMins);
        simulator.setArrivalRate(arrivalRatePerHour);
    }

    /**
     * Render Custom Data Input Table
     */
    function renderCustomDataTable() {
        if (!dataTableBody) return;
        dataTableBody.innerHTML = '';

        currentData.forEach((row, idx) => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>
                    <input type="number" min="0" value="${row.k}" class="data-input-k" data-idx="${idx}" />
                </td>
                <td>
                    <input type="number" min="0" value="${row.count}" class="data-input-count" data-idx="${idx}" />
                </td>
                <td>
                    <button class="btn-delete-row" data-idx="${idx}" title="Delete Row">✕</button>
                </td>
            `;
            dataTableBody.appendChild(tr);
        });

        // Wire inputs
        dataTableBody.querySelectorAll('.data-input-k').forEach(inp => {
            inp.onchange = (e) => {
                const idx = parseInt(e.target.dataset.idx, 10);
                currentData[idx].k = parseInt(e.target.value, 10) || 0;
                updateAll();
            };
        });

        dataTableBody.querySelectorAll('.data-input-count').forEach(inp => {
            inp.onchange = (e) => {
                const idx = parseInt(e.target.dataset.idx, 10);
                currentData[idx].count = parseInt(e.target.value, 10) || 0;
                updateAll();
            };
        });

        dataTableBody.querySelectorAll('.btn-delete-row').forEach(btn => {
            btn.onclick = (e) => {
                const idx = parseInt(e.target.dataset.idx, 10);
                if (currentData.length > 3) {
                    currentData.splice(idx, 1);
                    updateAll();
                } else {
                    alert("A minimum of 3 bins is required for Chi-Square analysis.");
                }
            };
        });
    }

    // Event Handlers for UI Controls
    if (datasetSelect) {
        datasetSelect.onchange = (e) => {
            const key = e.target.value;
            currentPresetKey = key;
            if (key === 'custom') {
                customDataEditor.classList.remove('hidden');
                presetDesc.textContent = "Custom empirical dataset mode. You can edit, add, or delete arrival frequency rows below.";
            } else {
                customDataEditor.classList.add('hidden');
                currentData = JSON.parse(JSON.stringify(PRESETS[key].data));
                currentIntervalMins = PRESETS[key].intervalMins;
                intervalSelect.value = currentIntervalMins;
                presetDesc.textContent = PRESETS[key].description;
            }
            updateAll();
        };
    }

    if (alphaSelect) {
        alphaSelect.onchange = (e) => {
            currentAlpha = parseFloat(e.target.value);
            updateAll();
        };
    }

    if (intervalSelect) {
        intervalSelect.onchange = (e) => {
            currentIntervalMins = parseInt(e.target.value, 10);
            updateAll();
        };
    }

    if (addRowBtn) {
        addRowBtn.onclick = () => {
            const nextK = currentData.length > 0 ? currentData[currentData.length - 1].k + 1 : 0;
            currentData.push({ k: nextK, count: 5 });
            updateAll();
        };
    }

    if (tellersInput) {
        tellersInput.oninput = (e) => {
            tellerCount = parseInt(e.target.value, 10);
            updateAll();
        };
    }

    if (serviceInput) {
        serviceInput.oninput = (e) => {
            serviceMins = parseFloat(e.target.value);
            updateAll();
        };
    }

    // Print Button Handler
    const printReportBtn = document.getElementById('printReportBtn');
    if (printReportBtn) {
        printReportBtn.onclick = () => {
            window.print();
        };
    }

    // Interactive Quiz Logic
    const quizForm = document.getElementById('quizForm');
    const quizSubmitBtn = document.getElementById('quizSubmitBtn');
    const quizResultCard = document.getElementById('quizResultCard');

    const QUIZ_ANSWERS = {
        q1: 'b', // df = k' - 2
        q2: 'c', // Cochran condition E >= 5
        q3: 'a', // VMR = 1.0 (mean equals variance)
        q4: 'c'  // Reject H0 and consider Negative Binomial or NHPP
    };

    if (quizSubmitBtn) {
        quizSubmitBtn.onclick = (e) => {
            e.preventDefault();
            let score = 0;
            const total = 4;

            for (const [q, correct] of Object.entries(QUIZ_ANSWERS)) {
                const selected = document.querySelector(`input[name="${q}"]:checked`);
                const feedbackEl = document.getElementById(`${q}_feedback`);
                if (feedbackEl) {
                    if (selected && selected.value === correct) {
                        score++;
                        feedbackEl.innerHTML = `<span class="quiz-correct">✓ Correct!</span>`;
                    } else {
                        feedbackEl.innerHTML = `<span class="quiz-incorrect">✗ Incorrect. Look for the theoretical derivation in Section 2.</span>`;
                    }
                }
            }

            quizResultCard.classList.remove('hidden');
            quizResultCard.innerHTML = `
                <div class="quiz-score-badge">
                    You scored <strong>${score} / ${total}</strong> (${(score / total * 100).toFixed(0)}%)
                </div>
                <p>${score === 4 ? '🎉 Outstanding mastery of Poisson validation and Goodness-of-Fit testing!' : 'Good effort! Review the theoretical cards and re-test to get 100%.'}</p>
            `;
        };
    }

    // Initial Run
    updateAll();
});
