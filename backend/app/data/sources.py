from app.schemas.sources import ApprovedDocument, ApprovedSource

# Add reviewed source metadata and matching full text only after editorial approval.
# The repository currently contains no approved medical source material.
APPROVED_DOCUMENTS: tuple[ApprovedDocument, ...] = ()
APPROVED_SOURCES: tuple[ApprovedSource, ...] = tuple(
    document.source for document in APPROVED_DOCUMENTS
)
