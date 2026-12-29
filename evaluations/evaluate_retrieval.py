from app.tools.retrieval import retrieve_guidelines


TEST_CASES = [
    (
        "The camera was shaking and the text is unclear.",
        "Q-01"
    ),
    (
        "I cannot see when the document expires.",
        "Q-02"
    ),
    (
        "There is insufficient lighting in the photo.",
        "Q-03"
    ),
    (
        "The image is washed out from excessive light.",
        "Q-04"
    ),
    (
        "A reflection covers the printed information.",
        "Q-05"
    ),
    (
        "The photograph has too few pixels.",
        "Q-06"
    ),
    (
        "The expiration date has already passed.",
        "V-01"
    ),
    (
        "The identification number is missing.",
        "V-02"
    ),
    (
        "The person's birthday is in the future.",
        "V-03"
    ),
    (
        "The document expired before the person was born.",
        "V-04"
    )
]


def evaluate_retrieval():

    top_1_correct = 0
    top_3_correct = 0

    for query, expected_id in TEST_CASES:

        results = retrieve_guidelines(
            query,
            top_k=3
        )

        retrieved_ids = [
            item["guideline_id"]
            for item in results
        ]

        if retrieved_ids and retrieved_ids[0] == expected_id:

            top_1_correct += 1

        if expected_id in retrieved_ids:

            top_3_correct += 1

        print(f"\nQuery: {query}")
        print(f"Expected: {expected_id}")
        print(f"Retrieved: {retrieved_ids}")

    total = len(TEST_CASES)

    print("\n--- Retrieval Evaluation ---")

    print(
        f"Top-1 accuracy: "
        f"{top_1_correct / total:.2%}"
    )

    print(
        f"Hit Rate@3: "
        f"{top_3_correct / total:.2%}"
    )


if __name__ == "__main__":

    evaluate_retrieval()