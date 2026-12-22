# Medical source register

This register tracks candidate materials for NaariSakhi's women's health knowledge base. `sources.json` is the version-controlled metadata catalog. It is not the corpus: listing a URL does not mean its content has been downloaded, extracted, reviewed, or made available to the chatbot.

## Fields

Every record contains these fields:

| Field | Meaning |
| --- | --- |
| `source_id` | Permanent project identifier for this source record, in `SRC###` form. |
| `title` | Resource title as supplied or shown by its publisher. |
| `publisher` | Organization credited as publisher or responsible source. |
| `url` | Canonical source location; use HTTP or HTTPS. |
| `topics` | Zero or more supported canonical topic IDs. An empty list means mapping is not established. |
| `region` | Geographic scope supported by the source: `global`, `india`, `us`, or `uk`. Do not infer a country scope from language alone. |
| `content_type` | Descriptive type, such as `fact_sheet`, `patient_materials_index`, or `guideline_pdf`. |
| `publication_date` | Publisher-stated publication date (`YYYY-MM-DD` or `YYYY-MM` when only month precision is given); `null` if not found. |
| `last_updated` | Publisher-stated update/review date, with the same precision rules; `null` if not found or conflicting. |
| `date_accessed` | Date the publisher resource was checked, in `YYYY-MM-DD`. |
| `complete_content_accessible` | `true` if the complete resource was accessible, `false` if not, or `null` if completeness could not be established. |
| `intended_audience` | Verified or explicitly unverified description of the material's audience. |
| `review_date` | Date the project completed its source review, in `YYYY-MM-DD`; `null` until reviewed. |
| `approval_status` | One of `pending_review`, `approved`, `rejected`, or `needs_update`. |
| `approved_by` | Reviewer/approver identity recorded by the project; `null` unless approval is documented. |
| `notes` | Concise review context, limitations, or reason for an empty topic mapping. |

## Canonical topics

- `cycle_tracking` — recording or understanding menstrual cycle timing and patterns.
- `reproductive_health_visit` — preparing for or understanding a reproductive-health care visit.
- `first_prenatal_visit` — preparing for or understanding an initial prenatal care visit.
- `perimenopause_changes` — changes and experiences associated with perimenopause.
- `pcos_overview` — general educational information about polycystic ovary syndrome.
- `cycle_wellness` — general menstrual-cycle health and wellbeing education.

Assign a topic only when the source content supports it. A broad landing page or an inaccessible document may remain unmapped until a reviewer checks its relevant content. Do not interpret an empty topic list as approval.

## Approval workflow

1. Add a candidate with a new stable ID and `approval_status: "pending_review"`. Leave `review_date` and `approved_by` as `null` until those facts exist.
2. A reviewer checks the actual source, publisher, scope, date/currentness where available, topic fit, patient suitability, and any applicable reuse or attribution terms. Record only observed information; do not guess missing dates or metadata.
3. Record the review date and reviewer, then change status to `approved`, `rejected`, or `needs_update` as appropriate. Approval requires an explicit review decision; inclusion in this file is not approval.
4. When a source changes materially or becomes outdated, set `needs_update` and review it again. Preserve a useful audit trail in version control and notes.
5. Only after approval may content be considered for a later ingestion task. This task does not download, process, or index any content.

`pending_review` sources must not be used by RAG. Their medical accuracy, suitability, topic mapping, and freshness have not been confirmed by the project. The backend's approved runtime catalog remains separate; do not populate it from this candidate register without a distinct reviewed ingestion change.

## Adding and updating sources

- Use an official or otherwise reviewable publisher URL and record the publisher's stated identity.
- Add one record per distinct resource. A collection/index page is not interchangeable with the individual materials it links to; register and review those separately when appropriate.
- Keep all required fields present. Use `null` for unknown review metadata, `[]` for topics not yet established, and a brief factual note to explain the gap.
- Distinguish publisher publication/update dates from the project's `review_date` and `date_accessed`. Use `null` when dates conflict or are not visible; do not use search-crawl dates as publication dates.
- Use only the six canonical topic IDs above and the supported region values. Do not assign a geographical scope without evidence.
- Keep `sources.json` valid UTF-8 JSON and run `python backend/knowledge_base/source_register/validate_sources.py` from the repository root after edits.

## Stable IDs

IDs are permanent references: never renumber, recycle, or derive them from a mutable title or URL. Assign the next unused `SRC###` value when adding a source. If a resource URL changes, update the existing record only when it remains the same resource; create a new ID for a materially different resource and retain the old record's status/history as appropriate.
