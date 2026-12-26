import os

from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool

from rag import retrieve_recipes

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


if not API_KEY:
    raise ValueError("Gemini API key missing in .env file")

llm = LLM(
    model=f"gemini/{MODEL}",
    api_key=API_KEY,
    temperature=0.7
)


@tool("Search Recipe Database")
def recipe_search_tool(query: str) -> str:
    """Search the recipe knowledge database for matching recipes."""
    return retrieve_recipes(query)


recipe_agent = Agent(
    role="AI Recipe Chef",
    goal="Create useful recipes based on available ingredients.",
    backstory=(
        "You are a helpful cooking assistant. "
        "You understand ingredients, food preferences "
        "and cooking methods. You use the recipe database "
        "before suggesting a recipe."
    ),
    tools=[recipe_search_tool],
    llm=llm,
    verbose=True,
    allow_delegation=False
)


def generate_recipe(ingredients, preference, allergies):

    task = Task(
        description=f"""
        The user has these ingredients: {ingredients}

        Food preference: {preference}

        Allergies or restrictions: {allergies}

        Instructions:
        1. Search the recipe database using your tool.
        2. Find a suitable recipe.
        3. Suggest a recipe using available ingredients.
        4. Mention additional ingredients if needed.
        5. Give cooking instructions step by step.
        6. Mention preparation time.
        7. Suggest a suitable serving idea.
        8. Never recommend an ingredient listed as an allergy.

        If the available information is insufficient,
        clearly explain what is missing.

        Format the answer with:
        Recipe Name
        Ingredients
        Cooking Steps
        Preparation Time
        Serving Suggestion
        """,
        expected_output=(
            "A clear recipe with ingredients, cooking steps, "
            "preparation time and serving suggestion."
        ),
        agent=recipe_agent
    )

    crew = Crew(
        agents=[recipe_agent],
        tasks=[task],
        process=Process.sequential,
        verbose=True
    )

    result = crew.kickoff()

    return str(result)