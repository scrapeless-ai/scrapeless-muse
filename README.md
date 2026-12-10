<p align="center"><a href="https://app.scrapeless.com/passport/register?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=scrapeless-muse&amp;utm_content=repository-readme"><img src="assets/banner.png" alt="Check public retail listings with Muse and Scrapeless" width="100%"></a></p>

# Use Scrapeless in Muse

Connect Scrapeless to Muse to search the web and check what a page actually says. Start with a single webpage, then compare US smartphone listings and save a report and CSV in your Muse Library. Choose the Web API or [run the same comparison through the Model Context Protocol (MCP)](prompts/mcp-phone-price-check.md). Both routes start in Muse chat and use the same secure connector.

**[Get $5 in free credits · No credit card required](https://app.scrapeless.com/passport/register?utm_source=github&utm_medium=referral&utm_campaign=scrapeless-muse&utm_content=repository-readme)**

<p align="center">
  <a href="https://app.scrapeless.com/passport/register?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=scrapeless-muse&amp;utm_content=repository-readme"><img src="assets/start-free.png" alt="Get started with Scrapeless" width="161" height="28" /></a>
  <a href="https://www.scrapeless.com/en/blog?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=scrapeless-muse&amp;utm_content=repository-readme"><img src="assets/blog.png" alt="Read Scrapeless guides" width="168" height="28" /></a>
  <a href="https://x.com/Scrapelessteam?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=scrapeless-muse&amp;utm_content=repository-readme"><img src="assets/x.png" alt="Follow Scrapeless on X" width="140" height="28" /></a>
  <a href="https://www.linkedin.com/company/scrapeless/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=scrapeless-muse&amp;utm_content=repository-readme"><img src="assets/linkedin.png" alt="Follow Scrapeless on LinkedIn" width="190" height="28" /></a>
</p>

## Connect Scrapeless to Muse

Sign in to [Muse](https://muse.ai/). In the Scrapeless dashboard, open **Settings → API Key Management** and create or copy a key with access to Google Search and Web Unlocker. If Scrapeless already appears under **Settings → Connectors → Connected** in Muse, check that it authorizes the host and header below. You can then choose either method.

Send this message in Muse.

```text
Create a secure connection card for https://api.scrapeless.com.
Send the key only to that host in the x-api-token header. Wait for my approval.
```

Choose **Connect**, check the host, enter the key in the secure field and select **Add**. Keep the key out of chat.

## Method 1. Use the Web API

In the same chat, ask Muse to read a page with a known title.

```text
Use my Scrapeless connector to POST https://api.scrapeless.com/api/v2/unlocker/request once with this JSON body:
{"actor":"unlocker.webunlocker","input":{"url":"https://example.com/","method":"GET","redirect":true},"proxy":{"country":"US"}}
Report the endpoint you called, the HTTP status and the page title from the response body.
```

Check the request in Muse’s activity. Look for `/api/v2/unlocker/request`, **HTTP 200** and the title **Example Domain** in the returned HTML.

### Web API tools

| Tool | When to use it | What to check |
| --- | --- | --- |
| Google Search (`scraper.google.search`) | Find pages by keyword. | Titles and URLs in `organic_results`. |
| Web Unlocker (`unlocker.webunlocker`) | Read a specific URL. | The response status and the evidence in the page body. |

### Compare smartphone prices with the Web API

Send the following message in Muse. It requests two searches and up to six retailer pages.

```text
Run one US price check using my Scrapeless connection. Do not buy anything or create a schedule.
Check two new, factory-unlocked phones: Samsung Galaxy S25 128 GB Navy and Google Pixel 9 128 GB Obsidian.
Run Google Search once per phone. Select up to three US retailer listings per model and read each with Web Unlocker.
Count an offer only if the page confirms the exact variant, new condition, factory-unlocked status, stock and an outright USD price without activation or trade-in.
Save an English report and CSV in my Library. Record the seller, URL, check time, price and stock. Keep excluded rows with reasons. Leave unverified prices blank.
```

Open both files in your Library to review the evidence for each price. To review the plan before running it, use the [step-by-step prompts](prompts/phone-price-check.md).

### Sample results

In the December 9, 2026 Muse run, each phone search returned nine organic links. Muse checked five retailer pages across both phones. None established an in-stock, new, factory-unlocked offer for the exact configuration.

| Listing | Page evidence | Report decision |
| --- | --- | --- |
| Galaxy S25 at SmartphonesPLUS | Navy, 128 GB, $449.95, in stock, Good used condition | Exclude from the new-phone comparison |
| Pixel 9 at Cellification | Page request timed out after 60 seconds | Leave the verified price blank. The search snippet alone does not confirm it. |

These are examples from that run. Retail prices and stock can change.

## Method 2. Use the hosted MCP server

Reuse the connector above. Muse runs an MCP client on its cloud computer and connects to the [Scrapeless MCP server](https://docs.scrapeless.com/en/docs/developer-tools/scrapeless-mcp/authentication-transports/?utm_source=github&utm_medium=referral&utm_campaign=scrapeless-muse&utm_content=repository-readme) over Streamable HTTP. You can start from chat without installing software locally.

```text
Use my existing Scrapeless connector only at https://api.scrapeless.com/mcp.
Run a Python MCP client on your cloud computer. Initialize the session and list all tools.
Check the schemas for google_search and scrape_html. Report the tool count and any errors in English.
Keep credentials and session IDs private. Use MCP for every call.
```

Then follow the [two-phone MCP prompts](prompts/mcp-phone-price-check.md) to collect page evidence and export the English report and CSV. The [optional Python client](examples/python.md#inspect-mcp-tools-locally) lets you inspect the same tools locally.

| MCP method or tool | Input | What to inspect |
| --- | --- | --- |
| `tools/list` | Follow the returned cursor, if present | Current names and input schemas |
| `google_search` via `tools/call` | `q`, `gl`, `hl` | Search result links and any embedded errors |
| `scrape_html` via `tools/call` | `url` | Page identity, selected variant, seller, stock and purchase terms |

### MCP results

On December 10, 2026, Muse discovered 25 tools. The first Galaxy search returned an internal polling error inside an HTTP 200 response. A retry returned nine links. The Pixel search returned ten. A Best Buy URL identified an HP laptop, so we excluded it and checked additional Galaxy listings.

Six search calls and eight page attempts yielded no verified qualifying offers. The $482 Galaxy was refurbished. The $599 Pixel listing did not confirm factory unlock. The CSV covers all eight page attempts and four search calls. The two successful model searches are summarized above.

The [sample CSV](examples/mcp-phone-audit.csv) records the dated checks. Read the decision and reason alongside each observed price.

## Optional Python examples

For MCP discovery, search and page retrieval, see the [local MCP client](examples/python.md#inspect-mcp-tools-locally).

To inspect Web API responses independently, run this offline example from the repository root. It uses the Python 3 standard library and requires no key.

```sh
python3 scrapeless.py replay examples/search.synthetic.json --out runs/offline
cat runs/offline/candidates.csv
```

Expect one synthetic row with the columns `title` and `source_url`. The local script saves candidate links and page responses. Muse produces the final price comparison. See the [Python examples](examples/python.md) for live requests, task recovery and tests.

## Troubleshooting

| Symptom | What to do |
| --- | --- |
| Authentication fails | Check the connector host, the `x-api-token` header and the permissions on your key. |
| MCP returns HTTP 200 but the result is unusable | Check the tool content for an embedded error, then verify the URL, page identity and selected variant. Keep failed attempts in the report. |
| Web API search returns HTTP 201 | Save `taskId` and use GET on `/api/v1/scraper/result/{taskId}`. If the wait expires, resume with the same ID. |
| A retailer returns HTTP 400 or times out | Check the URL and error details. Record the failure and try another listing. Leave the price blank if only the search snippet provides it. |
| A large response fails to parse | Save and parse the complete body. Truncate only the log preview. |
| The local output directory already exists | Use a fresh path for `--out` to preserve earlier results. |

## Related documentation

[Task results and polling](https://docs.scrapeless.com/en/docs/scraping-api/results-and-polling/?utm_source=github&utm_medium=referral&utm_campaign=scrapeless-muse&utm_content=repository-readme) explains how to retrieve a pending search by task ID.

## License

This repository is available under the [MIT License](LICENSE).
