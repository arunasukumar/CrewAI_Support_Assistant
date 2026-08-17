# Support AI --- CrewAI Multi-Agent Customer Support

A Streamlit-based customer support application powered by CrewAI. The
system uses three sequential agents to answer a user's question,
research it on the web, and record the interaction.

## Features

-   **Support Assistant** --- answers using the configured LLM's
    knowledge.
-   **Research Agent** --- searches the web using Serper.
-   **Entry Agent** --- records the query and both answers in
    `answers/answers.txt`.
-   Streamlit chat interface with conversation history.
-   Conversation search and new-conversation controls.
-   CrewAI memory disabled.
-   User-safe backend error handling.
-   Custom `SaveSupportEntryTool` for interaction logging.

## Architecture

``` text
User
  |
  v
Streamlit UI
  |
  v
run_support_assistant(query)
  |
  v
CrewAI Sequential Crew
  |
  +-- 1. Support Assistant --> LLM knowledge
  |
  +-- 2. Research Agent ----> Serper web search
  |
  +-- 3. Entry Agent --------> answers/answers.txt
```

The agents execute sequentially:

1.  Support Assistant
2.  Research Agent
3.  Entry Agent

## Project Structure

``` text
support-ai/
|
+-- app.py                  # CrewAI backend and agents
+-- streamlit_app.py        # Streamlit frontend
+-- .env                    # API keys - do not commit
+-- requirements.txt
+-- .gitignore
|
+-- answers/
    +-- answers.txt         # Saved support interactions
```

If your Streamlit file has a different filename, use that filename in
the `streamlit run` command.

## Requirements

-   Python 3.10+
-   OpenAI API key
-   Serper API key
-   Streamlit
-   CrewAI
-   CrewAI Tools
-   python-dotenv

## Installation

### 1. Create a virtual environment

``` bash
python3 -m venv venv
source venv/bin/activate
```

On Windows:

``` bash
venv\Scripts\activate
```

### 2. Install dependencies

``` bash
pip install -r requirements.txt
```

If you do not have a requirements file yet:

``` bash
pip install streamlit crewai crewai-tools python-dotenv
```

## Environment Variables

Create a `.env` file in the project root:

``` env
OPENAI_API_KEY=your_openai_api_key
SERPER_API_KEY=your_serper_api_key
```

Never commit `.env` to GitHub.

Recommended `.gitignore`:

``` gitignore
.env
venv/
__pycache__/
*.pyc
.streamlit/
```

## Run the Application

Start the Streamlit frontend:

``` bash
streamlit run streamlit_app.py
```

Then open the local URL shown by Streamlit, normally:

``` text
http://localhost:8501
```

## Run the CrewAI Backend Directly

`app.py` also contains a terminal test:

``` bash
python app.py
```

Enter a question when prompted. The terminal will display the Support
Assistant answer, the Research Agent answer, and the save confirmation.

## Agents

### 1. Support Assistant

**Role:** Customer Support Assistant

Answers the user's query using the LLM's own knowledge. It does not use
the web-search tool.

### 2. Research Agent

**Role:** Research Agent

Uses `SerperDevTool` to search the web and produces a concise researched
answer.

### 3. Entry Agent

**Role:** Entry Agent

Records:

-   User query
-   Support Assistant answer
-   Research Agent answer

The data is saved through `SaveSupportEntryTool`.

## Saved Output

Interactions are stored in:

``` text
answers/answers.txt
```

Each entry contains the query and both agent answers.

The `answers` directory is created automatically if it does not exist.

## CrewAI Configuration

The crew uses:

``` python
process=Process.sequential
```

and:

``` python
memory=False
```

The sequential process ensures the agents execute in order. CrewAI
memory is disabled intentionally so previous interactions are not
accumulated by CrewAI's memory system.

The Streamlit frontend maintains its own session-based conversation
history.

## Error Handling

CrewAI execution is wrapped in exception handling. If processing fails,
the backend returns a safe message:

``` text
Unable to process the query right now. Please try again.
```

The raw CrewAI, OpenAI, or Serper traceback is not shown to the user.

The Streamlit frontend also handles backend/import failures without
exposing technical errors in the chat UI.

## Conversation History

The frontend stores conversations in Streamlit session state:

``` python
st.session_state.conversations
```

Each conversation contains:

-   Title
-   Messages
-   Creation time

The sidebar supports:

-   New Conversation
-   Conversation search
-   Opening previous conversations

The current UI conversation history is session-based and is not stored
in a database.

Permanent interaction logging is handled separately through:

``` text
answers/answers.txt
```

## Custom Save Tool

The project defines:

``` python
class SaveSupportEntryTool(BaseTool)
```

with the tool name:

``` text
save_support_entry
```

Its job is to append the query and both agent answers to
`answers/answers.txt`.

## LLM

The current backend configuration uses:

``` python
LLM(
    model="openai/gpt-4o-mini",
    api_key=OPENAI_API_KEY
)
```

If you change the model, ensure it is supported by your installed
CrewAI/OpenAI configuration.

## Troubleshooting

### `OPENAI_API_KEY is missing from .env`

Check that `.env` exists in the project root:

``` env
OPENAI_API_KEY=your_openai_api_key
```

### `SERPER_API_KEY is missing from .env`

Add:

``` env
SERPER_API_KEY=your_serper_api_key
```

### Streamlit starts but the backend is not connected

The frontend contains a fallback import handler so the UI can still load
if `app.py` cannot be imported.

Check the terminal running Streamlit for the actual
backend/import/configuration problem.

### Web research is not working

Check:

-   `SERPER_API_KEY`
-   Internet connectivity
-   `crewai-tools` installation
-   Serper configuration

### Answers are not being saved

Make sure the application can create and write to:

``` text
answers/answers.txt
```

### HTML appears as code in Streamlit

The frontend uses a `render()` helper with `textwrap.dedent()` so HTML
does not become a Markdown code block because of Python indentation.

Use the existing `render()` helper when adding HTML UI sections.

## Security

Never place API keys directly in source code.

Do not commit:

``` text
.env
```

Do not expose raw backend exceptions to users.

For production deployment, consider adding authentication, access
control, structured logging, and a proper database instead of a local
text file.

## Future Improvements

-   Persistent database for conversations
-   Authentication
-   Conversation rename/delete
-   Streaming responses
-   Web-source citations in the Research Agent output
-   Structured logging
-   Admin dashboard
-   Production deployment
-   Human handoff for complex support requests
-   RAG for company-specific knowledge
-   Additional specialized support agents

## Quick Start

``` bash
git clone <your-repository-url>
cd <your-project-folder>

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt

# Create .env:
# OPENAI_API_KEY=...
# SERPER_API_KEY=...

streamlit run streamlit_app.py
```

## Summary

Support AI demonstrates a simple sequential multi-agent architecture
with CrewAI:

``` text
Question
   |
   v
Support Assistant
   |
   v
Research Agent
   |
   v
Entry Agent
   |
   v
answers/answers.txt
```

Streamlit provides the user interface, while CrewAI coordinates the
three agents and their tasks.
