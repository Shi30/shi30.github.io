# Shivam Pandit’s academic website

[Public website](https://shi30.github.io/) · [Google Scholar profile](https://scholar.google.com/citations?user=-_ul5WEAAAAJ)

## Update the site

Edit the text in `docs/index.html`, keeping the METRICS and ADDITIONS comment pairs. Replace `docs/Shivam-Pandit-CV.docx` to update the CV. Changes on main trigger the Pages workflow. To preview offline, open docs/index.html. Keep the Google verification file in docs so Search Console can verify ownership.

## Scholar refresh

GitHub Actions checks the public Scholar profile daily at 08:21 UTC and on demand under Actions → Refresh Google Scholar and publish. The profile supplies all-time citations, h-index and total Scholar records. The total includes preprints, abstracts and corrections. Curated works retain verified titles, DOI links and publication types. Newly seen records appear under Additional works on Google Scholar until their type is verified. To curate one, add it to the appropriate section and put its Scholar identifier in CURATED in refresh.py. The excluded author correction stays out of the bibliography.

The refresh validates the profile, metrics and pagination before publishing. A blocked or incomplete scheduled read fails the job and leaves the last deployment and its date online. For an ordinary edit, the push workflow can publish using the most recent available verified snapshot. The website displays the date of the source data. PUBLISH_APPROVED must equal yes for the publication job.

## Readership and discovery

GitHub-hosted requests may be blocked by Google Scholar. For provider-backed daily updates, save your SerpApi key as a GitHub Actions repository secret named SERPAPI_KEY (Settings → Secrets and variables → Actions → New repository secret), then run the workflow manually. Keep the key in GitHub Secrets. On subsequent runs the workflow uses the Google Scholar Author API for this profile.

Flag Counter provides the visitor-country counts and page views. The service starts counting when the counter is created. Its statistics cannot reconstruct earlier visits. Approximate locations depend on IP geolocation and browser tracking protections.

The canonical URL, sitemap, structured profile data and Google verification file support regular Google Search. On Google Scholar, the Homepage field in the owner's public author profile controls the link to the personal website.
