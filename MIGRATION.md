# Case-study migration

The six case-study pages now use the Next.js app router at `/case-studies` and
`/case-studies/<slug>`. Legacy `.html` URLs redirect permanently through
`next.config.ts`. The sitemap and application links use clean URLs.

## Editing content

The original `public/case-studies/*.html` and CSS files are retained as migration
inputs so regeneration remains reproducible. Redirects take precedence over
these public HTML files. Edit those inputs, then run:

```sh
python3 scripts/migrate-case-studies.py
```

The script regenerates `src/content/case-studies/*` and the scoped
`src/app/case-studies/case-study.css`. Direct edits to generated files will be
overwritten. It also rewrites legacy case-study URLs in application source.
The supplied small avatar is used wherever the input references the old hero
photo in navigation.

The security assessment's existing explanation of the 445 / 427 / 620 counts
is preserved, including its explicit statement that the difference of 18 has
not been fully reconciled. Do not replace that uncertainty with an assumed
relationship. The generated footer distinguishes scan execution from cleared
findings.

## Skill wording

`python3 scripts/apply-content-fixes.py` applies the exact Azure and Kubernetes
wording changes, skips applied replacements, and exits nonzero for missing
matches. Lambda and official employment titles remain unchanged.

## Verification

```sh
npm run lint
npm run build
npx tsc --noEmit
node --test tests/production-metadata.test.mjs
```

After starting the production server (`npm run start`), verify all six clean
routes return 200, old HTML URLs return 308, and unknown slugs return 404.
Review desktop/mobile layouts and both themes before publishing.
