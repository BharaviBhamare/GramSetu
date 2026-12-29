
import re


def split_long_sentence(sentence, start_position, chunk_size):
    """
    Split a long sentence into smaller segments.
    Words are never broken.
    """

    words = list(re.finditer(r"\S+", sentence))
    segments = []

    current_start = None
    current_end = None

    for word in words:

        word_start = start_position + word.start()
        word_end = start_position + word.end()

        if current_start is None:
            current_start = word_start
            current_end = word_end

        elif word_end - current_start <= chunk_size:
            current_end = word_end

        else:
            segments.append((current_start, current_end))

            current_start = word_start
            current_end = word_end

    if current_start is not None:
        segments.append((current_start, current_end))

    return segments


def chunk_text(text, chunk_size=500, overlap=100):
    """
    Divide document text into meaningful chunks.

    Features:
    1. Sentence-aware chunking.
    2. Long sentence splitting at word boundaries.
    3. Configurable word-based overlap.
    4. Character position tracking.
    """

    # Validate input.
    if not isinstance(text, str):
        raise TypeError("Text must be a string.")

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    # Normalize whitespace.
    normalized_text = re.sub(r"\s+", " ", text).strip()

    if not normalized_text:
        return []

    # Identify sentence boundaries.
    sentence_matches = re.finditer(
        r".+?(?:[.!?](?=\s|$)|$)",
        normalized_text
    )

    segments = []

    for sentence_match in sentence_matches:

        raw_sentence = sentence_match.group()

        leading_spaces = (
            len(raw_sentence) - len(raw_sentence.lstrip())
        )

        sentence = raw_sentence.strip()

        if not sentence:
            continue

        start_position = sentence_match.start() + leading_spaces

        if len(sentence) > chunk_size:

            # Split exceptionally long sentences.
            sentence_segments = split_long_sentence(
                sentence,
                start_position,
                chunk_size
            )

            segments.extend(sentence_segments)

        else:

            segments.append((
                start_position,
                start_position + len(sentence)
            ))

    # Combine segments into chunks.
    chunks = []

    current_start = None
    current_end = None
    chunk_number = 1

    for segment_start, segment_end in segments:

        if current_start is None:

            current_start = segment_start
            current_end = segment_end
            continue

        proposed_length = segment_end - current_start

        if proposed_length <= chunk_size:

            current_end = segment_end

        else:

            # Save the current chunk.
            chunks.append({
                "chunk_id": chunk_number,
                "text": normalized_text[
                    current_start:current_end
                ],
                "start_char": current_start,
                "end_char": current_end
            })

            chunk_number += 1

            # Determine overlap from complete words.
            previous_text = normalized_text[
                current_start:current_end
            ]

            overlap_start = current_end

            if overlap > 0:

                words = list(
                    re.finditer(r"\S+", previous_text)
                )

                overlap_words = []

                for word in reversed(words):

                    candidate = (
                        [word.group()] + overlap_words
                    )

                    candidate_text = " ".join(candidate)

                    if len(candidate_text) > overlap:
                        break

                    overlap_words = candidate

                if overlap_words:

                    overlap_text = " ".join(overlap_words)

                    overlap_start = (
                        current_end - len(overlap_text)
                    )

            # Apply overlap if the next segment fits.
            if segment_end - overlap_start <= chunk_size:

                current_start = overlap_start

            else:

                current_start = segment_start

            current_end = segment_end

    # Add the final chunk.
    if current_start is not None:

        chunks.append({
            "chunk_id": chunk_number,
            "text": normalized_text[
                current_start:current_end
            ],
            "start_char": current_start,
            "end_char": current_end
        })

    return chunks


if __name__ == "__main__":

    from document_loader import load_document

    # Load the sample document.
    sample_path = "ai-engine/test_documents/Sample.txt"

    document = load_document(sample_path)

    # Generate text chunks.
    chunks = chunk_text(
        document["text"],
        chunk_size=100,
        overlap=20
    )

    # Display results.
    print("\nTEXT CHUNKING RESULTS")
    print("---------------------")

    print("Document:", document["file_name"])
    print("Original characters:", document["character_count"])
    print("Total chunks:", len(chunks))

    for chunk in chunks:

        print(f"\nChunk {chunk['chunk_id']}")
        print("Start:", chunk["start_char"])
        print("End:", chunk["end_char"])
        print("Length:", len(chunk["text"]))
        print("Content:", chunk["text"])

    # Validate chunk sizes.
    print("\nCHUNK VALIDATION")
    print("----------------")

    for chunk in chunks:

        valid = len(chunk["text"]) <= 100

        print(
            f"Chunk {chunk['chunk_id']}: "
            f"{'PASS' if valid else 'FAIL'}"
        )
