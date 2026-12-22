# Source review report

> **Superseded:** This was the preliminary Task 3 report. Use [final_source_review.md](final_source_review.md) for the later verification of all ten sources and the current recommendations.

**Reviewed:** 2026-12-21  
**Scope:** Public publisher pages and metadata visible at their original URLs. No source files were added to the corpus, and no passages, embeddings, or retrieval changes were made. `pending_review` is retained in `sources.json` for every candidate; the recommendations below are editorial findings, not approval decisions.

## Findings by source

### SRC001 — Menstrual health

| Field | Details |
| --- | --- |
| Title / publisher | **Menstrual health** — World Health Organization (WHO). |
| URL / topics / region | [Official WHO fact sheet](https://www.who.int/news-room/fact-sheets/detail/menstrual-health) · `cycle_wellness` · Global. `cycle_tracking` is not assigned: the page explains the cycle and menstrual health but does not give a clear tracking method. |
| Content type / dates | Fact sheet. Published 2026-06-18. Separate last-updated date not shown. Accessed 2026-12-21. |
| Complete content / audience | Yes, the page is readable. General public and health-sector stakeholders; not individualized clinical advice. |
| Review findings | Credible international health authority; current and broad. Gives a global overview of cycle biology, menstrual experiences, wellbeing, and reasons to seek care. Useful background for the wellness topic, but not a cycle-tracking how-to. |
| Strengths | Recent WHO publication, clear overview, explicitly global scope, and attention to varied experiences and care access. |
| Limitations | Does not replace patient guidance on tracking dates or symptoms. Some claims and care-seeking thresholds still need clinical editorial review. |
| Recommendation | **Pending review.** Do not approve automatically. |

### SRC002 — Reproductive Health

| Field | Details |
| --- | --- |
| Title / publisher | **Reproductive Health** — Office on Women's Health (OWH), U.S. Department of Health and Human Services. |
| URL / topics / region | [Official OWH page](https://womenshealth.gov/patient-materials/health-topic/reproductive-health) · No topic assigned to the index page · United States. |
| Content type / dates | Patient-materials index. Page update date could not be established consistently: publisher page copies showed different dates. Accessed 2026-12-21. |
| Complete content / audience | The index page is readable; it links to, but does not contain, the full health content of its listed PDF fact sheets. Public-facing navigation page. |
| Review findings | The page lists separate menstrual-cycle, menopause, and PCOS handouts. Its authority is strong, but the index itself does not supply enough content to answer those questions. No specific visit-preparation or first-prenatal-visit guidance is present on this index. |
| Strengths | Official U.S. HHS patient-material collection and clear links to discrete materials. |
| Limitations | Not a medical source for RAG ingestion by itself. The linked PDFs need separate source records and independent review. Page-date metadata was inconsistent. |
| Recommendation | **Reject as a standalone RAG source; retain as a discovery link.** Keep register status `pending_review` until an explicit project decision. |

### SRC003 — Polycystic ovary syndrome

| Field | Details |
| --- | --- |
| Title / publisher | **Polycystic ovary syndrome** — World Health Organization. |
| URL / topics / region | [Official WHO fact sheet](https://www.who.int/news-room/fact-sheets/detail/polycystic-ovary-syndrome/) · `pcos_overview` · Global. |
| Content type / dates | Fact sheet. Published 2026-01-22. Separate last-updated date not shown. Accessed 2026-12-21. |
| Complete content / audience | Yes, the page is readable. General public and health-sector stakeholders; includes diagnosis and treatment material. |
| Review findings | Strong institutional authority and current publication date. It covers symptoms, diagnosis, health risks, and management. Useful for a general overview, but some sections approach clinical decision-making. |
| Strengths | Global framing, substantial PCOS coverage, and discussion of varied symptoms and long-term health. |
| Limitations | Needs qualified review and careful chatbot boundaries around diagnosis, fertility, medicines, and individualized treatment. |
| Recommendation | **Pending review.** |

### SRC004 — Polycystic Ovary Syndrome

| Field | Details |
| --- | --- |
| Title / publisher | **Polycystic Ovary Syndrome** — MedlinePlus, U.S. National Library of Medicine. |
| URL / topics / region | [Official MedlinePlus page](https://medlineplus.gov/polycysticovarysyndrome.html) · `pcos_overview` · United States. |
| Content type / dates | Patient health-topic page. Last updated 2026-09-22; no separate publication date shown. Accessed 2026-12-21. |
| Complete content / audience | Yes, the page is readable. Patient and general-public resource with linked NIH and government material. |
| Review findings | Plain-language coverage of symptoms, testing, and treatment makes it useful for patient education. Publisher authority is high. The page includes medicines and treatment choices that must not be turned into personal advice. |
| Strengths | Patient-friendly structure, current update date, and useful explanation of symptoms and provider evaluation. |
| Limitations | U.S. context for some linked care information; clinical treatment details need review and safe framing. It is not India-specific. |
| Recommendation | **Pending review.** |

### SRC005 — Menopause

| Field | Details |
| --- | --- |
| Title / publisher | **Menopause** — World Health Organization. |
| URL / topics / region | [Official WHO fact sheet](https://www.who.int/news-room/fact-sheets/detail/menopause/) · `perimenopause_changes` · Global. |
| Content type / dates | Fact sheet. Published 2024-10-16. Separate last-updated date not shown. Accessed 2026-12-21. |
| Complete content / audience | Yes, the page is readable. General public and health-sector stakeholders. |
| Review findings | Directly explains the transition into menopause, symptoms, and health-service context. It has global applicability and clear scope. |
| Strengths | WHO authority, global view, and explicit coverage of perimenopause. |
| Limitations | It is the only directly relevant menopause/perimenopause source in the current candidate list. No India-specific patient service detail; clinical management sections need review. |
| Recommendation | **Pending review.** Consider a second patient-facing source before treating the topic as adequately covered. |

### SRC006 — Fact sheets

| Field | Details |
| --- | --- |
| Title / publisher | **Fact sheets** — Office on Women's Health, U.S. Department of Health and Human Services. |
| URL / topics / region | [Official OWH index](https://womenshealth.gov/patient-materials/resource/fact-sheets) · No topic assigned to the index page · United States. |
| Content type / dates | Patient-materials index. Page last updated 2025-11-05. Accessed 2026-12-21. |
| Complete content / audience | The index page is readable; it links to individual materials rather than containing their full health guidance. Public-facing navigation page. |
| Review findings | Lists separate menstrual-cycle, menopause, and PCOS fact sheets among many other topics. It has value for finding candidate patient materials, not as a stand-alone knowledge source. |
| Strengths | Official publisher and identifiable patient handouts. The page describes reuse terms and requests citation. |
| Limitations | Broad index, not topic-specific advice. Each linked handout needs its own record and review. |
| Recommendation | **Reject as a standalone RAG source; retain as a discovery link.** Keep register status `pending_review` until an explicit project decision. |

### SRC007 — SUMAN Guideline 2020 Web Version

| Field | Details |
| --- | --- |
| Title / publisher | Title and publisher remain as supplied in the register: **SUMAN Guideline 2020 Web Version** — National Health Mission, India. Not independently confirmed from the document during this review. |
| URL / topics / region | [Supplied NHM PDF URL](https://nhm.gov.in/New_Updates_2018/NHM_Components/RMNCHA/MH/Guidelines/SUMAN%20Guideline%202020%20Web%20Version.pdf) · No topic assigned pending inspection · India. |
| Content type / dates | Candidate guideline PDF. Publication and update dates not verified. Accessed 2026-12-21. |
| Complete content / audience | Could not be established: the publisher-page viewer returned an access error for this URL. Intended audience is therefore unverified. |
| Review findings | The NHM-hosted URL is a relevant candidate, but the actual document could not be checked for exact title, publisher details, content, completeness, audience, or date. |
| Strengths | Potentially relevant Indian maternal-health programme source, based only on the supplied resource label and URL. |
| Limitations | Source contents and suitability are unverified. Do not map topics based on the filename or assumed programme scope. |
| Recommendation | **Pending review.** Recheck the official URL or obtain an official accessible copy before evaluation. |

### SRC008 — RMNCH+A Strategy

| Field | Details |
| --- | --- |
| Title / publisher | **A Strategic Approach to Reproductive, Maternal, Newborn, Child and Adolescent Health (RMNCH+A) in India** — Ministry of Health & Family Welfare, Government of India; hosted by NHM. |
| URL / topics / region | [Official NHM-hosted PDF](https://nhm.gov.in/images/pdf/RMNCH%2BA/RMNCH%2BA_Strategy.pdf) · No patient-facing topic assigned · India. |
| Content type / dates | Government strategy document. Cover states January 2013. Separate update date not shown. Accessed 2026-12-21. |
| Complete content / audience | The publisher-hosted PDF is accessible. The document is a national health-system strategy for planners, programme managers, and service providers. |
| Review findings | It discusses antenatal service delivery and early registration in a system-planning context. Its age and professional/policy audience make it a poor stand-alone answer source for a patient's first visit. |
| Strengths | Official Indian policy context and relevant descriptions of maternal-health service organization. |
| Limitations | Published in 2013; not a patient preparation guide; current programme details may have changed. Needs current patient-facing sources alongside any use. |
| Recommendation | **Needs update for this chatbot use case.** Keep register status `pending_review`; this recommendation is not approval. |

### SRC009 — Women's health

| Field | Details |
| --- | --- |
| Title / publisher | **Women's health** — World Health Organization. |
| URL / topics / region | [Official WHO topic page](https://www.who.int/health-topics/women-s-health/) · No topic assigned to the broad overview · Global. |
| Content type / dates | Broad health-topic overview/navigation page. Publication and last-updated dates not found. Accessed 2026-12-21. |
| Complete content / audience | The page is readable. General public and health-sector stakeholders; links to topic pages and other WHO materials. |
| Review findings | High-authority global portal, but too broad to establish clear, bounded support for any one of the six chatbot topics. |
| Strengths | Useful discovery route to WHO health resources and global context. |
| Limitations | No specific source passage or patient education scope for the six canonical questions; no clear page date. |
| Recommendation | **Reject as a standalone RAG source; retain as a discovery link.** Keep register status `pending_review` until an explicit project decision. |

### SRC010 — Nationwide data on menstrual health related issues

| Field | Details |
| --- | --- |
| Title / publisher | **Nationwide data on menstrual health related issues** — Ministry of Health and Family Welfare, Department of Health and Family Welfare, Government of India; Lok Sabha Unstarred Question 5522. |
| URL / topics / region | [Official Lok Sabha PDF](https://sansad.in/getFile/loksabhaquestions/annex/184/AU5522_UnNwjT.pdf?source=pqals) · No patient-education topic assigned · India. |
| Content type / dates | One-page parliamentary question and answer. Answer date 2025-04-04. Accessed 2026-12-21. |
| Complete content / audience | Yes, the one-page PDF is accessible. Parliamentary/public-information audience. |
| Review findings | Provides government information in response to a question about nationwide menstrual-health-related data. It is not practical health education or clinical guidance. |
| Strengths | Primary Indian government source for its stated parliamentary response and date. |
| Limitations | Not a suitable answer source for cycle tracking, symptoms, or personal health decisions. Narrow policy/data scope. |
| Recommendation | **Reject as a patient-health RAG source; retain only if the product later supports a clearly scoped India health-policy topic.** Keep register status `pending_review` until an explicit project decision. |

## Coverage assessment

| Topic | Current candidate coverage | Finding |
| --- | --- | --- |
| `cycle_tracking` | No direct, verified how-to source. WHO SRC001 covers cycle and menstrual health but not a clear tracking method; OWH SRC002/SRC006 are indexes. | **Insufficient.** |
| `reproductive_health_visit` | No direct appointment-preparation source. | **Insufficient.** |
| `first_prenatal_visit` | SRC008 gives historical Indian health-system strategy context, not patient visit preparation. SRC007 is inaccessible/unverified. | **Insufficient; no verified patient-friendly India source in the current set.** |
| `perimenopause_changes` | WHO SRC005 directly covers perimenopause; OWH index entries are not themselves content. | **Partial: one direct source, no Indian patient resource.** |
| `pcos_overview` | WHO SRC003 and MedlinePlus SRC004 are direct, accessible sources. | **Best-covered topic; still requires clinical review and patient-safe boundaries.** |
| `cycle_wellness` | WHO SRC001 covers menstrual wellbeing and experiences, but practical sleep/energy guidance is thin. | **Partial.** |

The current collection is internationally weighted. The India candidates are either unverified/inaccessible (SRC007), a dated policy strategy (SRC008), or a parliamentary data response (SRC010), rather than a verified current patient guide. No candidate has been approved. No source was identified as conclusively outdated in its clinical content; SRC008 is historical and not fit as a current patient guide, while SRC007's currency cannot be assessed.

## Recommendation counts

- Recommended for approval now: **0**.
- Recommended for update/replacement before chatbot use: **1** (SRC008).
- Recommended to reject as standalone patient-health RAG material: **4** (SRC002, SRC006, SRC009, SRC010).
- Pending further review: **5** (SRC001, SRC003, SRC004, SRC005, SRC007).

These are report recommendations only. All ten `approval_status` values in `sources.json` remain `pending_review`, as required.

## Verification limits

- SRC007 could not be opened through the original publisher URL in the available page viewer; its title, exact contents, completeness, audience, and dates remain unverified.
- The update date for SRC002 was inconsistent across the publisher page representations available during review, so it is left unknown in the register.
- Dates not visibly stated by the publisher are recorded as `null`; no date has been inferred from crawl age or filenames.
- The web inspection tool exposed parsed text for the SRC008 83-page strategy PDF and the SRC010 one-page parliamentary PDF while source metadata was being checked. No local copies were saved and no content was imported into the repository, but this viewer-side parsing crossed the task's no-document-processing boundary. No passages or embeddings were created.
