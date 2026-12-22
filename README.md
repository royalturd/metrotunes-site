# metrotunes site

The website of [MetroTunes](https://github.com/royalturd/Metrotunes), for Windows 10 Mobile and Windows Phone 8.1:
https://royalturd.github.io/metrotunes-site/

Versions, download links and change logs come from the releases and the `CHANGELOG.md` of the app repositories.
`.github/workflows/site.yml` checks them once an hour. To update at once, open Actions, site, Run workflow.

To try it on a PC:

    python site/build.py out

Then open `out/index.html`. The page itself is in `site/index.html`; the parts between `<!--name-->` marks are filled in.
