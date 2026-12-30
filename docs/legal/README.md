# Legal documents

`dpa-<version>.<language>.md` is the data processing agreement (DPA) that
business owners accept in the cabinet (Settings → Data protection). The API
serves it at `GET /v1/legal/dpa/<version>?language=<tag>` (requested language,
then its base language, then English) and links it from
`GET /v1/businesses/{id}/dpa` as `document_url`. The version in force is
`DPA_DOCUMENT_VERSION` (default `2026-12-14`); a version without a text cannot be
accepted.

The English texts are the legally binding ones. An Italian translation draft
of the DPA (not served, not accepted, marked needs_review) waits in `drafts/`
for a native-Italian lawyer, with the steps to publish it.

## Courtesy translations

The site and the cabinet speak English, Spanish, Russian, French and Italian
(`CABINET_LANGUAGES`). A legal text may have a translation beside its English
file: `<doc>-<date>.<language>.md` with the same date as the English version
it translates (`privacy-2026-10-05.es.md` translates
`privacy-2026-10-05.en.md`; for the DPA, `dpa-<version>.<language>.md`).

- The API serves the translation of the version in force when one exists
  (`?language=` or Accept-Language, then the base language, then English);
  without one, the English text, and the page says it is shown in English.
- A translation is a courtesy translation. Every translated page
  (`/es/privacy`, `/ru/dpa`, …), the sign-in page's dialog and the cabinet's
  DPA reader show at the top, in the reader's language, that the English
  version is the legally binding one and prevails in case of any difference,
  with a link (or a switch) to the English text
  (`legalPages.document.translation` in the dictionaries,
  `web/src/components/legal/CourtesyTranslationNotice.tsx`). English pages
  show no notice.
- The DPA an owner accepts is the English text of its version: the
  acceptance records the version, never the language read.
- **A new English version needs new translation files.** A translation
  belongs to one dated version: when the English text gets a new date, the
  old translations stay with the old version and the new version reads in
  English until a translation with the new date is added. Never edit or
  rename a published translation; add the new file and record it with
  `scripts.publish_legal_texts` like any other published file.
- A translation keeps the English text's structure: the same sections, the
  same square-bracket fields while they exist, and for the DPA the generated
  sub-processor and security-measure blocks between the same markers.

**Completed texts.** From 2026-12-14 the terms, privacy policy, cookie
statement and DPA in force name the operator, the governing law and every
period, and have no field in square brackets (the earlier versions stay
as they were). They were written from templates and are not legal advice:
the operator should still have them reviewed by a lawyer for its own
jurisdiction and its clients' countries, and keep every published
translation in line with the English text. A changed text is a new version: add new files
with a new date and set
`DPA_DOCUMENT_VERSION`, so owners accept it again. The texts are built into the
image and `docs/**` changes do not trigger a build on Render, so set the new
value together with a rebuild from the commit that holds the files ("Save,
rebuild, and deploy", or Manual Deploy → "Deploy latest commit"; "Save and
deploy" reuses the old build). In production the API refuses to start when the
configured version has no text in its build.

## Versions, the published record and the release check

A text owners accepted or read is never edited in place. `docs/legal/published.json`
records a fingerprint (SHA-256) of every published file; `tests/legal` fails when
a recorded file changes or disappears, and when a new file is not recorded yet.
The fingerprint leaves out the generated sub-processor table (section 8 is
served live and changes with notice, not with a new version). To change a text:

1. Copy it to a file with a new date (every published language) and edit the
   copy;
   for the DPA also add a short "Changes from version …" note under the title
   and set `DPA_DOCUMENT_VERSION` (the default in
   `compliance_settings_section.py` for the next release).
2. Run `uv run python -m scripts.render_subprocessor_table`, then
   `uv run python -m scripts.publish_legal_texts` to record the new files
   (`--check` only compares).

Owners who accepted an earlier DPA version see a banner in the cabinet asking
them to accept the new one within 30 days of its date (`GET
/v1/businesses/{id}/dpa` gives `needs_reacceptance` and `acceptance_due_on`);
the assistant keeps answering meanwhile, but the go-live and publish gates
hold until an owner accepts. The business keeps the accepted version as
`dpa_version_accepted`.

`uv run python -m scripts.check_legal_texts` counts the fields in square
brackets of the texts in force (the DPA of `DPA_DOCUMENT_VERSION`, the latest
terms, privacy policy and cookie statement). CI runs it on every push: while
the repository variable `LEGAL_TEXTS_FINAL` is unset or `false` it only prints
the counts; set it to `true` once the lawyer-reviewed texts are complete, and
any field left fails the build.

## Security measures (DPA section 9)

From version 2026-10-06 on, section 9 is generated from the security measure
registry (`app/registries/legal/security_measures_*.py`) between the
`<!-- security-measures:start … -->` and `<!-- security-measures:end -->`
markers. Each measure names the code that implements it (`implemented_by`; a
test fails when a path does not exist) and the version it is first listed in
(`listed_from`, and `listed_until` when it is dropped). Unlike the
sub-processor table, the list is part of the accepted text: a version keeps
the measures of its date, and a new measure appears in the next dated
version. `scripts.render_subprocessor_table` writes both generated parts.

## Sub-processors (DPA section 8)

The section 8 table in every `dpa-*.md` is generated from the sub-processor
registry in `app/registries/legal/` (`SubprocessorRegistry`), between the
`<!-- subprocessors:start … -->` and `<!-- subprocessors:end -->` markers. The
API serves each DPA with the table rendered from the registry, and
`GET /v1/legal/subprocessors?language=` lists the same entries plus the changes
still ahead. To change the list:

1. Add or edit the entry in `subprocessor_entries_*.py` (name, purpose,
   personal data and location, in English and in the registry's other
   languages; the `app/clients/` modules it covers). A removal sets `removed_on` and
   `removal_announced_on`; an addition after the original list sets
   `added_on` and `addition_announced_on`. The registry refuses a change
   announced less than 30 days ahead.
2. Run `uv run python -m scripts.render_subprocessor_table` to rewrite the
   tables in the files (`--check` only compares; the tests run it too).
3. The worker job `send_subprocessor_notices` writes to the owners of every
   business once the notice window opens (30 days before the change), records
   each notice and adds an audit entry (`subprocessor_notice`).

Every module in `app/clients/` must be named by an entry or listed in
`CLIENT_MODULES_WITHOUT_SUBPROCESSOR` with a reason; a test fails otherwise.

## Terms, privacy policy, cookie statement

`terms-<date>.<language>.md`, `privacy-<date>.<language>.md` and
`cookies-<date>.<language>.md` (English, and the courtesy translations
above) are served at
`GET /v1/legal/{terms|privacy|cookies}?language=<tag>[&version=<date>]`. The
version in force is the file with the latest date that is not after today
(UTC); a file with a later date is announced as `upcoming_version` and takes
effect on its date, so a new version needs no setting. The cabinet's code
step says "By continuing, you accept…" with links to the terms and the privacy
policy in force, and sign-in stores that version as the user's
`accepted_terms_version` (never lowered). The cookie statement lists the
technical cookies and `aw_attr`, which is set only after consent on the
public site's banner (`aw_consent`, `web/src/server/consentCookie.ts`); a new
cookie that needs consent must also be added to the banner's text, and
`CONSENT_VERSION` raised so the banner asks again.

The same rule applies as for the DPA: the versions before 2026-12-14 are
templates with fields in square brackets, listed in the launch blocker of
[`docs/LAUNCH.md`](../LAUNCH.md); the versions of 2026-12-14 have none.
