import streamlit as st
import requests

# Set up the page design
st.set_page_config(page_title="Repo Analyzer", page_icon="🐙", layout="centered")

# --- NEW: Sidebar for dynamic ingestion ---
st.sidebar.title("Configuration ⚙️")
st.sidebar.markdown("Paste a public GitHub repo link below to download it.")

repo_url = st.sidebar.text_input("GitHub URL", placeholder="https://github.com/octocat/Spoon-Knife")

if st.sidebar.button("Ingest Repository"):
    if repo_url.strip():
        with st.sidebar.status("Fetching repository..."):
            try:
                # Send the POST request to your new FastAPI ingest route
                response = requests.post(
                    "http://127.0.0.1:8000/ingest",
                    json={"repo_url": repo_url}
                )
                response.raise_for_status()
                data = response.json()
                st.sidebar.success(f"Success! {data.get('message', '')}")
            except requests.exceptions.ConnectionError:
                st.sidebar.error("🚨 Cannot connect to the backend. Is FastAPI running?")
            except Exception as e:
                st.sidebar.error(f"🚨 Error: {e}")
    else:
        st.sidebar.warning("Please enter a URL.")

# --- EXISTING: Main Query Interface ---
st.title("GitHub Repo Analyzer 🐙")
st.markdown("Ask questions about the codebase architecture, syntax, or functionality!")
st.divider()

# Create the input box
question = st.text_input("What would you like to know about the repo?", placeholder="e.g., Which file controls the visual styling?")

# The submit button
if st.button("Ask AI", type="primary"):
    if question.strip():
        with st.spinner("Analyzing codebase..."):
            try:
                # 1. Send the POST request to your FastAPI backend
                response = requests.post(
                    "http://127.0.0.1:8000/query", 
                    json={"question": question}
                )
                
                # 2. Check if the server threw an error
                response.raise_for_status() 
                
                # 3. Parse the JSON and display the answer!
                data = response.json()
                st.success("Analysis Complete!")
                st.markdown("### Answer")
                st.info(data["answer"])
                
            except requests.exceptions.ConnectionError:
                st.error("🚨 Cannot connect to the backend. Make sure your FastAPI server is running on port 8000!")
            except Exception as e:
                st.error(f"🚨 An error occurred: {e}")
    else:
        st.warning("Please type a question first.")