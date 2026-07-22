# Public Track Site

This folder is the public-safe landing page for the Camunda 7 Practice Track.
It is intentionally separate from the FastAPI Academy and contains no learner
database, local runtime configuration, or private review feedback. The two
images in `assets/` are specifically reviewed proof screenshots; they contain
no credentials, personal Windows paths, or learner data.

## Local preview

Open `index.html` in a browser. The site uses only static HTML and CSS; no
package installation or build step is required.

## GitHub Pages

The repository workflow `.github/workflows/deploy-public-track.yml` uploads
only this folder. To enable publishing, a repository administrator must set
**Settings → Pages → Source → GitHub Actions**. The first push that changes this
folder or the workflow will then deploy the public site.

Before publishing, review every external GitHub link and keep personal paths,
credentials, unreviewed screenshots, and private mentor feedback out of this
folder.
