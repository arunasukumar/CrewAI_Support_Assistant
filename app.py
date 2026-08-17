import os
from dotenv import load_dotenv

from crewai import Agent, Task, Crew, Process
from crewai.llm import LLM
from crewai_tools import SerperDevTool
from crewai.tools import BaseTool


# ============================================================
# ENVIRONMENT
# ============================================================

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SERPER_API_KEY = os.getenv("SERPER_API_KEY")

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is missing from .env")

if not SERPER_API_KEY:
    raise ValueError("SERPER_API_KEY is missing from .env")


# ============================================================
# LLM
# ============================================================

llm = LLM(
    model="openai/gpt-4o-mini",
    api_key=OPENAI_API_KEY
)


# ============================================================
# WEB SEARCH TOOL
# ============================================================

search_tool = SerperDevTool()


# ============================================================
# ENTRY SAVE TOOL
# ============================================================

class SaveSupportEntryTool(BaseTool):

    name: str = "save_support_entry"

    description: str = (
        "Save the user's query and the answers from the "
        "first two agents into answers/answers.txt."
    )

    def _run(
        self,
        query: str,
        answer_1: str,
        answer_2: str
    ) -> str:

        os.makedirs("answers", exist_ok=True)

        file_path = "answers/answers.txt"

        with open(
            file_path,
            "a",
            encoding="utf-8"
        ) as file:

            file.write("\n")
            file.write("=" * 60 + "\n")
            file.write("CUSTOMER SUPPORT ENTRY\n")
            file.write("=" * 60 + "\n\n")

            file.write("QUERY:\n")
            file.write(query)
            file.write("\n\n")

            file.write("ASSISTANT ANSWER:\n")
            file.write(answer_1)
            file.write("\n\n")

            file.write("WEB SEARCH ANSWER:\n")
            file.write(answer_2)
            file.write("\n\n")

            file.write("=" * 60 + "\n")

        return "Saved successfully"


save_entry_tool = SaveSupportEntryTool()


# ============================================================
# AGENT 1 — SUPPORT ASSISTANT
# ============================================================

assistant = Agent(

    role="Customer Support Assistant",

    goal=(
        "Answer the user's query clearly and concisely "
        "using your own knowledge."
    ),

    backstory=(
        "You are a helpful customer support assistant. "
        "Answer questions using your own knowledge. "
        "Do not use web search. "
        "Keep the answer concise and useful."
    ),

    llm=llm,

    verbose=False
)


# ============================================================
# AGENT 2 — RESEARCH AGENT
# ============================================================

web_search_assistant = Agent(

    role="Research Agent",

    goal=(
        "Research the user's query using web search "
        "and provide a concise and accurate answer."
    ),

    backstory=(
        "You are a research-focused customer support assistant. "
        "Use the web search tool to find relevant information. "
        "Keep the answer concise and useful."
    ),

    tools=[search_tool],

    llm=llm,

    verbose=False
)


# ============================================================
# AGENT 3 — ENTRY AGENT
# ============================================================

entry_agent = Agent(

    role="Entry Agent",

    goal=(
        "Record the user's query and the answers from "
        "the first two agents."
    ),

    backstory=(
        "You maintain customer support records. "
        "Save the original query and both agent answers "
        "accurately using the provided tool."
    ),

    tools=[save_entry_tool],

    llm=llm,

    verbose=False
)


# ============================================================
# TASK 1
# ============================================================

assistant_task = Task(

    description=(
        "Answer this user query:\n\n"
        "{query}\n\n"
        "Use your own knowledge only. "
        "Do not use web search. "
        "Give a clear and concise answer."
    ),

    expected_output=(
        "A clear and concise answer to the user's query."
    ),

    agent=assistant
)


# ============================================================
# TASK 2
# ============================================================

web_search_task = Task(

    description=(
        "Research this user query using the web search tool:\n\n"
        "{query}\n\n"
        "Use the search results to provide an accurate answer. "
        "Give a clear and concise answer."
    ),

    expected_output=(
        "A concise web-researched answer."
    ),

    agent=web_search_assistant
)


# ============================================================
# TASK 3
# ============================================================

entry_task = Task(

    description=(
        "Save the following customer support interaction.\n\n"

        "USER QUERY:\n"
        "{query}\n\n"

        "ANSWER FROM SUPPORT ASSISTANT:\n"
        "{assistant_task.output}\n\n"

        "ANSWER FROM RESEARCH AGENT:\n"
        "{web_search_task.output}\n\n"

        "Use the save_support_entry tool."
    ),

    expected_output=(
        "Confirmation that the customer support interaction "
        "was recorded."
    ),

    agent=entry_agent
)


# ============================================================
# CREW
# ============================================================

crew = Crew(

    agents=[
        assistant,
        web_search_assistant,
        entry_agent
    ],

    tasks=[
        assistant_task,
        web_search_task,
        entry_task
    ],

    process=Process.sequential,

    # IMPORTANT:
    # CrewAI memory is disabled.
    # This prevents answers/errors/tool output from
    # accumulating in CrewAI memory.
    memory=False,

    # Prevent CrewAI execution logs from appearing.
    verbose=False
)


# ============================================================
# STREAMLIT FUNCTION
# ============================================================

def run_support_assistant(query):

    query = str(query).strip()

    if not query:
        return "", "", "Please enter a question."

    try:

        result = crew.kickoff(
            inputs={
                "query": query
            }
        )

        # Get outputs directly from completed tasks.
        answer_1 = ""

        answer_2 = ""

        if result and hasattr(result, "tasks_output"):

            outputs = result.tasks_output

            if len(outputs) >= 1:
                answer_1 = str(outputs[0].raw)

            if len(outputs) >= 2:
                answer_2 = str(outputs[1].raw)

        # Fallback
        if not answer_1:
            answer_1 = str(assistant_task.output)

        if not answer_2:
            answer_2 = str(web_search_task.output)

        return answer_1, answer_2, ""

    except Exception as e:

        # Do NOT return the technical error to the UI.
        # This prevents ugly CrewAI/HTML/error output.
        return (
            "",
            "",
            "Unable to process the query right now. "
            "Please try again."
        )


# ============================================================
# DIRECT TERMINAL TEST
# ============================================================

if __name__ == "__main__":

    question = input("\nEnter your question: ").strip()

    if question:

        answer_1, answer_2, error = run_support_assistant(question)

        if error:

            print("\n" + error)

        else:

            print("\n")
            print("=" * 60)
            print("SUPPORT ASSISTANT")
            print("=" * 60)
            print(answer_1)

            print("\n")
            print("=" * 60)
            print("RESEARCH AGENT")
            print("=" * 60)
            print(answer_2)

            print("\nSaved to: answers/answers.txt")