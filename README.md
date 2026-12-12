# The Polari Bible

The code and source data for the Polari edition of the King James Bible produced by the Manchester House of the Sisters of Perpetual Indulgence.

## Build and preview

The build uses Python 3, GNU Make 4.3 or later, GIMP 2.10, and XeLaTeX. On Ubuntu 24.04 (including under WSL), install the same tools used in CI:

```sh
sudo apt-get update
sudo apt-get install make python3 gimp texlive-xetex texlive-latex-extra fonts-liberation
make test
make -j2
python3 tests/check_site.py
python3 -m http.server 8000 --directory bible
```

Open [the local preview](http://localhost:8000). The build produces a static website in `bible/` and the illustrated PDF at `bible/downloads/polari-bible.pdf`. The live site requires no Python server or JavaScript framework. The book list, chapter links, and full text work without JavaScript. JavaScript powers the book filter.

Use `make pdf` to build only the PDF and `make bible.epub` for the optional EPUB (requires Pandoc). Use `make clean` to remove generated files. The PDF uses Times New Roman where installed, with Liberation Serif as the fallback used by CI.

## Edit the translation or illustrations

`kjv12.txt` is the source text. The translator reads `phrases.dict` followed by `words.dict`. Each rule is an English expression and its Polari equivalent separated by a colon. The English side supports regular expressions. Earlier rules take precedence where matches overlap.

The translator compiles the expressions once per worker and translates independent books in parallel. It writes books in canonical input order. Use `make JOBS=1` for a serial build or supply another worker count. `PickleToLaTeX.py` holds the print layout. `BuildWebsite.py` and `site/` hold the web layout and assets.

Edit the layered `.xcf` originals in GIMP. The batch exporter composites the artwork and caption layers into PNG copies. Keep caption layers visible in the source, particularly captions that have been rasterised or placed in a group.

## GitHub Pages

`Polari Bible` runs the **Build Polari Bible** check on every pull request targeting `master`. A successful build following a push to `master` deploys the same output to GitHub Pages.

Set the publishing source to **GitHub Actions** under [Settings → Pages](https://github.com/TimGJ/PolariBible/settings/pages) and set the custom domain to `polaribible.org`. The DNS records for the apex domain must point to GitHub Pages before HTTPS can be enforced. [GitHub Pages custom domain setup](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)

Protect `master` with a branch rule or ruleset requiring a pull request and the **Build Polari Bible** status check from GitHub Actions. Require branches to be up to date before merging so the check covers the latest base branch. Apply the rule to administrators as well so direct pushes cannot bypass it. The check appears in the settings after it has run successfully in the repository. [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
