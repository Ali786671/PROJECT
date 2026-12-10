const { By } = require('selenium-webdriver');
const BasePage = require('./BasePage');

class CatalogPage extends BasePage {
  get locators() {
    return {
      tabPane: By.id('tab-catalog'),
      searchInput: By.id('catalogSearch'),
      grid: By.id('catalogGrid'),
      cards: By.css('#catalogGrid .crop-card'),
      categoryChips: By.css('#tab-catalog .chips-row .chip')
    };
  }

  async search(query) {
    await this.setInputValue(this.locators.searchInput, query);
    await this.driver.executeScript(
      "document.getElementById('catalogSearch').dispatchEvent(new Event('input'));"
    );
  }

  async selectCategory(label) {
    const chips = await this.findAll(this.locators.categoryChips);
    for (const chip of chips) {
      const txt = (await chip.getText()).trim().toLowerCase();
      if (txt.includes(label.toLowerCase())) {
        await this.driver.executeScript('arguments[0].click();', chip);
        return true;
      }
    }
    return false;
  }

  async getCardCount() {
    const cards = await this.findAll(this.locators.cards);
    return cards.length;
  }
}

module.exports = CatalogPage;
