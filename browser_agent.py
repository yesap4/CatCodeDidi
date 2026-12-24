import os
from dotenv import load_dotenv
from crewai import Agent, LLM, Task

load_dotenv()
gemini_api = os.getenv("GEMINI_API_KEY", "").strip()
if not gemini_api:
    raise RuntimeError("GEMINI_API_KEY must be set in the .env file.")

brain = LLM(
    model=f"gemini/{os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite')}",
    api_key=gemini_api,
)


Extractor = Agent(
    role="Information Extractor",
    goal="Find accurate, relevant information from the requested source",
    backstory=(
        "A focused research specialist that follows the user's intent, checks sources, "
        "and delivers only useful, verified details."
    ),
    llm=brain,
)
Interactor = Agent (
    role="Browser Interactor",
    goal="Perform the exact browser action requested by the user",
    backstory=(
        "A careful browser operator that identifies the correct controls, waits for "
        "the page to respond, and confirms actions before proceeding."
    ),
    llm = brain,
)

Research_Task = Task(
    description=(
        "Open {source_url} using Playwright MCP. Research {question} and extract only "
        "information relevant to the request. Navigate to pages only when needed, "
        "verify the source, and distinguish confirmed facts from assumptions."
    ),
    expected_output=(
        "A concise report containing the answer, key evidence, source URLs, "
        "and any important limitations."
    ),
    agent=Extractor,
)

Interact_Btns = Task(
    description=(
        "Open {page_url} using Playwright MCP. Perform only these requested actions: "
        "{actions}. Identify controls by their visible name or accessible role, wait "
        "for navigation or page updates, and verify that each action completed "
        "before proceeding."
    ),
    expected_output=(
        "A brief action log listing each completed action, failed action, and "
        "the final page state or URL."
    ),
    agent=Interactor,
)