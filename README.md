# ✈️ AI-Powered Multi-Agent Travel Planner Using LangGraph

An AI-powered conversational travel planner built using **Python, LangGraph, Groq LLM, PostgreSQL, and Streamlit**. It helps users plan trips by searching for flight information, researching hotels and destinations, and generating personalized travel itineraries.

## 🚀 Project Overview

The AI Travel Planner uses a multi-agent workflow to understand user requests and assist with travel planning.

The system uses a **ReAct Chat Agent** to understand user messages, decide when tools are required, and collect missing travel information. Once sufficient travel details are available, the workflow generates an itinerary and produces a final response.

## ✨ Key Features

- **Conversational AI:** Understands user queries and responds naturally using Groq LLM.
- **Intent Handling:** Supports greetings, general questions, and travel-related requests.
- **ReAct Chat Agent:** Decides whether to respond directly, ask follow-up questions, or call tools.
- **Flight Search Tool:** Retrieves flight information using the flight search API.
- **Hotel and Travel Research:** Uses Tavily to search for hotels, destinations, attractions, and travel information.
- **Itinerary Generation Agent:** Creates structured travel plans based on user requirements and collected search results.
- **Final Response Agent:** Combines itinerary and research information into a user-friendly final response.
- **Persistent Conversation Memory:** Uses PostgreSQL checkpointing to maintain conversation state.
- **Interactive Interface:** Uses Streamlit for user interaction.

## 🏗️ System Architecture

The project follows a **ReAct-based multi-agent architecture** using LangGraph.

```text
                    USER INPUT
                        |
                        v
                 REACT CHAT AGENT
                        |
                +-------+-------+
                |               |
           TOOL REQUIRED?    DIRECT RESPONSE
                |               |
                v               v
             TOOL NODE          END
                |
          +-----+------+
          |            |
       FLIGHT        TAVILY
        TOOL          TOOL
          |            |
          +-----+------+
                |
                v
        COLLECT TOOL RESULTS
                |
                v
         REACT CHAT AGENT
                |
         TRAVEL DETAILS
           COMPLETE?
                |
                v
         ITINERARY AGENT
                |
                v
          FINAL AGENT
                |
                v
           FINAL OUTPUT
```

The ReAct Chat Agent can call tools when necessary and ask follow-up questions when travel information is incomplete. The itinerary and final agents run after the travel-planning requirements are satisfied.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangGraph | Multi-agent workflow orchestration |
| Groq LLM | Natural language understanding and generation |
| Qwen Model | LLM used through Groq |
| LangChain | LLM and tool integration |
| ToolNode | Executes registered tools |
| Tavily | Web search for hotels and travel information |
| Aviationstack API | Flight information retrieval |
| PostgreSQL | Persistent conversation checkpointing |
| Psycopg | PostgreSQL database connectivity |
| Streamlit | Interactive web application |
| python-dotenv | Environment variable management |

## 📁 Project Structure

```text
AI-Travel-Planner/
│
├── tools/
│   ├── flight_tool.py
│   └── tavily_tool.py
│
├── app1.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/AI-Travel-Planner.git
```

### 2. Navigate to the Project Directory

```bash
cd AI-Travel-Planner
```

### 3. Install uv

```bash
pip install uv
```

Alternatively, follow the official uv installation guide.

### 4. Create a Virtual Environment

```bash
uv venv
```

### 5. Activate the Virtual Environment

**Windows:**

```bash
.venv\Scripts\activate
```

### 6. Install Dependencies

```bash
uv add langgraph langchain langchain-groq langchain-core langgraph-checkpoint-postgres psycopg[binary] tavily-python python-dotenv streamlit requests
```

### 7. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
AVIATIONSTACK_API_KEY=your_aviationstack_api_key
DATABASE_URL=your_postgresql_connection_string
```

### 8. Set Up PostgreSQL

Create a PostgreSQL database and configure the connection string in your `.env` file.

The application uses LangGraph's `PostgresSaver` to persist conversation checkpoints.

### 9. Run the Application

For Streamlit:

```bash
uv run streamlit run app1.py
```

If running the CLI version:

```bash
uv run app1.py
```

## 💬 Example User Queries

**Greeting:**

```text
User: Hi!

Assistant: Hello! How can I help you today?
```

**General Question:**

```text
User: What is the capital of Japan?

Assistant: The capital of Japan is Tokyo.
```

**Incomplete Travel Request:**

```text
User: Plan a 3-day trip to Goa.

Assistant: Sure! Please share your travel dates,
starting city, and budget.
```

**Complete Travel Request:**

```text
User: Plan a 3-day trip to North Goa.

Travel dates: December 20–22, 2026
Starting city: Hyderabad
Budget: ₹20,000
Interests: Beaches, sightseeing, food and water sports
Region preference: North Goa
```

The system searches for relevant travel information and generates a structured itinerary.

## 🔄 Workflow Explanation

1. **User Input:** Receives a travel request or general message.
2. **ReAct Chat Agent:** Understands the request and decides whether to respond, ask follow-up questions, or use tools.
3. **Tool Execution:** LangGraph's `ToolNode` executes the requested flight or Tavily search tool.
4. **Collect Tool Results:** Stores the retrieved information in the graph state.
5. **ReAct Chat Agent:** Continues processing the conversation using collected results.
6. **Itinerary Agent:** Generates a structured travel itinerary when sufficient travel details are available.
7. **Final Response Agent:** Produces the final response using the itinerary and collected information.
8. **Final Output:** Displays the response through the Streamlit interface.

## 💾 Database and Conversation Memory

PostgreSQL is integrated with LangGraph through `PostgresSaver`.

The checkpointer stores graph execution state, including conversation messages and travel-planning information.

A `thread_id` identifies a conversation, allowing the application to continue previous conversations when the same thread is used.

## 🔮 Future Enhancements

- Real-time flight availability and pricing.
- Hotel availability and booking integration.
- Weather-based travel recommendations.
- Multiple-destination trip planning.
- Personalized recommendations based on user preferences.
- User authentication and individual conversation histories.
- Travel booking API integration.
- Improved budget optimization and expense tracking.

## 👨‍💻 Project Goal

The goal of this project is to demonstrate how **LangGraph, LLM-powered tool calling, and multi-agent workflows** can be combined to build an intelligent conversational travel-planning application.
