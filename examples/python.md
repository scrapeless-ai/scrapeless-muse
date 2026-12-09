# Inspect the requests locally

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

## Search and fetch a page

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

## Resume a pending search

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
