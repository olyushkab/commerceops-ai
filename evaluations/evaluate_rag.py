import json
from pathlib import Path
from src.rag.embeddings import load_embedding_model
from src.rag.retrieval import search_policies


TEST_CASES_PATH = "evaluations/rag_test_cases.json"
RESULTS_PATH = "evaluations/rag_optimized_v2_results.json"
TOP_K = 5


def load_test_cases(file_path: str) -> list:
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def is_relevant(chunk: dict, test_case: dict) -> bool:
    return (
        chunk["source"] == test_case["expected_source"]
        and chunk["section"] in test_case["expected_sections"]
    )


def calculate_precision(retrieved_chunks: list,test_case: dict,top_k: int) -> float:
    relevant_count = 0
    for chunk in retrieved_chunks[:top_k]:
        if is_relevant(chunk, test_case):
            relevant_count += 1
    return relevant_count / top_k


def calculate_recall(
    retrieved_chunks: list,
    test_case: dict
) -> float:

    relevant_sections = set()

    for chunk in retrieved_chunks:
        if is_relevant(chunk, test_case):
            relevant_sections.add(chunk["section"])

    expected_sections = set(test_case["expected_sections"])

    return len(relevant_sections) / len(expected_sections)


def calculate_reciprocal_rank(
    retrieved_chunks: list,
    test_case: dict
) -> float:

    for rank, chunk in enumerate(retrieved_chunks, start=1):
        if is_relevant(chunk, test_case):
            return 1 / rank

    return 0.0


def evaluate_question(
    test_case: dict,
    model,
    top_k: int = 3
) -> dict:

    question = test_case["question"]

    retrieved_chunks = search_policies(
        question,
        model,
        top_k
    )

    precision = calculate_precision(
        retrieved_chunks,
        test_case,
        top_k
    )

    recall = calculate_recall(
        retrieved_chunks,
        test_case
    )

    reciprocal_rank = calculate_reciprocal_rank(
        retrieved_chunks,
        test_case
    )

    return {
        "id": test_case["id"],
        "question": question,
        "expected_source": test_case["expected_source"],
        "expected_sections": test_case["expected_sections"],
        "retrieved_chunks": retrieved_chunks,
        "precision": precision,
        "recall": recall,
        "reciprocal_rank": reciprocal_rank
    }


def summarize_results(results: list) -> dict:
    total_questions = len(results)

    if total_questions == 0:
        raise ValueError("No evaluation results found")

    mean_precision = sum(
        result["precision"] for result in results
    ) / total_questions

    mean_recall = sum(
        result["recall"] for result in results
    ) / total_questions

    mrr = sum(
        result["reciprocal_rank"] for result in results
    ) / total_questions

    return {
        "total_questions": total_questions,
        "mean_precision": mean_precision,
        "mean_recall": mean_recall,
        "mrr": mrr
    }


def save_results(results: dict, file_path: str):
    path = Path(file_path)

    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)


if __name__ == "__main__":
    model = load_embedding_model()

    test_cases = load_test_cases(TEST_CASES_PATH)

    results = []

    for test_case in test_cases:
        result = evaluate_question(
            test_case,
            model,
            TOP_K
        )

        results.append(result)

        print(f"\n{result['id']}: {result['question']}")
        print(f"Precision@{TOP_K}: {result['precision']:.4f}")
        print(f"Recall@{TOP_K}: {result['recall']:.4f}")
        print(f"Reciprocal Rank: {result['reciprocal_rank']:.4f}")

    summary = summarize_results(results)

    print("\n--- RETRIEVAL EVALUATION SUMMARY ---")
    print(f"Total questions: {summary['total_questions']}")
    print(f"Mean Precision@{TOP_K}: {summary['mean_precision']:.4f}")
    print(f"Mean Recall@{TOP_K}: {summary['mean_recall']:.4f}")
    print(f"MRR: {summary['mrr']:.4f}")

    final_results = {
        "top_k": TOP_K,
        "summary": summary,
        "individual_results": results
    }

    save_results(final_results, RESULTS_PATH)

    print(f"\nBaseline results saved to {RESULTS_PATH}")