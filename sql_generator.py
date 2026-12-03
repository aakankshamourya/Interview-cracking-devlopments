from ollama import chat
MODEL = "qwen2.5:7b"
class SQLGenerator:
    def __init__(self, model=MODEL):
        self.model = model
    def generate_sql(self, questions, schema):
        prompts=f"""Generate SQL statements to answer the following questions:
        {schema}USER QUESTION:
        {questions}

            RULES:
            1. Generate only DuckDB-compatible SQL.
            2. Use only tables and columns present in the schema.
            3. Generate only SELECT queries.
            4. Never generate INSERT, UPDATE, DELETE or DROP.
            5. Do not invent column names.
            6. Return only the SQL query.
            """
        sql_query=chat(self.model,messages=[
            {
                "role": "user",
                "content": prompts
            }
        ])
        return sql_query.message.content

    # def generate_sql(self, csv_file_path, table_name):
    #     # Read the CSV file and get the column names
    #     import pandas as pd
    #     df = pd.read_csv(csv_file_path)
    #     columns = df.columns.tolist()
        
    #     # Create a prompt for the model
    #     prompt = f"Generate SQL statements to create a table named '{table_name}' with the following columns: {', '.join(columns)}."
        
    #     # Use the Ollama chat model to generate SQL
    #     response = chat(self.model,messages=[
    #     {
    #         "role": "user",
    #         "content": prompt
    #     }
    # ])
        
    #     return response
if __name__ == "__main__":
    # Example usage
    
    # csv_file_path = r"C:\Users\aakan\OneDrive\Desktop\RAG on csv data\data\taxi_zone_lookup(1).csv"
    # table_name = "taxi_zone_lookup"
    # sql_statements = SQLGenerator().generate_sql(csv_file_path, table_name)
    # print(sql_statements)
    schema = """
    Table: taxi_zone_lookup

    Columns:
    - LocationID: INTEGER
    - Borough: TEXT
    - Zone: TEXT
    
    """

    question = "Find the 10 ZONE with the highest LocationID."

    sql = SQLGenerator().generate_sql(question, schema)

    print("Generated SQL:")
    print(sql)