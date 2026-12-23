# Develop Your Business

## Using a verified edition

Choose the latest published stable release on GitHub or request a specific revision. A branch or unpublished commit is a candidate. Check the tag and release status before describing any copy as stable. Download the source ZIP, extract it and open [the guide](README.md). The full [website prompt](prompts/website.md) also works offline.

### Changes since the third preview

Pilot capacity and spending permission. Both prompts now use stable release discovery, honour explicit revisions, check input counts and reconcile claims across outputs. The worked check in the guide is fictional.

### Limits

Use this edition to prepare a working document. The examples are fictional and the material does not establish professional approval, suitability for a particular business or comparable performance across AI providers.

## Verify a copy

1. Check the source and exact revision before using the repository with an assistant. The two prompt digests and required file checksums are in [the verification manifest](validation/website.json).
2. From the extracted root, run `python -m unittest discover -s tests -v` with Python 3.12. Inspect missing dependencies or skipped tests. The tests cover selected examples and file consistency.
3. Check the decision against your dated evidence. Recalculate any workbook after edits and inspect all pages before sharing. Obtain appropriate professional review for material decisions.

Install Python Markdown 3.7 to rebuild the offline reader. Run `python publication/build.py reader.html` from the repository root.

Keep sensitive information outside the repository. For terms of reuse see [licences](LICENSE.md) and [attribution](NOTICE.md).

## Maintainer release procedure

Check the current main commit, available tags, licence notices, examples, reader where provided, test logs, visitor acceptance and compatibility with the approved website import before authorising publication. Keep review records private. The workflow verifies changes without publishing on ordinary pushes and pull requests. To publish v0.1.0 from main after acceptance, run the workflow on main with the exact approved commit in the release_sha field. An authorised single-parent push to main with the exact message “Publish eqwitty-develop-your-business v0.1.0 after validation” also requests publication. A tag conflict stops the workflow. Inspect any partial release before retrying. Never move a tag or overwrite an earlier release.

Confirm the stable endpoint, tag target, downloads and hashes against the approved commit after publication. A green test job alone does not establish user acceptance.
