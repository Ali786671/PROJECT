const fs = require('fs');
const path = require('path');
const config = require('../config/config');

fs.mkdirSync(config.logsDir, { recursive: true });
const logFile = path.join(config.logsDir, `selenium-execution-${Date.now()}.log`);

function writeLog(level, message) {
  const line = `[${new Date().toISOString()}] [${level}] ${message}`;
  if (level === 'ERROR') {
    console.error(line);
  } else {
    console.log(line);
  }
  fs.appendFileSync(logFile, line + '\n', 'utf8');
}

module.exports = {
  logFile,
  info: (msg) => writeLog('INFO', msg),
  warn: (msg) => writeLog('WARN', msg),
  error: (msg) => writeLog('ERROR', msg)
};
