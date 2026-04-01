import { chromium } from "playwright";
import { pathToFileURL } from "node:url";
import path from "node:path";

const reportPath = path.resolve("report/index.html");
const reportUrl = pathToFileURL(reportPath).href;

const sections = [
  { id: "p1_schema", file: "screenshots/p1_schema.png" },
  { id: "p2_seed", file: "screenshots/p2_seed.png" },
  { id: "p3_join", file: "screenshots/p3_join.png" },
  { id: "p4_1_count", file: "screenshots/p4_1_count.png" },
  { id: "p4_2_outer_joins", file: "screenshots/p4_2_outer_joins.png" },
  { id: "p4_3_filtered", file: "screenshots/p4_3_filtered.png" },
  { id: "p4_4_grouped", file: "screenshots/p4_4_grouped.png" },
  { id: "p4_5_7_final", file: "screenshots/p4_5_7_final.png" }
];

const browser = await chromium.launch({ headless: true });
const context = await browser.newContext({
  viewport: { width: 1600, height: 2200 },
  deviceScaleFactor: 1.5
});

const page = await context.newPage();
await page.goto(reportUrl, { waitUntil: "load" });

for (const section of sections) {
  const locator = page.locator(`#${section.id}`);
  await locator.scrollIntoViewIfNeeded();
  await locator.screenshot({ path: section.file });
}

await browser.close();
