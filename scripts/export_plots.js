// Save each chart on the page as a PNG. Usage: node scripts/export_plots.js PAGE.html OUTPUT_DIR
const { chromium } = require('playwright');
const path = require('path');
const charts = { c3: '1_market_comparison', g1: '2_net_worth_by_year', c1: '3_net_worth_by_asset', c2: '4_income_2025', g2: '5_outside_income_by_year' };
(async () => {
  const [page, out] = process.argv.slice(2), b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1100, height: 900 }, deviceScaleFactor: 2, colorScheme: 'light' });
  await p.goto('file://' + path.resolve(page)); await p.waitForTimeout(500);
  for (const [id, name] of Object.entries(charts)) {
    const clip = await p.evaluate(id => { // from the section heading to the end of the chart
      const c = document.getElementById(id); let h = c; while (h.tagName !== 'H2') h = h.previousElementSibling;
      const t = h.getBoundingClientRect().top + scrollY - 20;
      return { x: 0, y: t, width: 1100, height: c.getBoundingClientRect().bottom + scrollY + 20 - t };
    }, id);
    await p.screenshot({ path: path.join(out, name + '.png'), clip, fullPage: true });
  }
  await b.close();
})();
