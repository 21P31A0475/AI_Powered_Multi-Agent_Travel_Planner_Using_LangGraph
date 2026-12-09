
import os
from typing import TypedDict, Annotated
from dotenv import load_dotenv

import psycopg
from psycopg.rows import dict_row

from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.graph.message import add_messages
from langgraph.checkpoint.postgres import PostgresSaver

from langchain_core.messages import (
    AnyMessage,
    HumanMessage,
    AIMessage,
    SystemMessage,
    ToolMessage
)

from langchain_groq import ChatGroq

from tools.flight_tool import search_flights
from tools.tavily_tool import tavily_search

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


llm = ChatGroq(
    model="qwen/qwen3.8-27b",
    max_tokens=1000
)

class TravelState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    user_query: str
    flight_results: str
    hotel_results: str
    itinerary: str
    final_response: str
    llm_calls: int


# TOOLS
tools = [search_flights, tavily_search]

llm_with_tools = llm.bind_tools(tools)


# CHAT NODE - REACT
def chat_node(state: TravelState):

    system_prompt = SystemMessage(
        content="""You are an AI Travel Assistant.

        Help users with travel-related questions.

        Use search_flights tool when flight information is required.
        Use tavily_search tool when hotel or travel information is required.

        Ask the user for missing travel details when necessary.
        Do not invent flight prices, hotel prices, availability,
        bookings or other factual information.

        If the user asks for an itinerary, collect the required
        travel details before generating it.

        Be friendly and concise.
        """
    )

    recent_messages = [
    m for m in state["messages"][-6:]
    if isinstance(m, (HumanMessage, AIMessage, ToolMessage))]

    messages = [system_prompt] + recent_messages

    response = llm_with_tools.invoke(messages)

    print("AI RESPONSE:", response)

    return {
        "messages": [response],
        "llm_calls": state.get("llm_calls", 0) + 1
    }


# TOOL NODE
tool_node = ToolNode(tools)

def collect_tool_results(state: TravelState):

    flight_results = state.get("flight_results", "")
    hotel_results = state.get("hotel_results", "")

    for message in state["messages"]:

        if isinstance(message, ToolMessage):

            if message.name == "search_flights":
                flight_results += "\n" + str(message.content)

            elif message.name == "tavily_search":
                hotel_results += "\n" + str(message.content)

    return {
        "flight_results": flight_results,
        "hotel_results": hotel_results
    }


# ROUTING AFTER REACT
def route_after_react(state: TravelState):

    tool_route = tools_condition(state)

    if tool_route == "tools":
        return "tools"

    messages_text = " ".join(
        str(m.content) for m in state.get("messages", [])
        if isinstance(m, HumanMessage)
    ).lower()

    required_details = [
        any(x in messages_text for x in [
            "from ", "starting from", "origin", "starting city"
        ]),
        any(x in messages_text for x in [
            "budget", "₹", "rupees"
        ]),
        any(x in messages_text for x in [
            "december", "january", "february", "march",
            "april", "may", "june", "july", "august",
            "september", "october", "november", "date"
        ])
    ]

    if all(required_details):
        return "itinerary_agent"

    return END


# ITINERARY AGENT
def itinerary_agent(state: TravelState):

    prompt = f"""
    Create a useful travel itinerary based on the user's request.

    User Query:
    {state.get('user_query', '')}

    Flight Results:
    {state.get('flight_results', '')}

    Hotel Results:
    {state.get('hotel_results', '')}

    Conversation:
    {state['messages'][-6:]}

    Do not invent unavailable information.
    If important details are missing, mention them clearly.
    """

    response = llm.invoke([
        SystemMessage(content="You are an expert travel planner."),
        HumanMessage(content=prompt)
    ])

    print("GENERATED ITINERARY:", response.content)

    return {
        "itinerary": response.content,
        "messages": [
            AIMessage(content="Travel itinerary generated.")
        ],
        "llm_calls": state.get("llm_calls", 0) + 1
    }

# FINAL RESPONSE AGENT
def final_agent(state: TravelState):

    final_prompt = f"""
    Create the final response based on the user's request.

    User Query:
    {state.get('user_query', '')}

    Flight Results:
    {state.get('flight_results', '')}

    Hotel Results:
    {state.get('hotel_results', '')}

    Itinerary:
    {state.get('itinerary', '')}

    Provide a friendly and useful response.
    Do not invent availability or bookings.
    """

    response = llm.invoke([
        SystemMessage(content="You are an expert travel planner."),
        HumanMessage(content=final_prompt)
    ])

    return {
        "final_response": response.content,
        "messages": [response],
        "llm_calls": state.get("llm_calls", 0) + 1
    }


# GRAPH
graph = StateGraph(TravelState)

graph.add_node("chat_node", chat_node)
graph.add_node("tools", tool_node)
graph.add_node("collect_tool_results", collect_tool_results)
graph.add_node("itinerary_agent", itinerary_agent)
graph.add_node("final_agent", final_agent)

graph.add_edge(START, "chat_node")

graph.add_conditional_edges(
    "chat_node",
    route_after_react,
    {
        "tools": "tools",
        "itinerary_agent": "itinerary_agent",
        END: END
    }
)

graph.add_edge("tools", "collect_tool_results")
graph.add_edge("collect_tool_results", "chat_node")

graph.add_edge("itinerary_agent", "final_agent")
graph.add_edge("final_agent", END)

# DATABASE CONNECTION
_conn = psycopg.connect(
    DATABASE_URL,
    autocommit=True,
    row_factory=dict_row
)

checkpointer = PostgresSaver(_conn)
checkpointer.setup()

app = graph.compile(checkpointer=checkpointer)


# MAIN
if __name__ == "__main__":

    config = {
        "configurable": {
            "thread_id": "travel_test_02"
        }
    }

    while True:

        user_input = input("\nYou: ")

        if user_input.lower() in ["exit", "quit"]:
            break

        result = app.invoke(
            {
                "messages": [HumanMessage(content=user_input)],
                "user_query": user_input,
                "flight_results": "",
                "hotel_results": "",
                "itinerary": "",
                "final_response": "",
                "llm_calls": 0
            },
            config=config
        )

        print("FULL RESULT:", result)

        print("\nFINAL RESPONSE:\n")
        print("ITINERARY:", result.get("itinerary"))
        print(result.get("final_response", "No response generated."))