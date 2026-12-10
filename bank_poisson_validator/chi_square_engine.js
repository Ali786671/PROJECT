/**
 * Chi-Square Goodness of Fit Statistical Engine for Poisson Distribution
 * Implements high-precision probability, cumulative distribution, bin pooling,
 * and Erlang-C queuing models for bank customer arrival validation.
 */

class PoissonChiSquareEngine {
    constructor() {
        // Lanczos Gamma Approximation Coefficients (g=7, n=9)
        this.GAMMA_G = 7;
        this.GAMMA_C = [
            0.99999999999980993,
            676.5203681218851,
            -1259.1392167224028,
            771.32342877765313,
            -176.61502916214059,
            12.507343278686905,
            -0.13857109526572012,
            9.9843695780195716e-6,
            1.5056327351493116e-7
        ];
    }

    /**
     * Accurate natural log of Gamma function: ln(Γ(z))
     */
    logGamma(z) {
        if (z < 0.5) {
            return Math.log(Math.PI / Math.sin(Math.PI * z)) - this.logGamma(1 - z);
        }
        z -= 1;
        let x = this.GAMMA_C[0];
        for (let i = 1; i < this.GAMMA_G + 2; i++) {
            x += this.GAMMA_C[i] / (z + i);
        }
        const t = z + this.GAMMA_G + 0.5;
        return 0.5 * Math.log(2 * Math.PI) + (z + 0.5) * Math.log(t) - t + Math.log(x);
    }

    /**
     * Factorial for integer n via logGamma: n! = Γ(n + 1)
     */
    factorial(n) {
        if (n < 0) return 0;
        if (n === 0 || n === 1) return 1;
        if (n <= 170) {
            let res = 1;
            for (let i = 2; i <= n; i++) res *= i;
            return res;
        }
        return Math.exp(this.logGamma(n + 1));
    }

    /**
     * Poisson Probability Mass Function: P(X = k) = (λ^k * e^-λ) / k!
     */
    poissonPmf(k, lambda) {
        if (lambda <= 0) return k === 0 ? 1 : 0;
        if (k < 0) return 0;
        // In log space for numerical stability with large k or lambda
        const logP = k * Math.log(lambda) - lambda - this.logGamma(k + 1);
        return Math.exp(logP);
    }

    /**
     * Regularized lower incomplete gamma function P(s, x) = γ(s, x) / Γ(s)
     */
    gammaLowerIncomplete(s, x) {
        if (x <= 0 || s <= 0) return 0;
        if (x < s + 1.0) {
            // Series expansion
            let sum = 1.0 / s;
            let term = sum;
            for (let n = 1; n < 150; n++) {
                term = (term * x) / (s + n);
                sum += term;
                if (Math.abs(term / sum) < 1e-14) break;
            }
            return sum * Math.exp(-x + s * Math.log(x) - this.logGamma(s));
        } else {
            // Continued fraction for upper incomplete gamma Q(s, x), then P = 1 - Q
            return 1.0 - this.gammaUpperIncompleteContinuedFraction(s, x);
        }
    }

    gammaUpperIncompleteContinuedFraction(s, x) {
        const TINY = 1e-30;
        let b = x + 1.0 - s;
        let c = 1.0 / TINY;
        let d = 1.0 / b;
        let h = d;

        for (let i = 1; i <= 200; i++) {
            const an = -i * (i - s);
            b += 2.0;
            d = an * d + b;
            if (Math.abs(d) < TINY) d = TINY;
            c = b + an / c;
            if (Math.abs(c) < TINY) c = TINY;
            d = 1.0 / d;
            const del = d * c;
            h *= del;
            if (Math.abs(del - 1.0) < 1e-14) break;
        }
        return Math.exp(-x + s * Math.log(x) - this.logGamma(s)) * h;
    }

    /**
     * Chi-Square Cumulative Distribution Function (CDF)
     * F(x; df) = P(df/2, x/2)
     */
    chiSquareCdf(x, df) {
        if (x <= 0 || df <= 0) return 0;
        return Math.min(1.0, Math.max(0.0, this.gammaLowerIncomplete(df / 2.0, x / 2.0)));
    }

    /**
     * Chi-Square p-value: P(X >= chi2_stat) = 1 - CDF
     */
    chiSquarePValue(stat, df) {
        if (stat <= 0) return 1.0;
        if (df <= 0) return 1.0;
        return Math.max(0, 1.0 - this.chiSquareCdf(stat, df));
    }

    /**
     * Chi-Square Critical Value (Inverse CDF / Quantile Function)
     * Finds x such that CDF(x, df) = 1 - alpha using binary search + Newton refinement
     */
    chiSquareCriticalValue(alpha, df) {
        if (df <= 0) return 0;
        const targetCdf = 1.0 - alpha;
        
        // Initial bracket
        let low = 0.0;
        let high = Math.max(10.0, df * 4.0);
        while (this.chiSquareCdf(high, df) < targetCdf) {
            high *= 2.0;
        }

        // Bisection method
        for (let iter = 0; iter < 60; iter++) {
            const mid = (low + high) / 2.0;
            const cdfMid = this.chiSquareCdf(mid, df);
            if (Math.abs(cdfMid - targetCdf) < 1e-7) {
                return mid;
            }
            if (cdfMid < targetCdf) {
                low = mid;
            } else {
                high = mid;
            }
        }
        return (low + high) / 2.0;
    }

    /**
     * Chi-Square Probability Density Function (PDF)
     */
    chiSquarePdf(x, df) {
        if (x <= 0 || df <= 0) return 0;
        const k = df / 2.0;
        const logPdf = (k - 1) * Math.log(x) - x / 2.0 - k * Math.log(2) - this.logGamma(k);
        return Math.exp(logPdf);
    }

    /**
     * Core Analysis Method:
     * Takes an array of raw frequency bins { k: integer, count: integer }
     * Performs parameter estimation, Poisson probability distribution,
     * Cochran bin pooling (E >= 5), chi-square test statistic, df calculation,
     * critical value, and p-value.
     */
    analyze(rawData, alpha = 0.05, minExpected = 5.0) {
        // 1. Sort by k
        const sorted = [...rawData].sort((a, b) => a.k - b.k);

        // 2. Summary stats
        let totalIntervals = 0;
        let totalArrivals = 0;
        for (const item of sorted) {
            totalIntervals += item.count;
            totalArrivals += item.k * item.count;
        }

        if (totalIntervals === 0) {
            throw new Error("Dataset contains 0 total intervals.");
        }

        const lambda = totalArrivals / totalIntervals;

        // Sample Variance and Variance-to-Mean Ratio (VMR)
        let sumSquaredDiff = 0;
        for (const item of sorted) {
            sumSquaredDiff += item.count * Math.pow(item.k - lambda, 2);
        }
        const sampleVariance = totalIntervals > 1 ? sumSquaredDiff / (totalIntervals - 1) : 0;
        const vmr = lambda > 0 ? sampleVariance / lambda : 1;

        // 3. Compute unpooled theoretical Poisson probabilities & expected frequencies
        const maxK = sorted[sorted.length - 1].k;
        const unpooledRows = [];
        let cumulativeProb = 0;

        for (let i = 0; i < sorted.length; i++) {
            const item = sorted[i];
            const k = item.k;
            const O = item.count;

            let prob = 0;
            let label = `${k}`;

            if (i === sorted.length - 1) {
                // Tail bin (>= maxK) to ensure probabilities sum strictly to 1.0
                prob = Math.max(0, 1.0 - cumulativeProb);
                label = `${k}+`;
            } else {
                prob = this.poissonPmf(k, lambda);
                cumulativeProb += prob;
            }

            const E = totalIntervals * prob;

            unpooledRows.push({
                k: k,
                label: label,
                observed: O,
                prob: prob,
                expected: E
            });
        }

        // 4. Cochran's Pooling Algorithm (E >= minExpected)
        // Standard procedure: pool tails from right-to-left or left-to-right to ensure E >= 5
        const pooledBins = this.poolBins(unpooledRows, minExpected);

        // 5. Compute Chi-Square Components on Pooled Bins
        let chiSquareStat = 0;
        const computationSteps = [];

        for (const bin of pooledBins) {
            const diff = bin.observed - bin.expected;
            const diffSq = diff * diff;
            const chiComponent = bin.expected > 0 ? diffSq / bin.expected : 0;
            chiSquareStat += chiComponent;

            computationSteps.push({
                binLabel: bin.label,
                range: bin.range,
                observed: bin.observed,
                prob: bin.prob,
                expected: bin.expected,
                diff: diff,
                diffSq: diffSq,
                chiComponent: chiComponent
            });
        }

        // 6. Degrees of Freedom
        // df = k' - 1 - p (where k' is pooled bin count, 1 is for sum constraint, p=1 is for estimated lambda)
        const pooledBinCount = pooledBins.length;
        const estimatedParams = 1; // lambda was estimated from the sample mean
        const df = pooledBinCount - 1 - estimatedParams;

        // 7. Critical Value and P-Value
        const criticalValue = df > 0 ? this.chiSquareCriticalValue(alpha, df) : 0;
        const pValue = df > 0 ? this.chiSquarePValue(chiSquareStat, df) : 1;
        const isHypothesisRejected = df > 0 ? (chiSquareStat > criticalValue || pValue < alpha) : false;

        return {
            totalIntervals,
            totalArrivals,
            lambda,
            sampleVariance,
            vmr,
            alpha,
            unpooledRows,
            pooledBins,
            computationSteps,
            chiSquareStat,
            pooledBinCount,
            estimatedParams,
            df,
            criticalValue,
            pValue,
            isHypothesisRejected,
            status: isHypothesisRejected ? "REJECT_H0" : "FAIL_TO_REJECT_H0"
        };
    }

    /**
     * Pools bins so that all expected frequencies satisfy E >= minExpected (Cochran's rule)
     */
    poolBins(unpooled, minExpected = 5.0) {
        if (unpooled.length <= 2) {
            // Cannot pool further
            return unpooled.map(u => ({ ...u, range: [u.k, u.k] }));
        }

        const bins = unpooled.map(u => ({
            label: u.label,
            range: [u.k, u.k],
            observed: u.observed,
            prob: u.prob,
            expected: u.expected,
            items: [u]
        }));

        // Pool from right end (tail) first if expected < 5
        let i = bins.length - 1;
        while (i > 0 && bins[i].expected < minExpected) {
            const current = bins.pop();
            const prev = bins[bins.length - 1];
            prev.observed += current.observed;
            prev.prob += current.prob;
            prev.expected += current.expected;
            prev.range[1] = current.range[1];
            prev.label = `${prev.range[0]} - ${prev.range[1] >= unpooled[unpooled.length - 1].k ? prev.range[1] + '+' : prev.range[1]}`;
            prev.items.push(...current.items);
            i--;
        }

        // Pool from left end (head) if k=0 expected < 5
        while (bins.length > 2 && bins[0].expected < minExpected) {
            const first = bins.shift();
            const second = bins[0];
            second.observed += first.observed;
            second.prob += first.prob;
            second.expected += first.expected;
            second.range[0] = first.range[0];
            second.label = `${second.range[0]} - ${second.range[1]}`;
            second.items.unshift(...first.items);
        }

        // Clean up labels
        for (const b of bins) {
            if (b.range[0] === b.range[1]) {
                if (b.range[0] === unpooled[unpooled.length - 1].k) {
                    b.label = `${b.range[0]}+ arrivals`;
                } else {
                    b.label = `${b.range[0]} arrivals`;
                }
            } else {
                b.label = `${b.range[0]} to ${b.range[1]}+ arrivals`;
            }
        }

        return bins;
    }

    /**
     * Erlang-C Queuing Model Calculator (M/M/c Model)
     * For validated Poisson arrivals at the bank branch
     * 
     * @param {number} lambda - Arrival rate (customers per hour)
     * @param {number} mu - Service rate per teller (customers per hour)
     * @param {number} c - Number of active tellers
     */
    calculateQueueMetrics(lambda, mu, c) {
        if (c <= 0 || mu <= 0 || lambda < 0) {
            return { error: "Invalid queuing parameters" };
        }

        const a = lambda / mu; // Offered load (Erlangs)
        const rho = a / c;    // Server utilization

        if (rho >= 1.0) {
            return {
                isStable: false,
                utilization: rho,
                offeredLoad: a,
                message: "System Unstable: Customer arrival rate exceeds bank teller service capacity! The line will grow indefinitely."
            };
        }

        // Erlang-C formula for P(queueing)
        let sumA = 0;
        for (let n = 0; n < c; n++) {
            sumA += Math.pow(a, n) / this.factorial(n);
        }

        const termC = (Math.pow(a, c) / this.factorial(c)) * (1.0 / (1.0 - rho));
        const p0 = 1.0 / (sumA + termC); // Probability of empty system
        const Pq = termC * p0;           // Erlang C: Probability an arriving customer waits

        // Average queue length Lq (customers in line)
        const Lq = (Pq * rho) / (1.0 - rho);

        // Average waiting time in line Wq (in hours)
        const WqHours = lambda > 0 ? Lq / lambda : 0;
        const WqMinutes = WqHours * 60;

        // Average time in system W (waiting + service)
        const WHours = WqHours + (1.0 / mu);
        const WMinutes = WHours * 60;

        // Average customers in bank L (in queue + at tellers)
        const L = Lq + a;

        return {
            isStable: true,
            c: c,
            lambda: lambda,
            mu: mu,
            offeredLoad: a,
            utilization: rho,
            p0: p0,
            probWait: Pq,
            Lq: Lq,
            WqMinutes: WqMinutes,
            L: L,
            WMinutes: WMinutes,
            serviceMinutes: (1.0 / mu) * 60
        };
    }
}

// Export for browser or node
if (typeof module !== 'undefined' && module.exports) {
    module.exports = PoissonChiSquareEngine;
}
