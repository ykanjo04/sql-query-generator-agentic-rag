import os
from dotenv import load_dotenv

# --- Core LangChain Imports ---
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain import hub

# --- LLM and Embeddings ---
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

# --- Database, Agent, and Tool Imports ---
from langchain_community.utilities import SQLDatabase
from langchain.agents import AgentExecutor, create_react_agent
from langchain.tools import tool
from langchain.memory import ConversationBufferMemory

# --- RAG (Vector Store) Imports ---
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

# --- Global Database Connection ---
db = None


def initialize_database():
    """Initializes and returns the SQLite database connection."""
    global db
    if db is None:
        db = SQLDatabase.from_uri(
            "sqlite:///northwind.sqlite",
            include_tables=[
                "Categories", "CustomerCustomerDemo", "CustomerDemographics",
                "Customers", "EmployeeTerritories", "Employees",
                "Order Details", "Orders", "Products",
                "Regions", "Shippers", "Suppliers", "Territories",
            ],
        )
    return db


def create_sql_generator_chain(llm, retriever):
    """
    SQL Generator Agent (Agent 2):
    Takes a user question, retrieves relevant schema context via RAG,
    and generates a raw SQL query using the LLM.
    """
    sql_prompt_template = """
    Based on the table schema, context, chat history, and the user's question,
    write a single, executable SQL query.

    Chat History: {chat_history}
    Schema: {schema}
    Context: {context}
    Question: {question}
    SQL Query:
    """
    sql_prompt = ChatPromptTemplate.from_template(sql_prompt_template)

    def reformat_history(chat_history):
        return "\n".join([f"{msg.type}: {msg.content}" for msg in chat_history])

    sql_chain = (
        RunnablePassthrough.assign(
            schema=lambda _: initialize_database().get_table_info(),
            context=lambda x: retriever.invoke(x["question"]),
            chat_history=lambda x: reformat_history(x.get("chat_history", [])),
        )
        | sql_prompt
        | llm
        | StrOutputParser()
        | (lambda x: x.strip().replace("```sql", "").replace("```", "").strip())
    )
    return sql_chain


def create_sql_analyst_agent(llm, sql_generator_chain):
    """
    SQL Analyst Agent (Agent 1):
    The main ReAct agent that the user interacts with. It uses the SQL Generator
    as a tool to answer business questions with conversation memory.
    """
    db_connection = initialize_database()

    @tool
    def sql_query_generator_and_executor(question: str) -> str:
        """
        Use this tool for ANY user question about the Northwind database.
        It generates a SQL query from the user's question, executes it
        on the database, and returns the result.
        """
        print("--- SQL Generator Agent: Generating SQL query ---")
        sql_query = sql_generator_chain.invoke({"question": question})
        print(f"Generated SQL: {sql_query}")

        print("--- Executing SQL query on database ---")
        try:
            return db_connection.run(sql_query)
        except Exception as e:
            return f"Error executing SQL query: {e}"

    # Pull the ReAct chat prompt from LangChain Hub
    agent_prompt = hub.pull("hwchase17/react-chat")

    tools = [sql_query_generator_and_executor]
    agent = create_react_agent(llm, tools, agent_prompt)

    # Conversation memory to maintain chat context
    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        memory=memory,
        verbose=True,
        handle_parsing_errors=True,
    )
    return agent_executor


def setup_full_system():
    """
    Main setup function that initializes all components:
    - Loads environment variables and API keys
    - Sets up the LLM (Google Gemini) and embeddings
    - Builds the FAISS vector store with schema + business rules (RAG)
    - Creates the SQL Generator chain and the SQL Analyst agent
    """
    load_dotenv()
    if not os.getenv("GOOGLE_API_KEY"):
        return None

    # Initialize LLM and Embeddings
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro-latest", temperature=0)
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    db_connection = initialize_database()

    # Build RAG knowledge base with schema and business rules
    table_info = db_connection.get_table_info()
    business_rules = [
        Document(
            page_content="To find total revenue, multiply Quantity by UnitPrice from 'Order Details'."
        ),
        Document(
            page_content=(
                "IMPORTANT: To calculate total sales, you MUST JOIN the 'Orders' table "
                "with the 'Order Details' table using OrderId."
            )
        ),
    ]
    all_docs = [Document(page_content=table_info)] + business_rules
    vector_store = FAISS.from_documents(all_docs, embeddings)
    rag_retriever = vector_store.as_retriever()

    # Assemble the multi-agent system
    sql_generator = create_sql_generator_chain(llm, rag_retriever)
    main_agent = create_sql_analyst_agent(llm, sql_generator)

    return main_agent
