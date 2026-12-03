import streamlit
from pathlib import Path
streamlit.title("Upload csv file for queries")
file = streamlit.file_uploader("Choose a CSV file", type="csv")
with streamlit.spinner("Uploading..."):
    if file is not None:
        # Save the uploaded file to a temporary location
        temp_file_path = Path(r"C:\Users\aakan\OneDrive\Desktop\RAG on csv data\data\taxi_zone_lookup(1).csv")
        with open(temp_file_path, "wb") as f:
            f.write(file.getbuffer())
        streamlit.success("File uploaded successfully!")
        streamlit.write(f"File saved to: {temp_file_path}")
    else:
        streamlit.warning("Please upload a CSV file.")
        