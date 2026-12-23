from rag_pipeline import ask_codebase

REPOSITORY = "sharvilphale22/Sandip-bus-tracking"

questions = [
    "Which function handles user login?",
    "How does the application connect to MongoDB?",
    "How does the bus tracking system update live locations?",
    "Which technology handles real-time communication?",
    "How does JWT authentication work in this project?",
    "What payment gateway does this application use?"
]

for index, question in enumerate(questions, start=1):

    print("\n" + "=" * 70)
    print(f"TEST CASE {index}")
    print("=" * 70)

    try:
        result = ask_codebase(
            question,
            repository=REPOSITORY
        )

        print("\nQUESTION:")
        print(result["question"])

        print("\nAI ANSWER:")
        print(result["answer"])

        print("\nSOURCE FILES:")

        for source in result["sources"]:
            print(
                f"{source['file_path']} | "
                f"Lines {source['start_line']}-"
                f"{source['end_line']}"
            )

    except Exception as error:
        print(f"ERROR: {error}")

print("\n" + "=" * 70)
print("ALL TESTS COMPLETED")
print("=" * 70)