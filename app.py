import streamlit as st
import nest_asyncio

nest_asyncio.apply()

from sql_agent_logic import setup_full_system
from langchain.callbacks.stdout import StdOutCallbackHandler

# --- Streamlit Page Configuration ---
st.title("📊 Northwind AI Database Analyst")
st.write("Ask business questions and get answers from the Northwind database.")

# --- Initialize Agent and Chat History ---
if "agent_executor" not in st.session_state:
    with st.spinner("Initializing AI Analyst..."):
        st.session_state.agent_executor = setup_full_system()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "How can I help you analyze the Northwind database today?"}
    ]

# --- Display Chat History ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- Handle User Input ---
if prompt := st.chat_input("e.g., Top 5 selling products?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        if st.session_state.agent_executor is None:
            st.error("System could not be initialized. Please check your API key.")
        else:
            with st.spinner("Thinking..."):
                try:
                    stdout_callback = StdOutCallbackHandler()
                    response = st.session_state.agent_executor.invoke(
                        {"input": prompt},
                        {"callbacks": [stdout_callback]}
                    )
                    response_content = response["output"]
                except Exception as e:
                    response_content = f"An error occurred: {e}"
            st.markdown(response_content)

    st.session_state.messages.append({"role": "assistant", "content": response_content})
