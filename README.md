<p align="center"><a href="https://app.scrapeless.com/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=scrapeless-muse"><img src="assets/banner.png" alt="Check public retail listings with Muse and Scrapeless" width="100%"></a></p>

# Scrapeless for Muse

Use Muse to find US retailer pages for two unlocked phones, check the selected variants and save an English report and CSV. The optional Python client lets you inspect the same search and page requests independently.

**[Get $5 in free credits · No credit card required](https://app.scrapeless.com/?utm_source=github&utm_medium=referral&utm_campaign=scrapeless-muse)**

<p align="center">
  <a href="https://app.scrapeless.com/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=scrapeless-muse"><img src="assets/start-free.png" alt="Get started with Scrapeless" width="161" height="28" /></a>
  <a href="https://www.scrapeless.com/en/blog?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=scrapeless-muse&amp;utm_content=repository-readme"><img src="assets/blog.png" alt="Read Scrapeless guides" width="168" height="28" /></a>
  <a href="https://x.com/Scrapelessteam?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=scrapeless-muse&amp;utm_content=repository-readme"><img src="assets/x.png" alt="Follow Scrapeless on X" width="140" height="28" /></a>
  <a href="https://www.linkedin.com/company/scrapeless/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=scrapeless-muse&amp;utm_content=repository-readme"><img src="assets/linkedin.png" alt="Follow Scrapeless on LinkedIn" width="190" height="28" /></a>
</p>

## Choose a starting point

| If you want to… | Start here | What you get |
| --- | --- | --- |
| Compare two phones in Muse | [Run the three chat messages](prompts/phone-price-check.md) | A report and a CSV in your Muse Library, including listings that could not be verified |
| Try the local example without credentials | [Replay a saved response](#inspect-the-requests-locally) | A two-column CSV of candidate titles and URLs |
| Inspect a real request from your terminal | [Search and fetch a page](#search-and-fetch-a-page) | Full response bodies plus a receipt for the retailer request |

## Run in Muse

1. Sign in to [Muse](https://muse.ai/). Obtain a Scrapeless key with access to Google Search and Web Unlocker.
2. Open the [three workflow messages](prompts/phone-price-check.md). Send the connection message and enter the key in Muse’s secure form. Reuse the connector if it is already authorized.
3. Send the planning message. Check the models and colors. Send the run message to start one search per model and check up to three retailer URLs each.
4. In Muse’s Library, open the report and CSV. A qualifying offer needs a matching model, capacity, color, new condition, factory-unlocked status, stock and an outright USD price. Check the page source and purchase terms for each price. A successful search may yield zero verified offers.

### What a completed check looks like

In the December 9, 2026 Muse run, each phone search returned nine organic links. Muse checked five retailer pages across both phones. None established an in-stock, new, factory-unlocked offer for the exact configuration.

| Listing | Page evidence | Report decision |
| --- | --- | --- |
| Galaxy S25 at SmartphonesPLUS | Navy, 128 GB, $449.95, in stock, Good used condition | Exclude from the new-phone comparison |
| Pixel 9 at Cellification | Page request timed out after 60 seconds | Leave the verified price blank. The search snippet alone does not confirm it. |

These are examples from that run. Retail prices and stock can change.

## Inspect the requests locally

The companion script uses the Python standard library. Use a current Python 3 release and run commands from the repository root. The local client saves candidate URLs and page bodies for inspection. Muse performs the cross-page assessment and writes the final report.

Try the included synthetic search response without an account or network access:

```sh
python3 scrapeless.py replay examples/search.synthetic.json --out runs/offline
cat runs/offline/candidates.csv
```

Expected output for this synthetic fixture:

```csv
title,source_url
Example phone listing (synthetic),https://example.com/phone
```

The local CSV lists pages to inspect. It has no verified price or stock column. Each command writes to a **new** directory so earlier evidence is preserved.

### Search and fetch a page

In Bash, read the API key without echoing it. The script reads the environment variable directly and does not load .env files.

```bash
read -rs -p "Scrapeless API key: " SCRAPELESS_API_KEY
echo
export SCRAPELESS_API_KEY
python3 scrapeless.py search "Samsung Galaxy S25 128GB Navy factory unlocked" --out runs/galaxy
python3 scrapeless.py search "Google Pixel 9 128GB Obsidian factory unlocked" --out runs/pixel
cat runs/galaxy/candidates.csv
```

Select a public retailer product URL from either CSV. Then fetch it:

```bash
read -r -p "Retailer product URL: " PRODUCT_URL
python3 scrapeless.py page "$PRODUCT_URL" --out runs/retailer-1
cat runs/retailer-1/receipt.json
```

Read `page.body` alongside the receipt. An HTTP 200 and a nonempty body confirm transport only. A category page, a used phone or an installment offer does not establish the price of a new phone. Raw bodies can include transient service URLs. Keep `runs/` private.

### Resume a pending search

The client saves the complete submission and poll responses. On HTTP 201 it polls the result endpoint with the same task ID, up to ten times with three-second intervals. Each network request has a 90-second socket timeout. If the result is still pending, check the original task in a new directory:

```sh
python3 scrapeless.py resume "$(cat runs/galaxy/task-id.txt)" --out runs/galaxy-resumed
```

If the initial submission times out before an ID is received, the remote outcome is unknown. Review the dashboard before starting a replacement task.

## Development

```sh
python3 -m unittest discover -s tests -v
```

The tests exercise full-body retention, pending task recovery, spreadsheet-safe candidate text and HTTP errors without consuming API credits.

## API references

- [Google Search request](https://docs.scrapeless.com/en/docs/scraping-api/google-search/quickstart/?utm_source=github&utm_medium=referral&utm_campaign=scrapeless-muse)
- [Task results and polling](https://docs.scrapeless.com/en/docs/scraping-api/results-and-polling/?utm_source=github&utm_medium=referral&utm_campaign=scrapeless-muse)
- [Web Unlocker request](https://docs.scrapeless.com/en/docs/web-unlocker/quickstart/?utm_source=github&utm_medium=referral&utm_campaign=scrapeless-muse)
