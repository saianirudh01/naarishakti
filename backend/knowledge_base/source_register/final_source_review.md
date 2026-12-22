# Final review of existing source candidates

**Review date:** 2026-12-21  
**Scope:** Re-examination of all ten registered candidates against their publisher pages, official page listings, and visible metadata. The review is a recommendation only. Every source remains `pending_review` in `sources.json` for the project's final decision.

## Executive summary

Four sources are recommended for the approval shortlist: WHO menstrual health for general menstrual wellbeing, WHO PCOS, MedlinePlus PCOS, and WHO menopause. These are accessible patient/general-public resources from authoritative publishers, with scope limitations noted below. No source is approved in the register.

Three candidates should be replaced before RAG use: the two Office on Women's Health (OWH) indexes (SRC002 and SRC006) should be replaced by separately registered patient handouts; the 2013 RMNCH+A strategy (SRC008) should be replaced by current patient-facing prenatal material. SRC009 and SRC010 are rejected as standalone patient-health RAG sources because they are broad navigation/policy resources. SRC007 remains pending because the official listing confirms a SUMAN guideline exists, but the exact PDF and full content were not verifiable through the available viewer.

**Recommendation totals:** 4 approve; 2 reject; 3 replace; 1 pending. These categories are in this report only. All ten JSON approval statuses remain `pending_review`.

## Method

- Checked the source URLs and the visible content/metadata on official WHO, OWH, MedlinePlus, NHM, and Parliament of India publisher pages.
- Used the actual resource scope and audience, not publisher reputation alone, to decide whether a candidate directly supports a patient chatbot topic.
- Did not directly open or save any PDF in this review. Search responses nevertheless surfaced parsed text from publisher-hosted PDF pages for SRC007 and SRC010; that text was used only to identify document type/audience and the parliamentary title/date. No local PDF or extracted content was added to the repository. The earlier viewer-side parsing incident for SRC008 and SRC010 remains documented in `source_review_report.md`.
- Recorded publisher publication/update dates only when the publisher presented a date. `date_accessed` is 2026-12-21 for all records. The date a project reviewer might approve a source remains `review_date: null`.

## Detailed findings

### SRC001 — Menstrual health

- **Publisher / URL:** World Health Organization; [official fact sheet](https://www.who.int/news-room/fact-sheets/detail/menstrual-health).
- **Type / region / dates:** WHO fact sheet; global; published 2026-06-18; no separate update date shown; accessed 2026-12-21.
- **Verified title / audience / access:** Title is “Menstrual health.” The page is accessible and addresses the general public and health-sector stakeholders.
- **Topic fit:** `cycle_wellness`. It covers menstrual health, cycle biology, symptoms, and wellbeing. It does not offer a direct method to record cycle dates, so `cycle_tracking` is not assigned.
- **Assessment:** Credible, recent, globally framed, and useful for general education. It is not individualized clinical advice and leaves practical tracking/how-to detail uncovered.
- **Recommendation:** **Approve** for general `cycle_wellness` education after the project's normal clinical/editorial sign-off. Do not use it as the sole answer source for cycle-tracking instructions.

### SRC002 — Reproductive Health

- **Publisher / URL:** Office on Women's Health, U.S. Department of Health and Human Services; [official page](https://womenshealth.gov/patient-materials/health-topic/reproductive-health).
- **Type / region / dates:** Patient-materials index; United States; accessed 2026-12-21. No reliable last-updated value established.
- **Verified title / audience / access:** “Reproductive Health.” The index is accessible and lists links to separate patient handouts for menstrual cycle, menopause, and PCOS.
- **Topic fit:** No topic assigned to the index itself. The linked fact sheets are distinct resources and have not been reviewed as part of this record.
- **Assessment:** The publisher is authoritative and the page is a useful discovery route, but it is not itself substantive medical guidance for the chatbot.
- **Recommendation:** **Replace** as a RAG source with separately registered and reviewed handouts. Retain this URL as a discovery/reference page if useful.
- **Date issue:** A current publisher-page representation displays “Page last updated: December 1, 2026,” while a direct page representation available to the review displayed November 5, 2025. As those original-page representations conflict, `last_updated` remains `null` rather than choosing one.

### SRC003 — Polycystic ovary syndrome

- **Publisher / URL:** World Health Organization; [official fact sheet](https://www.who.int/news-room/fact-sheets/detail/polycystic-ovary-syndrome/).
- **Type / region / dates:** WHO fact sheet; global; published 2026-01-22; no separate update date shown; accessed 2026-12-21.
- **Verified title / audience / access:** “Polycystic ovary syndrome.” The page is accessible and includes general-public information as well as diagnosis and treatment sections.
- **Topic fit:** `pcos_overview`.
- **Assessment:** Strong authority, current publication date, and direct topic relevance. Its diagnosis, fertility, and treatment content needs careful safe-answer boundaries.
- **Recommendation:** **Approve** for general PCOS education, with no individualized diagnosis or treatment instructions.

### SRC004 — Polycystic Ovary Syndrome

- **Publisher / URL:** MedlinePlus, U.S. National Library of Medicine; [official topic page](https://medlineplus.gov/polycysticovarysyndrome.html).
- **Type / region / dates:** Patient health-topic page; United States; last updated 2026-09-22; accessed 2026-12-21; no separate publication date shown.
- **Verified title / audience / access:** “Polycystic Ovary Syndrome.” The page is accessible and is written for patients/general readers, with linked NIH and government material.
- **Topic fit:** `pcos_overview`.
- **Assessment:** Clear patient-oriented organization and direct coverage of symptoms, evaluation, and treatment. Medicine and treatment content requires clinician-directed framing; some service context is U.S.-specific.
- **Recommendation:** **Approve** for general PCOS education after editorial sign-off and safety review.

### SRC005 — Menopause

- **Publisher / URL:** World Health Organization; [official fact sheet](https://www.who.int/news-room/fact-sheets/detail/menopause/).
- **Type / region / dates:** WHO fact sheet; global; published 2024-10-16; no separate update date shown; accessed 2026-12-21.
- **Verified title / audience / access:** “Menopause.” The page is accessible and includes public information on the menopausal transition, perimenopause, symptoms, and care.
- **Topic fit:** `perimenopause_changes`.
- **Assessment:** Direct and globally relevant, but it is the only direct menopause source among the ten candidates. No Indian patient-service detail is provided.
- **Recommendation:** **Approve** for general perimenopause education. Treat topic coverage as single-source and add a second patient resource before relying on it broadly.

### SRC006 — Fact sheets

- **Publisher / URL:** Office on Women's Health, U.S. Department of Health and Human Services; [official index](https://womenshealth.gov/patient-materials/resource/fact-sheets).
- **Type / region / dates:** Patient-materials index; United States; accessed 2026-12-21. No reliable last-updated value established.
- **Verified title / audience / access:** “Fact sheets.” The page is accessible and links to distinct patient materials, including menstrual-cycle, menopause, and PCOS handouts.
- **Topic fit:** No topic assigned to the index itself.
- **Assessment:** Authoritative as a catalog, but not substantive health advice for the six chatbot topics. Linked handouts need their own records and individual review.
- **Recommendation:** **Replace** as a RAG source with individual reviewed resources; retain as a discovery link if useful.
- **Date issue:** A current publisher-page representation displays September 21, 2026, while the direct page representation available to the review displayed November 5, 2025. `last_updated` remains `null` because the representations conflict.

### SRC007 — SUMAN guideline

- **Publisher / URL:** National Health Mission / Ministry of Health & Family Welfare, Government of India; [registered PDF URL](https://nhm.gov.in/New_Updates_2018/NHM_Components/RMNCHA/MH/Guidelines/SUMAN%20Guideline%202020%20Web%20Version.pdf) and [official NHM maternal-health guidelines listing](https://nhm.gov.in/New_Updates_2018/NHM_Components/RMNCHA/ADP/index1.php?lang=1&level=3&lid=377&sublinkid=839).
- **Type / region / dates:** SUMAN operational-guidelines PDF; India. NHM's official listing confirms a SUMAN document entry. No publication or update date added to the register because the full original PDF was not inspected in this review. Accessed 2026-12-21.
- **Verified title / audience / access:** The NHM listing identifies “SUMAN - Surakshit Matritva Aashwasan.” The direct viewer did not establish whether the complete file can be read through the available review tool. Official document metadata describes an operational framework for state/district stakeholders and service providers, not patient visit preparation.
- **Topic fit:** No topic assigned. It may contain Indian service/entitlement context, but direct support for the chatbot's first-prenatal-visit question cannot be established without content review.
- **Assessment:** Relevant Indian government programme source, but its audience is primarily system/service delivery. The exact deep link and full content remain unverified in this review.
- **Recommendation:** **Pending review.** Do not use until the exact file is accessible and a reviewer determines whether a clearly bounded patient-facing section is suitable.

### SRC008 — RMNCH+A Strategy

- **Publisher / URL:** Ministry of Health & Family Welfare, Government of India; NHM-hosted [official strategy PDF](https://nhm.gov.in/images/pdf/RMNCH%2BA/RMNCH%2BA_Strategy.pdf).
- **Type / region / dates:** National strategy document; India; cover date January 2013; accessed 2026-12-21.
- **Verified title / audience / access:** The cover title is “A Strategic Approach to Reproductive, Maternal, Newborn, Child and Adolescent Health (RMNCH+A) in India.” It is a policy/service-delivery strategy for health-system planners and providers, not a patient handout.
- **Topic fit:** No direct patient-facing canonical topic assigned. It may offer programme context for antenatal services, but does not directly prepare a patient for a first visit.
- **Assessment:** Credible Indian policy source, but old and mismatched to the conversational patient-education task. Official NHM maternal-health pages describe current service information separately.
- **Recommendation:** **Replace** with current, patient-facing prenatal-visit material. Retain this strategy only for historical/policy context, not as the primary RAG answer source.

### SRC009 — Women's health

- **Publisher / URL:** World Health Organization; [official topic overview](https://www.who.int/health-topics/women-s-health/).
- **Type / region / dates:** Broad topic overview/navigation page; global; publication/update date not found; accessed 2026-12-21.
- **Verified title / audience / access:** “Women's health.” The page is accessible and links to wider WHO resources.
- **Topic fit:** No direct, bounded support for one of the six chatbot topics established.
- **Assessment:** Credible global resource hub, but too broad to serve as a standalone RAG source for the defined user questions.
- **Recommendation:** **Reject** as a standalone patient-health RAG source. Keep only as a discovery route if desired.

### SRC010 — Nationwide data on menstrual health related issues

- **Publisher / URL:** Ministry of Health and Family Welfare, Government of India; [Lok Sabha answer PDF](https://sansad.in/getFile/loksabhaquestions/annex/184/AU5522_UnNwjT.pdf?source=pqals) and [official written-question list for 2025-04-04](https://sansad.in/getFile/questionslist/MyFolder/04042025.pdf?source=loksabhadocs).
- **Type / region / dates:** One-page parliamentary question and answer; India; answered 2025-04-04; accessed 2026-12-21.
- **Verified title / audience / access:** “Nationwide data on menstrual health related issues,” Lok Sabha Unstarred Question 5522. It is parliamentary/public information, not patient education.
- **Topic fit:** No canonical topic assigned. Its subject concerns government data and programmes, not practical cycle tracking, symptom care, or a patient's visit.
- **Assessment:** Primary government evidence for the response and its stated data/policy facts; unsuitable for answering personal health education questions.
- **Recommendation:** **Reject** as a patient-health RAG source. Retain only for a future, explicitly scoped public-policy feature.

## Topic coverage matrix

| Topic | Verified support in the ten candidates | Coverage finding | Geographic gap |
| --- | --- | --- | --- |
| `cycle_tracking` | None directly. SRC001 discusses menstrual health; SRC002/SRC006 are indexes. | **No adequate source.** Add a direct tracking guide. | International and Indian patient-facing material both needed. |
| `reproductive_health_visit` | None directly. | **No adequate source.** Add appointment-preparation guidance. | International and Indian patient-facing material needed. |
| `first_prenatal_visit` | SRC007 is unverified in full and service-delivery focused; SRC008 is an old national strategy. | **No adequate patient source.** | Indian patient-friendly guidance is a priority; add international patient education too. |
| `perimenopause_changes` | SRC005 (WHO). | **One adequate general source only.** | Add Indian patient education and a second international patient source. |
| `pcos_overview` | SRC003 (WHO), SRC004 (MedlinePlus). | **Sufficient initial general coverage**, subject to clinical review. | India-specific patient education still needed for the hybrid audience. |
| `cycle_wellness` | SRC001 (WHO) gives general menstrual wellbeing context. | **Partial.** It does not adequately cover cycle-related sleep/energy practical questions. | Add India-relevant and international patient sources. |

The collection is weighted toward global/U.S. sources. The two India-specific patient-health candidates are not adequate for direct chatbot use: SRC007 is not fully verifiable and appears service-delivery focused; SRC008 is a 2013 health-system strategy; SRC010 is a parliamentary response. The report's [additional source candidates](additional_source_candidates.md) include official OWH cycle/visit pages, MedlinePlus prenatal care, and NHM resources for local context. Each needs its own editorial review before approval.

## Final recommendation summary

### Recommended for approval shortlist

1. **SRC001** — general menstrual wellbeing (`cycle_wellness`), not cycle-tracking instructions.
2. **SRC003** — global PCOS overview (`pcos_overview`), with treatment/diagnosis guardrails.
3. **SRC004** — patient-oriented PCOS information (`pcos_overview`), with medicine/treatment guardrails.
4. **SRC005** — global perimenopause/menopause transition overview (`perimenopause_changes`); add corroborating sources because this is single-source coverage.

### Replace

- **SRC002 and SRC006:** Replace index records as answer sources with separately registered, reviewed patient handouts.
- **SRC008:** Replace the historical professional strategy with current patient-facing first-prenatal-visit material.

### Reject as standalone patient RAG sources

- **SRC009:** Too broad; it is a topic portal rather than focused patient guidance.
- **SRC010:** Government policy/data response, not patient health education.

### Pending

- **SRC007:** Official listing confirms a SUMAN guideline entry, but the direct source and complete content could not be established through the available viewer. Keep unmapped until source access and content suitability are independently confirmed.

## Unresolved issues

- OWH's two candidate index pages (SRC002, SRC006) show conflicting update dates across publisher representations. Both JSON `last_updated` fields are `null` pending a stable publisher-page view.
- SRC007's official NHM listing confirms the guideline entry, but the registered deep link did not load through the available viewer. Full document content, complete accessibility, and publication/update dates remain unverified. No PDF was downloaded or processed for this report.
- The web search tool surfaced extracted text from SRC007 and SRC010 PDF pages even though no direct PDF open or local download was requested. This viewer-side parsing was limited to source identification and audience/type assessment; no content was ingested, chunked, or embedded.
- The six-topic collection lacks adequate patient-facing coverage for cycle tracking, reproductive-health visits, and first prenatal visits. It also needs more coverage for cycle-related sleep/energy and for Indian patient education.
