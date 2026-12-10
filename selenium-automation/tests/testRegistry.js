const { buildAuthAndAuthzCases } = require('./suites/authSuites');
const { buildUiAndNavigationCases } = require('./suites/uiNavigationSuites');
const { buildFormsCrudAndValidationCases } = require('./suites/formsCrudSuites');
const { buildQualityAndRegressionCases } = require('./suites/qualityRegressionSuites');

function getAllTestCases() {
  return [
    ...buildAuthAndAuthzCases(),
    ...buildUiAndNavigationCases(),
    ...buildFormsCrudAndValidationCases(),
    ...buildQualityAndRegressionCases()
  ];
}

module.exports = { getAllTestCases };
