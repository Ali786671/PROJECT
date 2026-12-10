async function withRetry(fn, maxRetries = 1) {
  let lastErr;
  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    try {
      return await fn(attempt);
    } catch (err) {
      lastErr = err;
    }
  }
  throw lastErr;
}

module.exports = { withRetry };
