const { By } = require('selenium-webdriver');
const BasePage = require('./BasePage');

class DiseasePage extends BasePage {
  get locators() {
    return {
      tabPane: By.id('tab-disease'),
      camBtn: By.id('pddModeCamBtn'),
      uploadBtn: By.id('pddModeUploadBtn'),
      samplesBtn: By.id('pddModeSamplesBtn'),
      cropHint: By.id('pddCropHint'),
      viewCamera: By.id('pddViewCamera'),
      viewUpload: By.id('pddViewUpload'),
      viewSamples: By.id('pddViewSamples'),
      btnStartCamera: By.id('btnStartCamera'),
      chkAutoScan: By.id('chkAutoScan'),
      leafDropzone: By.id('leafDropzone'),
      leafFileInput: By.id('leafFileInput'),
      uploadPreviewImg: By.id('uploadPreviewImg'),
      btnAnalyzeUploaded: By.id('btnAnalyzeUploaded'),
      sampleGridContainer: By.id('sampleGridContainer'),
      pddEmptyState: By.id('pddEmptyState')
    };
  }

  async selectMode(mode) {
    const map = {
      camera: this.locators.camBtn,
      upload: this.locators.uploadBtn,
      samples: this.locators.samplesBtn
    };
    await this.clickSafe(map[mode]);
  }
}

module.exports = DiseasePage;
