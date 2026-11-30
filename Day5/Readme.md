🍰 Sweet Crumbs Home Bakery – AI Chatbot

📌 Project Overview

Sweet Crumbs Home Bakery AI Chatbot is an intelligent conversational assistant designed to help customers get information about bakery services, policies, and orders.

The chatbot uses Retrieval-Augmented Generation (RAG) with ChromaDB to retrieve relevant FAQ information and LangGraph conversational memory to remember previous interactions with customers.

It provides friendly responses in English or Telugu and helps customers with bakery-related queries.

🚀 Features

FAQ Search: Retrieves relevant bakery policies using ChromaDB.

RAG Implementation: Uses semantic search to find relevant information from stored FAQs.

Conversational Memory: Remembers customer details across multiple messages using LangGraph.

Delivery Information: Answers questions about delivery distance and charges.

Payment Policies: Provides information about UPI, cash, and advance payments.

Order Management: Uses tools to retrieve prices, check opening hours, and log orders.

Cancellation Policies: Explains cancellation rules and refund conditions.

Customer Support: Handles questions about allergens, cake storage, candles, and custom cakes.

Multilingual Responses: Supports English and Telugu conversations.

🛠️ Technologies Used

Technology

Purpose

Python

Main programming language

ChromaDB

Vector database for FAQ storage and retrieval

LangChain

Agent and tool integration

LangGraph

Conversational memory

RAG

Retrieval-Augmented Generation

LLM

Natural language understanding and response generation

🧠 How It Works

The chatbot combines RAG and conversational memory to provide context-aware responses.

1. FAQ Storage

Bakery policies and frequently asked questions are stored in a Python dictionary and inserted into a ChromaDB collection.

2. Semantic Search

When a customer asks a question, ChromaDB searches for the most relevant FAQ documents.

Example:

Customer: Can you send the cake to my house?

Retrieved Information: We deliver within 5 km of the bakery. Delivery is Rs 50, free for orders above Rs 1,000.

3. AI Agent

The LangChain agent uses different tools to handle customer requests:

get_price – Retrieves cake prices.

is_open – Checks bakery opening hours.

log_order – Records customer orders.

search_faq – Retrieves relevant bakery policies.

4. Conversational Memory

LangGraph's InMemorySaver maintains conversation history using unique thread IDs.

This allows the chatbot to remember customer information across multiple messages within the same thread.

5. Response Generation

The AI agent combines retrieved information and conversation context to generate short, friendly responses.

⚙️ Installation

Step 1: Clone the Repository

git clone <your-repository-url>
cd Sweet-Crumbs-Chatbot

Step 2: Install Dependencies

pip install chromadb langchain langgraph

Install any additional packages required by your LLM provider and tool implementations.

Step 3: Configure API Key

Configure the API key required by your selected language model.

Keep API keys secure and never upload them directly to GitHub.

Step 4: Run the Notebook

Open chatbot.ipynb in Jupyter Notebook or Google Colab and execute the cells in order.
