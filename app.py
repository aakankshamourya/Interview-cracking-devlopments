
from Database import execute_sql
from sqlgenerator import generate_sql
from sqlvalidator import validate_sql
from answer_generator import generate_answer


def run_agent(user_question):

    print("\nUser Question:", user_question)

    # Step 1: Generate SQL
    print("\nGenerating SQL...")

    sql_query = generate_sql(user_question)

    print("\nGenerated SQL:")
    print(sql_query)

    # Step 2: Validate SQL
    print("\nValidating SQL...")

    validate_sql(sql_query)

    print("SQL validation successful!")

    # Step 3: Execute SQL
    print("\nExecuting SQL on PostgreSQL...")

    results = execute_sql(sql_query)

    print("\nDatabase Results:")
    print(results)

    # Step 4: Generate natural language answer
    print("\nGenerating final answer...")

    answer = generate_answer(
        user_question,
        sql_query,
        results
    )

    return {
        "question": user_question,
        "sql": sql_query,
        "results": results,
        "answer": answer
    }


if __name__ == "__main__":

    print("Healthcare Text-to-SQL AI Agent")

    while True:

        question = input("\nAsk your question (type exit to stop): ")

        if question.lower().strip() == "exit":
            break

        try:

            output = run_agent(question)

            print("\n========== FINAL ANSWER ==========")
            print(output["answer"])

        except Exception as error:

            print("\nError:", error)
