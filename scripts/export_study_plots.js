// Save each chart of the full-study page as a PNG. Usage: node scripts/export_study_plots.js PAGE.html OUTPUT_DIR
const { chromium } = require('playwright');
const path = require('path');
const charts = [['dots', '1_party'], ['gaps', '2_committees'], ['firms', '3_company_shares'], ['own', '4_shares_and_committees'], ['inc', '5_state_income'], ['house', '6_households'], ['trades', '7_trades'], ['who_has', '8_outside_income']];
(async () => {
  const [page, out] = process.argv.slice(2), b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1100, height: 900 }, deviceScaleFactor: 2, colorScheme: 'light' });
  await p.goto('file://' + path.resolve(page)); await p.waitForTimeout(600);
  await p.evaluate(() => document.getElementById('hint').remove());
  for (const [id, name] of charts) {
    const clip = await p.evaluate(id => { // from the section heading to the end of the chart
      let c = document.getElementById(id); c = c.closest('.two') || c;
      let h = c; while (h.tagName !== 'H2') h = h.previousElementSibling;
      const t = h.getBoundingClientRect().top + scrollY - 20;
      const n = c.nextElementSibling; if (n && n.matches('.sm')) c = n; // keep the note under the chart
      return { x: 0, y: t, width: 1100, height: c.getBoundingClientRect().bottom + scrollY + 12 - t };
    }, id);
    await p.screenshot({ path: path.join(out, `full_study_${name}.png`), clip, fullPage: true });
  }
  await b.close();
})();
