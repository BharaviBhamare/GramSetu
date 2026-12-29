"""
GramSetu - RAG Retrieval Evaluation

Evaluates retrieval quality using:
1. Precision@K
2. Recall@K
3. Mean Reciprocal Rank (MRR)
4. Hit Rate@K
"""


class RetrievalEvaluator:

    """Evaluates retrieved chunks against labelled relevant chunks."""

    @staticmethod
    def _validate_inputs(retrieved_ids, relevant_ids, k):

        if not isinstance(retrieved_ids, (list, tuple)):
            raise TypeError("retrieved_ids must be a list or tuple.")

        if not isinstance(relevant_ids, (list, tuple, set)):
            raise TypeError(
                "relevant_ids must be a list, tuple, or set."
            )

        if isinstance(k, bool) or not isinstance(k, int):
            raise TypeError("k must be an integer.")

        if k <= 0:
            raise ValueError("k must be greater than zero.")

        if not relevant_ids:
            raise ValueError("At least one relevant chunk ID is required.")

        if len(set(retrieved_ids)) != len(retrieved_ids):
            raise ValueError("Retrieved chunk IDs must be unique.")

    @classmethod
    def precision_at_k(cls, retrieved_ids, relevant_ids, k=5):

        cls._validate_inputs(retrieved_ids, relevant_ids, k)

        retrieved = retrieved_ids[:k]
        relevant = set(relevant_ids)

        relevant_count = sum(
            1 for chunk_id in retrieved
            if chunk_id in relevant
        )

        return relevant_count / k

    @classmethod
    def recall_at_k(cls, retrieved_ids, relevant_ids, k=5):

        cls._validate_inputs(retrieved_ids, relevant_ids, k)

        retrieved = retrieved_ids[:k]
        relevant = set(relevant_ids)

        relevant_count = sum(
            1 for chunk_id in retrieved
            if chunk_id in relevant
        )

        return relevant_count / len(relevant)

    @classmethod
    def reciprocal_rank(cls, retrieved_ids, relevant_ids):

        cls._validate_inputs(retrieved_ids, relevant_ids, 1)

        relevant = set(relevant_ids)

        for rank, chunk_id in enumerate(retrieved_ids, start=1):

            if chunk_id in relevant:
                return 1 / rank

        return 0.0

    @classmethod
    def hit_rate_at_k(cls, retrieved_ids, relevant_ids, k=5):

        cls._validate_inputs(retrieved_ids, relevant_ids, k)

        retrieved = retrieved_ids[:k]
        relevant = set(relevant_ids)

        return int(
            any(chunk_id in relevant for chunk_id in retrieved)
        )

    @staticmethod
    def mean_reciprocal_rank(reciprocal_ranks):

        if not isinstance(reciprocal_ranks, (list, tuple)):
            raise TypeError(
                "reciprocal_ranks must be a list or tuple."
            )

        if not reciprocal_ranks:
            raise ValueError(
                "At least one reciprocal rank is required."
            )

        return sum(reciprocal_ranks) / len(reciprocal_ranks)

    @classmethod
    def evaluate_retriever(cls, retriever, test_cases, k=5):

        from retrieval import Retriever

        if not isinstance(retriever, Retriever):
            raise TypeError(
                "retriever must be an instance of Retriever."
            )

        if not isinstance(test_cases, list) or not test_cases:
            raise ValueError(
                "test_cases must be a non-empty list."
            )

        if isinstance(k, bool) or not isinstance(k, int):
            raise TypeError("k must be an integer.")

        if k <= 0:
            raise ValueError("k must be greater than zero.")

        query_results = []

        for index, test_case in enumerate(test_cases):

            if not isinstance(test_case, dict):
                raise TypeError(
                    f"Test case {index} must be a dictionary."
                )

            question = test_case.get("question")
            relevant_ids = test_case.get("relevant_ids")

            if not isinstance(question, str) or not question.strip():
                raise ValueError(
                    f"Test case {index} has an invalid question."
                )

            if not isinstance(relevant_ids, (list, tuple, set)):
                raise TypeError(
                    f"Test case {index} must contain relevant_ids."
                )

            if not relevant_ids:
                raise ValueError(
                    f"Test case {index} has no relevant chunk IDs."
                )

            results = retriever.retrieve(
                query=question,
                top_k=k
            )

            retrieved_ids = [
                result["id"] for result in results
            ]

            reciprocal_rank = cls.reciprocal_rank(
                retrieved_ids,
                relevant_ids
            )

            query_results.append({

                "question": question,

                "retrieved_ids": retrieved_ids,

                "relevant_ids": list(relevant_ids),

                "precision_at_k": cls.precision_at_k(
                    retrieved_ids, relevant_ids, k
                ),

                "recall_at_k": cls.recall_at_k(
                    retrieved_ids, relevant_ids, k
                ),

                "reciprocal_rank": reciprocal_rank,

                "hit_rate_at_k": cls.hit_rate_at_k(
                    retrieved_ids, relevant_ids, k
                )

            })

        query_count = len(query_results)

        average_metrics = {

            "precision_at_k": sum(
                result["precision_at_k"]
                for result in query_results
            ) / query_count,

            "recall_at_k": sum(
                result["recall_at_k"]
                for result in query_results
            ) / query_count,

            "mrr": cls.mean_reciprocal_rank([
                result["reciprocal_rank"]
                for result in query_results
            ]),

            "hit_rate_at_k": sum(
                result["hit_rate_at_k"]
                for result in query_results
            ) / query_count

        }

        return {

            "total_queries": query_count,

            "k": k,

            "average_metrics": average_metrics,

            "query_results": query_results

        }