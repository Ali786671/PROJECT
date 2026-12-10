/**
 * Bank Lobby Queue Visualizer
 * Real-time dynamic visual simulation of customer arrivals, queue formation,
 * and teller transaction servicing based on validated Poisson parameters.
 */

class BankQueueSimulator {
    constructor(containerId, options = {}) {
        this.container = document.getElementById(containerId);
        this.options = Object.assign({
            tellers: 2,
            arrivalRatePerHour: 18,
            serviceMinutesPerCustomer: 5,
            speedMultiplier: 1
        }, options);

        this.isRunning = false;
        this.timer = null;
        this.simTimeMinutes = 540; // Starts at 9:00 AM (540 mins from midnight)
        this.nextCustomerId = 1;
        this.queue = [];
        this.tellers = [];
        this.stats = {
            totalArrived: 0,
            totalServed: 0,
            maxQueueLength: 0,
            cumulativeWaitTime: 0
        };

        this.initTellers();
    }

    initTellers() {
        this.tellers = [];
        for (let i = 1; i <= this.options.tellers; i++) {
            this.tellers.push({
                id: i,
                isBusy: false,
                currentCustomer: null,
                remainingServiceMinutes: 0,
                customersServed: 0
            });
        }
    }

    setTellers(count) {
        this.options.tellers = Math.max(1, Math.min(6, count));
        this.initTellers();
        this.render();
    }

    setServiceTime(minutes) {
        this.options.serviceMinutesPerCustomer = Math.max(1, minutes);
    }

    setArrivalRate(perHour) {
        this.options.arrivalRatePerHour = Math.max(0.1, perHour);
    }

    reset() {
        this.stop();
        this.simTimeMinutes = 540;
        this.nextCustomerId = 1;
        this.queue = [];
        this.stats = {
            totalArrived: 0,
            totalServed: 0,
            maxQueueLength: 0,
            cumulativeWaitTime: 0
        };
        this.initTellers();
        this.render();
    }

    start() {
        if (this.isRunning) return;
        this.isRunning = true;
        const tickIntervalMs = 250; // 4 ticks per second
        this.timer = setInterval(() => this.tick(), tickIntervalMs);
    }

    stop() {
        this.isRunning = false;
        if (this.timer) {
            clearInterval(this.timer);
            this.timer = null;
        }
    }

    step() {
        this.tick();
    }

    /**
     * Advance simulation by 0.5 minute of bank operational time per tick
     */
    tick() {
        const deltaMinutes = 0.5 * this.options.speedMultiplier;
        this.simTimeMinutes += deltaMinutes;

        // 1. Check for Poisson arrivals in this delta time
        // Probability of >= 1 arrival in deltaMinutes is 1 - exp(-lambda * deltaT)
        const lambdaPerMinute = this.options.arrivalRatePerHour / 60.0;
        const arrivalProb = 1 - Math.exp(-lambdaPerMinute * deltaMinutes);

        if (Math.random() < arrivalProb) {
            const customer = {
                id: this.nextCustomerId++,
                arrivalTime: this.simTimeMinutes,
                serviceRequiredMinutes: this.generateServiceTime()
            };
            this.queue.push(customer);
            this.stats.totalArrived++;
            if (this.queue.length > this.stats.maxQueueLength) {
                this.stats.maxQueueLength = this.queue.length;
            }
        }

        // 2. Service progression for tellers
        for (const teller of this.tellers) {
            if (teller.isBusy) {
                teller.remainingServiceMinutes -= deltaMinutes;
                if (teller.remainingServiceMinutes <= 0) {
                    // Customer finished
                    const served = teller.currentCustomer;
                    teller.customersServed++;
                    this.stats.totalServed++;
                    this.stats.cumulativeWaitTime += (served.startServiceTime - served.arrivalTime);
                    teller.isBusy = false;
                    teller.currentCustomer = null;
                }
            }

            // Assign next customer from queue if teller is free
            if (!teller.isBusy && this.queue.length > 0) {
                const customer = this.queue.shift();
                customer.startServiceTime = this.simTimeMinutes;
                teller.isBusy = true;
                teller.currentCustomer = customer;
                teller.remainingServiceMinutes = customer.serviceRequiredMinutes;
            }
        }

        this.render();
    }

    /**
     * Exponential service time with mean = serviceMinutesPerCustomer
     */
    generateServiceTime() {
        const mean = this.options.serviceMinutesPerCustomer;
        // Exponential distribution: -mean * ln(U)
        const u = Math.max(0.0001, Math.random());
        return -mean * Math.log(u);
    }

    formatTime(minutesFromMidnight) {
        const hours = Math.floor(minutesFromMidnight / 60) % 24;
        const mins = Math.floor(minutesFromMidnight % 60);
        const ampm = hours >= 12 ? 'PM' : 'AM';
        const displayHours = hours % 12 === 0 ? 12 : hours % 12;
        const padMins = mins < 10 ? '0' + mins : mins;
        return `${displayHours}:${padMins} ${ampm}`;
    }

    render() {
        if (!this.container) return;

        const avgWait = this.stats.totalServed > 0 
            ? (this.stats.cumulativeWaitTime / this.stats.totalServed).toFixed(1) 
            : '0.0';

        let tellersHtml = '';
        for (const teller of this.tellers) {
            const isBusy = teller.isBusy;
            tellersHtml += `
                <div class="teller-station ${isBusy ? 'busy' : 'idle'}">
                    <div class="station-roof">
                        <span class="station-icon">🏦</span>
                        <span class="station-title">Teller #${teller.id}</span>
                        <span class="badge ${isBusy ? 'badge-danger' : 'badge-success'}">${isBusy ? 'Busy' : 'Available'}</span>
                    </div>
                    <div class="teller-desk">
                        <div class="teller-agent">
                            <span class="avatar">👨‍💼</span>
                            <span class="agent-label">Officer</span>
                        </div>
                        <div class="transaction-slot">
                            ${isBusy ? `
                                <div class="serving-customer-card">
                                    <span class="cust-icon">👤</span>
                                    <div class="cust-info">
                                        <strong>Cust #${teller.currentCustomer.id}</strong>
                                        <small>~${Math.max(0.1, teller.remainingServiceMinutes).toFixed(1)}m left</small>
                                    </div>
                                    <div class="progress-bar-wrap">
                                        <div class="progress-bar-fill" style="width: ${Math.min(100, Math.max(5, (1 - (teller.remainingServiceMinutes / teller.currentCustomer.serviceRequiredMinutes)) * 100))}%"></div>
                                    </div>
                                </div>
                            ` : `
                                <div class="empty-slot">
                                    <span>Ready for next customer</span>
                                </div>
                            `}
                        </div>
                    </div>
                    <div class="station-footer">
                        <span>Served today: <strong>${teller.customersServed}</strong></span>
                    </div>
                </div>
            `;
        }

        // Render queue line
        let queueHtml = '';
        if (this.queue.length === 0) {
            queueHtml = `<div class="queue-empty-message">No customers waiting in line. The bank lobby is clear! ✨</div>`;
        } else {
            const displayLimit = 12;
            const shownCustomers = this.queue.slice(0, displayLimit);
            for (let i = 0; i < shownCustomers.length; i++) {
                const c = shownCustomers[i];
                const waitSoFar = (this.simTimeMinutes - c.arrivalTime).toFixed(1);
                queueHtml += `
                    <div class="queue-person" title="Customer #${c.id} - Waiting ${waitSoFar} min">
                        <span class="person-icon">🚶</span>
                        <span class="person-tag">#${c.id}</span>
                        <span class="person-wait">${waitSoFar}m</span>
                    </div>
                `;
            }
            if (this.queue.length > displayLimit) {
                queueHtml += `<div class="queue-overflow-tag">+${this.queue.length - displayLimit} more waiting</div>`;
            }
        }

        this.container.innerHTML = `
            <div class="sim-wrapper">
                <div class="sim-header-bar">
                    <div class="sim-clock">
                        <span class="clock-icon">🕒</span>
                        <span class="clock-label">Simulated Bank Time:</span>
                        <strong class="clock-time">${this.formatTime(this.simTimeMinutes)}</strong>
                    </div>
                    <div class="sim-controls">
                        <button class="sim-btn ${this.isRunning ? 'btn-stop' : 'btn-start'}" id="simToggleBtn">
                            ${this.isRunning ? '⏸ Pause Sim' : '▶ Start Real-time Sim'}
                        </button>
                        <button class="sim-btn btn-step" id="simStepBtn">⏭ Step (+30s)</button>
                        <button class="sim-btn btn-reset" id="simResetBtn">🔄 Reset Day</button>
                    </div>
                </div>

                <!-- Tellers Row -->
                <div class="tellers-grid">
                    ${tellersHtml}
                </div>

                <!-- Queue Waiting Area -->
                <div class="queue-area">
                    <div class="queue-area-header">
                        <h4>
                            <span>🚶‍♂️ Bank Lobby Waiting Line</span>
                            <span class="badge badge-info">${this.queue.length} in queue</span>
                        </h4>
                        <div class="queue-quick-stats">
                            <span>Max Peak Queue: <strong>${this.stats.maxQueueLength}</strong></span>
                            <span>Avg Wait: <strong>${avgWait} mins</strong></span>
                            <span>Total Arrived: <strong>${this.stats.totalArrived}</strong></span>
                        </div>
                    </div>
                    <div class="queue-line-track">
                        ${queueHtml}
                    </div>
                </div>
            </div>
        `;

        // Wire event buttons
        const toggleBtn = this.container.querySelector('#simToggleBtn');
        const stepBtn = this.container.querySelector('#simStepBtn');
        const resetBtn = this.container.querySelector('#simResetBtn');

        if (toggleBtn) {
            toggleBtn.onclick = () => {
                if (this.isRunning) this.stop();
                else this.start();
                this.render();
            };
        }
        if (stepBtn) {
            stepBtn.onclick = () => this.step();
        }
        if (resetBtn) {
            resetBtn.onclick = () => this.reset();
        }
    }
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = BankQueueSimulator;
}
