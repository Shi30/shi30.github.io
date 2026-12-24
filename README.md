# Shivam Pandit’s academic website

[Visit the website](https://shi30.github.io/) · [Open the editor](https://app.pagescms.org/) · [Check deployments](https://github.com/Shi30/shi30.github.io/actions/workflows/publications.yml) · [Google Scholar](https://scholar.google.com/citations?user=-_ul5WEAAAAJ)

Research in computational molecular biophysics at the University of Tennessee, Knoxville, and the UT/ORNL Center for Molecular Biophysics. The site includes research, publications, conference presentations, awards, teaching, technical expertise, news and photographs.

## Edit the website

1. Open [Pages CMS](https://app.pagescms.org/) and sign in with GitHub. The first time, review the requested GitHub App permissions and select only **Shi30/shi30.github.io**. No paid plan or API key is needed for this editor.
2. Open the repository and select **main**. The hosted editor uses the fields below.
3. Check each entry before saving. Saving to main creates a commit and starts a public website update. Only upload files you want to make public. Older files can remain in the uploads folder and Git history after a change.
4. Check the [Actions page](https://github.com/Shi30/shi30.github.io/actions) for a successful run, then open [your website](https://shi30.github.io/). If the build fails, the previous successful version stays online. Correct the entry or file and save again.

### News and milestones

Choose a category, a headline, the date, a short description and an optional HTTPS link. Use a complete date like 2026-09-30, or a year if that is all you know. A complete date sorts ahead of year-only entries for the same year. The three newest items appear on Home and all appear on News.

* **Conference** also appears on Conferences.
* **Certification** and **Achievement** also appear on Awards & honors.
* **LinkedIn** lets you share a post. Copy its public link and write the text visitors should see. For a certificate, choose Certification instead and paste the public credential or LinkedIn link. The editor does not read your account.
* **News** is for everything else. Choose an existing entry to update or remove it. A manual entry with the same headline as an automatic Scholar item takes priority in the news feed.

### Photo gallery

Upload a JPG, PNG or WebP into the main uploads folder. Choose Conferences, Awards or Research. Add a short title and caption, then describe the image for people using screen readers. The first four entries also appear on Home. Check who is visible, badges, presentation slides and photo location metadata before uploading. Only share photographs you have permission to publish.

### Curriculum vitae

Choose a PDF or DOCX in the uploads folder. Saving updates the Home, About and Contact download buttons together. The original Word download address is also refreshed when using a DOCX. A switch to PDF changes the download URL.

## What happens automatically

The GitHub workflow is scheduled for 08:21 UTC daily. GitHub may start it later. It checks the Google Scholar profile using the existing SerpApi secret. With the current profile size, each scheduled check uses one search, about 28–31 per month. A manual workflow run also uses searches. Routine editor saves reuse the previously deployed Scholar snapshot without a provider search. Keep the existing free plan and do not add billing. The script caps a refresh at three result pages.

A successful refresh updates citations, h-index and the total number of Scholar records. The record total includes corrections. The publication list and news omit corrections. New items are dated by first detection, which can differ from publication date. Clear preprints and conference abstracts are grouped automatically. Ambiguous records appear under **New on Google Scholar** until classified. The existing peer-reviewed section stays curated. The news feed follows the current Scholar record list. A removed record stops appearing there. Manual stories stay until edited or deleted.

The existing visitor widget runs only on shi30.github.io. Local previews do not count as visits. LinkedIn posts, new photos and certificates require an editor entry.

## Preview without publishing

Open **docs/index.html** in your browser to review the saved site. For the latest publications and metrics, see the [live site](https://shi30.github.io/publications.html). The daily build publishes a fresh snapshot without committing it back to this repository.

## For maintenance

The repository root contains .pages.yml, content/, docs/, portfolio.py, refresh.py, test_portfolio.py and .github/workflows/publications.yml. Only docs/ is deployed. Use the current GitHub Actions workflow, secret SERPAPI_KEY and existing PUBLISH_APPROVED setting. Never store a token in a public file. Keep the HTML comment markers and data-metric attributes. The script reads the last deployed scholar.json before rebuilding to preserve first-seen dates. If live state cannot be read, the workflow stops to protect the last successful version.

Run `python -B refresh.py` to render local content with the saved snapshot. Run `python -B test_portfolio.py` for offline tests. The editable records live in content/updates.json, content/photos.json and content/cv.json. The original Scholar records in content/baseline.json keep the manually curated publications out of the new feed.

[Pages CMS guide](https://pagescms.org/docs/) · [LinkedIn API permissions](https://learn.microsoft.com/en-us/linkedin/shared/authentication/getting-access)
