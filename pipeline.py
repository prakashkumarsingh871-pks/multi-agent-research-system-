from typing import Callable, Optional
from agent import build_reader_agent, build_search_agent, write_chain, critic_chain


def run_research_pipeline(
    topic: str,
    on_step: Optional[Callable[[int, str, str], None]] = None,
) -> dict:
    state = {}

    def notify(step: int, status: str, detail: str) -> None:
        if on_step is not None:
            on_step(step, status, detail)

    # step 1 - search agent
    notify(1, "running", "Search agent is querying web sources via Tavily.")
    print("\n" + "=" * 50)
    print("step 1- search agent is working ")
    print("=" * 50)

    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]
    })
    state["search_result"] = search_result["messages"][-1].text
    print("\n search result:\n", state["search_result"])
    notify(1, "completed", f"Collected {len(state['search_result'])} characters of search findings.")

    # step 2 - reader agent
    notify(2, "running", "Reader agent is selecting and scraping the top source.")
    print("\n" + "=" * 50)
    print("step 2- Reader agent is working")
    print("=" * 50)

    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        "messages": [(
            "user",
            f"Based on the following search result about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Result:\n{state['search_result'][:800]}"
        )]
    })
    state["scraped_content"] = reader_result["messages"][-1].text
    print("\nscraped content:\n", state["scraped_content"])
    notify(2, "completed", f"Extracted {len(state['scraped_content'])} characters of source content.")

    # step 3 - writer chain
    notify(3, "running", "Writer chain is drafting the structured research report.")
    print("\n" + "=" * 50)
    print("step 3- Writer is drafting the report ")
    print("=" * 50)

    research_combined = (
        f"SEARCH RESULT:\n{state['search_result']}\n\n"
        f"DETAILED SCRAPED CONTENT:\n{state['scraped_content']}"
    )

    state["report"] = write_chain.invoke({
        "topic": topic,
        "research_data": research_combined
    })
    print("\n Final report\n", state["report"])
    notify(3, "completed", f"Drafted report ({len(state['report'])} characters).")

    # step 4 - critic chain
    notify(4, "running", "Critic chain is evaluating accuracy, clarity, and structure.")
    state["feedback"] = critic_chain.invoke({
        "topic": topic,
        "research_data": research_combined,
        "report": state["report"]
    })
    print("\n critic report \n", state["feedback"])
    notify(4, "completed", "Quality evaluation completed.")

    return state

if __name__=="__main__":
    topic=input("\n Enter a research topic:")
    run_research_pipeline(topic)