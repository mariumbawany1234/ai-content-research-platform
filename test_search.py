"""Quick manual check for the Tavily-backed web search tool."""

from tools.web_search_tool import web_search


def main() -> None:
    results = web_search("latest AI healthcare trends")
    if not results:
        print("No search results returned (verify TAVILY_API_KEY in .env).")
        return

    for result in results:
        print("\nTITLE:")
        print(result["title"])
        print("URL:")
        print(result["url"])
        print("SUMMARY:")
        print(result["content"])


if __name__ == "__main__":
    main()
