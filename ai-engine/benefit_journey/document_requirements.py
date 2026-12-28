
"""
GRAMSETU AI - BENEFIT JOURNEY
Document Requirements Module

Purpose:
Normalize required document information received from RAG.
No scheme-specific facts are hardcoded.
"""


def get_document_requirements(scheme_context):
    """
    Expected input:
        {
            "scheme_id": "SCHEME_ID",
            "scheme_name": "Scheme Name",
            "documents": [
                {
                    "name": "Document name",
                    "description": "Optional description",
                    "mandatory": True,
                    "source": "Source reference"
                }
            ],
            "source": []
        }

    Returns a consistent response dictionary.
    """

    if not isinstance(scheme_context, dict):
        return {
            "success": False,
            "available": False,
            "documents": [],
            "error": "scheme_context must be a dictionary"
        }

    raw_documents = scheme_context.get("documents", [])

    if not isinstance(raw_documents, list):
        return {
            "success": False,
            "available": False,
            "documents": [],
            "error": "documents must be a list"
        }

    normalized_documents = []
    scheme_sources = scheme_context.get("source", [])

    if not isinstance(scheme_sources, list):
        scheme_sources = []

    for index, document in enumerate(raw_documents, start=1):

        if isinstance(document, str):
            name = document.strip()

            if not name:
                continue

            normalized_documents.append({
                "document_id": f"DOC_{index}",
                "name": name,
                "description": None,
                "mandatory": None,
                "source": scheme_sources,
                "status": "not_started"
            })

        elif isinstance(document, dict):
            name = document.get("name")

            if not isinstance(name, str) or not name.strip():
                continue

            document_sources = document.get("source", scheme_sources)

            if not isinstance(document_sources, list):
                document_sources = scheme_sources

            normalized_documents.append({
                "document_id": str(
                    document.get("document_id", f"DOC_{index}")
                ),
                "name": name.strip(),
                "description": document.get("description"),
                "mandatory": document.get("mandatory"),
                "source": document_sources,
                "status": "not_started"
            })

    return {
        "success": True,
        "available": bool(normalized_documents),
        "scheme_id": scheme_context.get("scheme_id"),
        "scheme_name": scheme_context.get("scheme_name"),
        "total_documents": len(normalized_documents),
        "documents": normalized_documents,
        "message": (
            "Document requirements retrieved successfully."
            if normalized_documents
            else "Document information is not available yet."
        )
    }


# Backward-compatible public function name
def get_required_documents(scheme_context):
    return get_document_requirements(scheme_context)


if __name__ == "__main__":

    sample_context = {
        "scheme_id": "SAMPLE_001",
        "scheme_name": "Sample Scheme",
        "documents": [
            {
                "name": "Identity proof",
                "description": "Example only",
                "mandatory": None
            },
            "Address proof"
        ],
        "source": []
    }

    result = get_document_requirements(sample_context)

    print("\nBENEFIT JOURNEY - DOCUMENT REQUIREMENTS TEST")
    print(result)
