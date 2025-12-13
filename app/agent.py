import os
import json
import requests
import operator
from typing import Annotated, Sequence, TypedDict, Union, List

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_experimental.utilities import PythonREPL
from langchain_core.tools import Tool
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

from app.tools import read_url, download_file

# Define the Agent State
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    email: str
    secret: str
    current_url: str
    visited_urls: list[str]

class QuizAgent:
    def __init__(self, email: str, secret: str):
        self.email = email
        self.secret = secret
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            print("WARNING: GEMINI_API_KEY not found in environment variables!")

        # Initialize LLM
        # Using gemini-3-pro-preview as gemini-1.5-flash is not found
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-3-pro-preview",
            google_api_key=self.api_key,
            temperature=0
        )

        # Initialize Python REPL
        self.python_repl = PythonREPL()
        
        # Wrap Python REPL as a Tool
        def run_python(code: str) -> str:
            """Executes Python code and returns the stdout."""
            try:
                # We need to ensure authorized imports are available in the environment
                # The user installed them in the venv, so standard import should work.
                return self.python_repl.run(code)
            except Exception as e:
                return f"Error executing code: {e}"

        python_tool = Tool(
            name="python_repl",
            description="A Python shell. Use this to execute python commands. Input should be a valid python command. If you want to see the output of a value, you should print it out with `print(...)`.",
            func=run_python
        )

        # List of tools
        self.tools = [read_url, download_file, python_tool]
        
        # Bind tools to LLM
        self.llm_with_tools = self.llm.bind_tools(self.tools)

        # Create the Graph
        self.graph = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(AgentState)

        # Node: Agent (Decides what to do)
        def agent_node(state):
            messages = state["messages"]
            response = self.llm_with_tools.invoke(messages)
            return {"messages": [response]}

        # Node: Tools (Executes tool calls)
        tool_node = ToolNode(self.tools)

        workflow.add_node("agent", agent_node)
        workflow.add_node("tools", tool_node)

        workflow.set_entry_point("agent")

        # Conditional Edge: Agent -> Tools (if tool_calls) OR End
        def should_continue(state):
            last_message = state["messages"][-1]
            if last_message.tool_calls:
                return "tools"
            return END

        workflow.add_conditional_edges(
            "agent",
            should_continue,
            ["tools", END]
        )

        # Edge: Tools -> Agent (Loop back)
        workflow.add_edge("tools", "agent")

        return workflow.compile()

    async def run(self, start_url: str):
        print(f"Starting quiz at: {start_url}")
        
        # Initial System Prompt
        system_prompt = f"""
        You are an expert autonomous data analysis agent solving a quiz.
        
        Your Goal:
        1. Navigate to the URL: {start_url}
        2. Read the page content to understand the question.
        3. If there are files (CSV, Images, etc.), download them using 'download_file'.
        4. Write Python code using 'python_repl' to solve the question accurately.
           - You have libraries like pandas, numpy, scipy, sklearn, pytesseract, cv2, etc. installed.
           - Always print the result in the python code to see it.
        5. Once you have the answer, format it as a JSON object:
           {{
             "email": "{self.email}",
             "secret": "{self.secret}",
             "url": "{start_url}",
             "answer": <YOUR_ANSWER>
           }}
           
        6. Finally, submit your answer by making a POST request to the submission URL found on the page (or 'https://tds-llm-analysis.s-anand.net/submit').
           You can use `requests.post` inside the python_repl to submit the answer yourself.
           
           Example Python code for submission:
           ```python
           import requests
           payload = {{ "email": "...", "secret": "...", "url": "...", "answer": ... }}
           r = requests.post("https://tds-llm-analysis.s-anand.net/submit", json=payload)
           print(r.text)
           ```
        
        7. If the submission is correct (response contains "correct": true), the response will contain the NEXT URL.
           In that case, proceed to the next URL and repeat the process.
           
        8. If you have finished all tasks or cannot proceed, output "DONE".
        """

        inputs = {
            "messages": [HumanMessage(content=system_prompt)],
            "email": self.email,
            "secret": self.secret,
            "current_url": start_url,
            "visited_urls": []
        }

        # Run the graph
        # Since we are inside an async function, we might want to use astream or invoke.
        # However, for this loop-based quiz, we might need a continuous loop until "DONE" or max steps.
        # But the prompt instructs the agent to handle the looping (finding next URL).
        # Actually, a single long conversation might hit context limits.
        # It's better if the Python code handles the loop or we return control.
        
        # Let's try running it as one continuous session for now.
        config = {"recursion_limit": 1000} # Allow many steps
        
        final_state = None
        async for output in self.graph.astream(inputs, config=config):
            for key, value in output.items():
                # Print last message for debugging
                if "messages" in value:
                    last_msg = value["messages"][-1]
                    if isinstance(last_msg, AIMessage):
                        content = last_msg.content
                        if isinstance(content, str):
                            agent_content = content.strip()
                        else:
                            agent_content = str(content)
                        
                        if agent_content:
                            print(f"Agent: {agent_content}")
                        else:
                            print(f"Agent: (no content)")
                        if last_msg.tool_calls:
                            print(f"  Tools: {last_msg.tool_calls}")
                    elif isinstance(last_msg, ToolMessage):
                        print(f"Tool Output: {last_msg.content}")

        return {"status": "completed", "details": "Agent finished execution."}