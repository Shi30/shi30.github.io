# Shivam Pandit’s academic website

## Inspect it on your computer

Extract the ZIP using **Extract All**. Open the **docs** folder and double-click **index.html**. The site, portrait and CV work offline. Publication and profile links open external websites and need internet access. On a narrow screen the portrait follows the introduction and sections stack vertically.

## Update a detail

- **Biography, background or presentations.** Open `docs/index.html` in a text editor, find the visible sentence, change the words between the HTML tags, save, and refresh the browser. Keep the paired ORCID comment markers in each publication group.
- **Photograph.** Replace `docs/portrait.jpg` with a square JPG of your choice using the same filename.
- **CV.** Replace `docs/Shivam-Pandit-CV.docx` with the Word file you want visitors to download. The current file is the complete November 2026 CV.
- **Publications.** Add a public work to your ORCID profile to include it in the next refresh. For a manually curated paper, copy a complete publication list item above the ORCID markers and edit its title, year, type and link. Use the matching group. The updater imports journal articles, preprints and conference abstracts and skips the removed author correction.
- **Scholar metrics.** The figures in the Research record section are a dated snapshot. When updating them, check the all-time column in Scholar, count peer-reviewed publications separately, and edit the figures, breakdown and month together in `docs/index.html`. The ORCID refresh only updates the bibliography.
- **Activity.** Visitors can follow your LinkedIn updates and see citation counts through the profile links. Those platforms manage the feeds. GitHub links to your current public repositories.

## Publish after approving the content

Uploading files to a public repository makes their source public immediately. Finish the private review first. Keep the private review notes, LinkedIn export and Scholar screenshots outside the repository.

1. Sign in to GitHub as **Shi30**. Check whether **Shi30.github.io** already exists. For a new site create an empty repository with that exact name. If one exists, inspect its Pages settings and back up its contents before changing anything.
2. Put the extracted source at the repository root. You should see **docs**, **refresh.py**, **visitors**, **README.md** and **.github/workflows/publications.yml** on the default branch. With GitHub Desktop, clone the repository, copy the extracted contents into the clone, review the changes, commit and push. Verify the dot-prefixed **.github** folder is present on GitHub.
3. Open **Settings → Pages → Build and deployment → Source** and select **GitHub Actions**. Leave the publication variable unset for a rehearsal. Open **Actions → Refresh ORCID publications → Run workflow** on the default branch. Open the completed run and download **reviewed-site-candidate** to inspect that version locally. The publish job should show as skipped.
4. When ready for public release, open **Settings → Secrets and variables → Actions → Variables**. Add the repository variable **PUBLISH_APPROVED** with value **yes**. Run the workflow again. Open the deployment URL from the successful publish job and check the CV, navigation and mobile layout.
5. The approved site refreshes on Mondays at 08:21 UTC, or whenever you run the workflow manually. After editing the repository, run it manually to publish changes immediately. The refresh reads public ORCID works and adds supported entries to their publication groups. It skips matching DOIs or titles. ORCID must contain a public work before it can appear. If the service fails, the workflow stops before deployment and the previous site stays online.
6. To pause new deployments, remove **PUBLISH_APPROVED**. The current site stays published. To restore earlier content, revert the content change on GitHub and run the workflow again. To take the site offline, use **Settings → Pages → Unpublish site**.

[GitHub Pages workflow guide](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) · [Running a workflow manually](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow)

## Enable country-level visitor counts after launch

The private preview runs offline. The counter activates only on shi30.github.io once you set an endpoint. It estimates distinct browsers using a random browser ID saved in local storage. Clearing storage or changing devices creates another visitor. The database records the ID and approximate first-visit country. The public response contains only totals by country.

1. In your Cloudflare dashboard, create a D1 database named **shi30-readers**. Open its Console and run `CREATE TABLE IF NOT EXISTS readers (id TEXT PRIMARY KEY, country TEXT NOT NULL);`.
2. Under Workers & Pages, create a Worker. Open its code editor, replace the starter code with the contents of **visitors/worker.mjs**, and save. Under the Worker's Bindings, add a D1 database binding named **DB** and select **shi30-readers**. Deploy the Worker when you are ready to activate the feature.
3. Copy your Worker's HTTPS address into the empty quotes on the `visitorEndpoint` line in **docs/visitors.js**. Publish the approved site. Visit it twice in the same browser and confirm the total increases only once. If you change domains, update the site origin in both files.
4. To disable collection, clear the endpoint and redeploy the site, then disable the Worker. The packaged preview never sends visits to the counter.

[Cloudflare Worker request metadata](https://developers.cloudflare.com/workers/runtime-apis/request/) · [D1 database bindings](https://developers.cloudflare.com/d1/worker-api/d1-database/)
