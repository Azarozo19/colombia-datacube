# datacube-colombia website

Static Spanish-language website for the Colombia FORCE datacube.

The public product described by the site is observed Level-2 ARD only:

- BOA surface reflectance;
- QAI, VZN, HOT and DST;
- acquisition metadata and processing provenance.

Indices, RGB composites, BAP and gap-filled products are downstream examples,
not part of the base commercial deliverable.

## Access model

The customer-facing delivery target is Cloud Optimized GeoTIFF over HTTPS,
discovered through a STAC catalog and protected with expiring signed URLs. This
works for customers outside the operator's private network and can be read by
QGIS, GDAL and Rasterio without downloading every file first.

NFSv4 is optional for managed Linux/HPC integrations over a private VPN. It
must not be exposed directly to the public internet, and no private endpoint or
credential belongs in this repository.

The site intentionally marks the HTTPS/STAC distribution layer as the next
production stage. It does not claim that a live data endpoint exists yet.

## Edit locally

The deployable website is in `dist/`:

- `dist/index.html` contains the page, styles, and browser interactions.
- `dist/assets/` contains the images.

Because the site has no build step, changes can be previewed with:

```bash
python -m http.server 8000 --directory dist
```

Then open `http://localhost:8000`.

Basic checks before publishing:

```bash
curl --fail --silent --show-error http://localhost:8000/ >/dev/null
python3 scripts/validate_site.py
```

The contact form uses Formspree and should be tested with a controlled
submission after deployment. The Pages workflow runs the static validation
before uploading the site.

## Publish for free with GitHub Pages

1. Create a public GitHub repository and push this repository's `main` branch.
2. Open the GitHub repository's **Settings → Pages**.
3. Under **Build and deployment**, select **GitHub Actions** as the source.
4. Open the **Actions** tab and run **Deploy website to GitHub Pages**, or push
   another commit to `main`.

The workflow in `.github/workflows/pages.yml` publishes `dist/` automatically.
The default URL is:

```text
https://GITHUB-USERNAME.github.io/REPOSITORY-NAME/
```

Invite collaborators from **Settings → Collaborators** so each maintainer can
edit through their own GitHub account. A purchased custom domain can be attached
later without changing the website source.

GitHub Pages is the sole hosting target for this repository. Pushes to `main`
publish the contents of `dist/` through the Pages workflow.
