# Validating the Poisson Model for Customer Arrivals at a Bank Branch Using the Chi-Square Goodness of Fit Test 🏦📊

An interactive, responsive, and mathematically rigorous educational and operations research web application dedicated to validating Poisson point processes in bank customer arrival dynamics.

---

## 📌 Project Overview

In commercial banking, optimizing teller staffing and minimizing customer queue times requires accurate predictive modeling of customer arrival patterns. Classical queueing models ($M/M/1$, $M/M/c$, Erlang-C) assume that customer arrivals follow a **memoryless, stationary Poisson process**. 

This project provides an empirical validation framework using **Pearson's Chi-Square Goodness of Fit Test** to determine whether real-world customer arrival counts adhere to the theoretical Poisson distribution or deviate due to peak-hour clustering, batch arrivals, or schedule pacing.

---

## 🌟 Key Features of the Website

1. **Executive KPI Dashboard**:
   - Real-time display of sample size ($N$), estimated arrival rate ($\hat{\lambda} = \bar{X}$), variance-to-mean ratio (VMR / Dispersion Index $D$), Chi-Square test statistic ($\chi^2$), degrees of freedom ($df$), critical value ($\chi^2_{\alpha, df}$), and $p$-value.
   - High-contrast diagnostic verdict banner (Fail to Reject $H_0$ / Reject $H_0$) with managerial operational explanations.

2. **Theoretical Foundations & The 4 Poisson Axioms**:
   - Explains the mathematical requirements for a Poisson process:
     - **Independence**: Arrivals across non-overlapping windows are uncoupled.
     - **Stationarity**: Probability of arrival depends only on window length $\Delta t$.
     - **Singularity (Orderliness)**: Negligible chance of 2+ arrivals simultaneously ($o(\Delta t)$).
     - **Proportionality**: Probability of 1 arrival is $\lambda \Delta t$.
   - Includes real-world banking reality checks showing when these axioms hold or fail.

3. **Empirical Bank Datasets & Interactive Scenario Explorer**:
   - **Morning Steady Flow (9:30 AM – 12:30 PM)**: Stable flow, $\hat{\lambda} \approx 2.98$ arrivals per 10-min window. Validates Poisson model ($p \approx 0.88$).
   - **Afternoon Business Hours (2:00 PM – 4:30 PM)**: Moderate foot-traffic, validates Poisson model ($p \approx 0.65$).
   - **Downtown Lunch Rush Peak (12:00 PM – 2:00 PM)**: Overdispersed ($D = 1.72$), batch arrivals (co-workers, couples). Strongly rejects Poisson ($p < 0.0001$), explaining why negative binomial or NHPP models are needed.
   - **Wealth Advisory Desk (Scheduled Appointments)**: Underdispersed ($D = 0.44$) due to appointment pacing.
   - **Custom Data Editor**: Add, modify, or delete arrival frequency rows interactively.

4. **Transparent Step-by-Step Chi-Square Computation Table**:
   - Tabulates $k$, Observed Frequency ($O_i$), Poisson Probability $P(X=k)$, Expected Frequency ($E_i$), Cochran pooling ($E_i \ge 5$), Residuals $(O_i - E_i)$, and component Chi-Square contributions $\frac{(O_i - E_i)^2}{E_i}$.

5. **Visual Diagnostics**:
   - **Observed vs. Expected Bar Chart**: Dual-colored bars comparing empirical counts against theoretical Poisson curves.
   - **Chi-Square Distribution Curve**: Plots the continuous $\chi^2(df)$ PDF with shaded rejection region and dynamic marker showing where the test statistic lands.
   - **Equidispersion Gauge**: Interactive indicator showing whether the process is underdispersed, equidispersed, or overdispersed.

6. **Queueing Theory Application ($M/M/c$ Bank Branch Operations)**:
   - Connects statistical validation directly to branch management:
     - Active teller counter sliders ($c = 1 \dots 6$).
     - Average service duration slider.
     - Real-time computation of teller utilization ($\rho$), average waiting time in line ($W_q$), queue length ($L_q$), and total customer time in branch ($W$).
     - Automated SLA / bottleneck advisory alert.

7. **Live Dynamic Bank Lobby Visualizer**:
   - Real-time animated simulation showing tellers at counter windows and customers entering the lobby, waiting in line, and being served.

8. **Interactive Knowledge Assessment Quiz**:
   - 4 conceptual multiple-choice questions testing degrees of freedom, Cochran's rule, overdispersion, and queueing remedies with instant scoring and explanations.

9. **Publication-Ready Academic Paper & PDF Export**:
   - Complete formal paper format (Title, Abstract, Introduction, Methodology, Results, Managerial Insights, References).
   - Styled for `@media print` with clean one-click PDF generation.

---

## 📐 Mathematical Formulation

### 1. Hypotheses
$$H_0: X \sim \text{Poisson}(\lambda) \quad \text{vs.} \quad H_1: X \nsim \text{Poisson}(\lambda)$$

### 2. Maximum Likelihood Parameter Estimation
$$\hat{\lambda} = \bar{X} = \frac{\sum_{k=0}^{m} k \cdot O_k}{\sum_{k=0}^{m} O_k}$$

### 3. Theoretical Expected Frequencies
$$P(X = k) = \frac{e^{-\hat{\lambda}} \hat{\lambda}^k}{k!}, \quad E_k = N \cdot P(X = k)$$

### 4. Cochran's Rule of Five
Adjacent tail categories with $E_k < 5.0$ are pooled into composite categories $k'$.

### 5. Chi-Square Test Statistic
$$\chi^2 = \sum_{i=1}^{k'} \frac{(O_i' - E_i')^2}{E_i'}$$

### 6. Degrees of Freedom
$$df = k' - 1 - p = k' - 2$$
*(1 degree lost for the frequency sum constraint $\sum E_i = N$; 1 degree lost for estimating parameter $\lambda$ from sample data).*

---

## 🚀 How to Run the Website

### Option 1: Direct Double-Click (Zero Setup Required)
Open `bank_poisson_validator/index.html` in any modern web browser (Google Chrome, Microsoft Edge, Mozilla Firefox, Safari).

### Option 2: Windows Batch Launcher
Double-click `run_bank_website.bat` in the project root.

### Option 3: Python Local Web Server
Run:
```bash
python launch_website.py
```
Then visit: [http://localhost:5500](http://localhost:5500)

---

## 📂 Project Directory Structure

```
bank_poisson_validator/
├── index.html              # Main application web page with all sections
├── styles.css              # Fintech/Academic design stylesheet with print support
├── chi_square_engine.js    # Statistical algorithms, Lanczos gamma, Erlang-C formulas
├── queue_simulator.js      # Animated bank branch lobby queue simulation
├── app.js                  # UI controllers, dynamic SVG charts, quiz, and event binding
└── README.md               # Complete documentation
```
