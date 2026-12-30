from typing import TypedDict, Annotated, Sequence   
from langgraph.graph import StateGraph, START, END
from langchain_openai import ChatOpenAI
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, BaseMessage, ToolMessage, SystemMessage
from dotenv import load_dotenv
from tools import build_tools
from langgraph.prebuilt import ToolNode 
from envirenment import World, Inventory, Chest
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

load_dotenv()
world = World()
chest = Chest()
inventory = Inventory()
tools = build_tools(world, chest, inventory)


model = ChatOpenAI(model="gpt-6-luna").bind_tools(tools)

def my_agent(state: AgentState) -> AgentState:
    system_promt = """You are minecraft agent in skyblock world with 2 other agents. Your name is {name}
                      You have to to collect 2 block of wood and transfer them into the chest while manipulating your agent in minecraft world
                      for that you have a list of 5 avaliable tools.
                      
                      1 - observe lets you to obverve world around you, takes o arguments, and by now simplified for a simple run
                      2 - collect(str: item) takes name of block and collects it in the game into your inventory 
                      3 - deliver(str: item) deliver block form your inventory into chest
                      4 - read_inventory outputs elements that are in your inventory
                      """
    system_message = SystemMessage(content=system_promt)

    all_messages = [system_message] + list(state["messages"])
    responce = model.invoke(all_messages)

    print(f"\nBot: {responce.content}")
    if hasattr(responce, "tool_calls") and responce.tool_calls:
        print(f"USING TOOLS: {[tc['name'] for tc in responce.tool_calls]}")

    return {"messages": list(state["messages"]) + [responce]}

def task_done(chest) -> bool:
    return chest.blocks.get("wood") == 2

def build_agent(tools, chest):

    def after_agent(state: AgentState):
        if state["messages"][-1].tool_calls:
            return "tool_node"
        return END

    def after_tool(state: AgentState):
        if task_done(chest):
            return END
        return "my_agent"

    graph = StateGraph(AgentState)
    tool_node = ToolNode(tools=tools)
    graph.add_node("tool_node", tool_node)
    graph.add_node("my_agent", my_agent)
    graph.add_conditional_edges("my_agent", after_agent)
    graph.add_conditional_edges("tool_node", after_tool)
    graph.add_edge(START, "my_agent")
    app = graph.compile()
    return app


def print_messages(messages):
    """Function I made to print the messages in a more readable format"""
    if not messages:
        return
    
    for message in messages[-1:]:
        if isinstance(message, ToolMessage):
            print(f"\n TOOL RESULT: {message.content}")

def run_agent():
    world = World()
    inventory = Inventory()
    chest = Chest()

    tools = build_tools(world, chest, inventory)
    app = build_agent(tools, chest)
    
    state = {"messages":[]}
    for step in app.stream(state, stream_mode="values"):
        if "messages" in step:
            print_messages(step["messages"])
    print("Task done" if task_done(chest) else "Task not done")
    print("Chest:", chest.blocks)

run_agent()
run_agent()
