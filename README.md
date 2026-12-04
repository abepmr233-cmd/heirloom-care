# The Heirloom Care

- `Daily draft` writes one article and image each day and opens a pull request. Merge it to publish.
- `Publish site` rebuilds the website whenever `main` changes.

Setup: Settings > Pages > Source: GitHub Actions. Settings > Actions > General: allow GitHub Actions to create pull requests.
Add the secret `GEMINI_API_KEY` under Settings > Secrets and variables > Actions. Never paste the key anywhere else.
