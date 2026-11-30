# 🍰 Sweet Crumbs Home Bakery AI Agent

## 📌 Project Overview
Sweet Crumbs Home Bakery AI Agent is a chatbot built using Python, LangChain, LangGraph, and Groq.

It helps customers ask questions about the bakery and place cake orders through a simple conversational interface.

## ✨ Features

- **Intent Classification:** Identifies customer messages as Order, FAQ, or Other.
- **FAQ Agent:** Answers questions about cake prices, bakery timings, and policies.
- **Order Agent:** Collects customer details and helps place cake orders.
- **Conditional Routing:** Directs messages to the correct agent based on detected intent.
- **Interactive Chat:** Allows customers to communicate with the bakery chatbot.

## 🛠️ Technologies Used

- Python
- LangChain
- LangGraph
- Groq LLM
- Pydantic
- Typing Extensions

## 🔄 Workflow

1. Customer sends a message.
2. The LLM classifies the customer's intent.
3. LangGraph routes the message to the appropriate node.
4. The FAQ Agent answers questions.
5. The Order Agent handles cake orders.
6. The Other node handles greetings and unrelated messages.
7. The chatbot returns a response.

## 📂 Main Components

- **BakeryState:** Stores customer messages, detected intent, and replies.
- **Intent Classifier:** Classifies messages into three categories.
- **FAQ Agent:** Handles bakery-related questions.
- **Order Agent:** Handles cake booking requests.
- **LangGraph:** Manages workflow and conditional routing.

## 🚀 Installation

Install the required dependencies:

```bash
pip install langgraph langchain pydantic typing_extensions
```

Install the Groq integration if you are using Groq:

```bash
pip install langchain-groq
```

## ▶️ How to Run

1. Open the project in Google Colab or VS Code.
2. Configure your Groq API key.
3. Initialize the LLM.
4. Run all the code cells.
5. Test the chatbot using different customer messages.

## 🧪 Example Messages

- "Good morning!"
- "Do you deliver cakes?"
- "Is the plum cake nut-free?"
- "I want to book 2 chocolate cakes for tomorrow."

## 🎯 Learning Outcomes

- Understanding LLM-based intent classification.
- Creating multiple focused AI agents.
- Using structured output with Pydantic.
- Building workflows with LangGraph.
- Implementing conditional routing.
- Connecting agents with tools.

## 🔮 Future Improvements

- Add Telugu language support.
- Add a web-based chat interface.
- Store customer orders in a database.
- Add order tracking functionality.

---

**Project:** Sweet Crumbs Home Bakery AI Agent  
**Day:** 6 – Intent Classification & Conditional Routing  
**Purpose:** Learning and AI Agent Portfolio Project
