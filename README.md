# Shivam Pandit’s academic website

## Preview on your computer

Open the docs folder and double-click index.html. If you downloaded the ZIP, extract the entire folder first. Keep the files together so the images, links, CV and animation work. On a phone-sized screen, open the menu at the top right. Select More for technical expertise, awards, teaching, news and the gallery.

## Make an edit

Each page has a matching HTML file in docs. Open the file in a text editor, edit the words between the tags, save, and reload the page in your browser. The homepage is index.html. The three homepage news highlights also appear on news.html. Edit both copies when you change a highlight. To replace your CV, put the updated Word file in docs with the same name, Shivam-Pandit-CV.docx.

## Automatic updates

The local copy contains a dated Google Scholar snapshot. On GitHub, the existing workflow runs daily at 08:21 UTC, on a push to main and when started manually. It uses the repository secret SERPAPI_KEY. The same request updates the metrics in index.html and publications.html. Keep each data-metric attribute in both files, and keep the ADDITIONS-START and ADDITIONS-END comments in publications.html.

The Scholar record count includes all entries, including corrections. New works appear under New on Google Scholar until you classify them. To move one to its final group, add it to the corresponding list in publications.html and add its identifier from scholar.json to CURATED in refresh.py. The workflow omits corrections from the bibliography. A failed scheduled refresh leaves the previous deployment in place.

The visitor counter loads only at shi30.github.io. The homepage links to its country breakdown. Browser privacy settings can affect the count. Local preview visits do not count.

## After approval

The existing GitHub Pages repository uses .github/workflows/publications.yml and publishes docs. Pushing to main can make changes public immediately. Keep the existing repository secret, the PUBLISH_APPROVED setting and the Google verification file. After publication, check the refresh and publish jobs in GitHub Actions and compare the dates and figures on Home and Publications.
