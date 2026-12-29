"""
GramSetu - Retrieval Evaluation Dataset

Contains:
1. Sample documents for four different topics.
2. Manually labelled evaluation questions.
3. Relevant chunk IDs for retrieval evaluation.

Chunk IDs are generated using the existing text_chunker.py.
"""


# --------------------------------------------------
# 1. SAMPLE DOCUMENTS
# --------------------------------------------------

DOCUMENTS = {

    "agriculture": {

        "file_name": "agriculture.txt",

        "text": """
        Government agricultural schemes support farmers
        through financial assistance, irrigation facilities,
        crop insurance, and modern farming resources.

        Farmers can apply for government assistance through
        designated agricultural offices and official portals.
        These schemes aim to improve agricultural productivity
        and provide financial security to farming communities.
        """

    },

    "subsidies": {

        "file_name": "subsidies.txt",

        "text": """
        Agricultural subsidies provide financial support
        to farmers for seeds, fertilizers, irrigation equipment,
        and farming machinery.

        Government subsidy programmes reduce farming costs
        and help farmers adopt modern agricultural practices.
        Eligible farmers can apply according to the rules
        of the respective subsidy programme.
        """

    },

    "scholarships": {

        "file_name": "scholarships.txt",

        "text": """
        Government scholarships provide financial assistance
        to eligible students for their education.

        Scholarship programmes may support tuition fees,
        educational expenses, and other academic costs.
        Students can check eligibility requirements and
        application procedures through official portals.
        """

    },

    "python": {

        "file_name": "python.txt",

        "text": """
        Python is a high-level programming language.
        It is widely used in web development, automation,
        data science, and artificial intelligence.

        Python supports libraries and frameworks that help
        developers build applications and process data.
        """

    }

}


# --------------------------------------------------
# 2. CHUNKING CONFIGURATION
# --------------------------------------------------

CHUNK_SIZE = 150

CHUNK_OVERLAP = 30


# --------------------------------------------------
# 3. EVALUATION QUESTIONS AND GROUND TRUTH
# --------------------------------------------------

TEST_CASES = [

    {

        "question": (
            "How can farmers receive financial assistance "
            "from government agricultural schemes?"
        ),

        "relevant_ids": [

            "agriculture_1",
            "agriculture_2",
            "agriculture_3"

        ]

    },

    {

        "question": (
            "What financial benefits do agricultural "
            "subsidies provide to farmers?"
        ),

        "relevant_ids": [

            "subsidies_1",
            "subsidies_2",
            "subsidies_3"

        ]

    },

    {

        "question": (
            "How can students obtain financial support "
            "for their education?"
        ),

        "relevant_ids": [

            "scholarships_1",
            "scholarships_2",
            "scholarships_3"

        ]

    },

    {

        "question": (
            "Which programming language is used for "
            "automation and artificial intelligence?"
        ),

        "relevant_ids": [

            "python_1",
            "python_2"

        ]

    }

]


# --------------------------------------------------
# 4. DATASET VALIDATION
# --------------------------------------------------

def validate_dataset():

    """
    Validates the evaluation dataset structure.
    """

    if not DOCUMENTS:
        raise ValueError("No evaluation documents found.")

    if not TEST_CASES:
        raise ValueError("No evaluation questions found.")

    document_ids = set(DOCUMENTS.keys())

    for document_id, document in DOCUMENTS.items():

        if not isinstance(document, dict):
            raise TypeError(
                f"Invalid document structure: {document_id}"
            )

        if not isinstance(document.get("file_name"), str):
            raise ValueError(
                f"Invalid file name: {document_id}"
            )

        if not isinstance(document.get("text"), str):
            raise ValueError(
                f"Invalid document text: {document_id}"
            )

        if not document["text"].strip():
            raise ValueError(
                f"Empty document: {document_id}"
            )

    for index, test_case in enumerate(TEST_CASES):

        question = test_case.get("question")

        relevant_ids = test_case.get("relevant_ids")

        if not isinstance(question, str) or not question.strip():
            raise ValueError(
                f"Invalid question in test case {index}."
            )

        if not isinstance(relevant_ids, list) or not relevant_ids:
            raise ValueError(
                f"Invalid relevant IDs in test case {index}."
            )

        if len(relevant_ids) != len(set(relevant_ids)):
            raise ValueError(
                f"Duplicate relevant IDs in test case {index}."
            )

        for chunk_id in relevant_ids:

            document_id = chunk_id.rsplit("_", 1)[0]

            if document_id not in document_ids:
                raise ValueError(
                    f"Unknown document ID: {document_id}"
                )

    return True


# --------------------------------------------------
# 5. LOCAL DATASET CHECK
# --------------------------------------------------

if __name__ == "__main__":

    print("\nGRAMSETU RETRIEVAL EVALUATION DATASET")
    print("====================================")

    validate_dataset()

    print("\nDataset validation: PASS")

    print("Total documents:", len(DOCUMENTS))

    print("Total evaluation questions:", len(TEST_CASES))

    print("Chunk size:", CHUNK_SIZE)

    print("Chunk overlap:", CHUNK_OVERLAP)

    print("\nEVALUATION QUESTIONS")
    print("--------------------")

    for index, test_case in enumerate(TEST_CASES, start=1):

        print(f"\nQuestion {index}:")
        print(test_case["question"])

        print("Relevant chunks:", test_case["relevant_ids"])

    print("\nDATASET VALIDATION COMPLETED.")