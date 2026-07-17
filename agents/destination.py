from tools.tavily_tool import tavily_search

def destination_researcher(state: dict) -> dict:

    destination = state.get("destination", "")
    days = state.get("days", 3)

    if not destination:
        return {
            **state,
            "destination_info": {
                "success": False,
                "error": "No destination specified."
            }
        }

    result = tavily_search(
        f"""
        travel guide {destination}
        top attractions
        things to do
        tourist places
        travel tips
        best time to visit
        local food
        culture
        """, max_results=5)

    if not result["success"]:
        return {**state,"destination_info": result}

    data = result["data"]

    destination_info = {
        "destination": destination,
        "days": days,
        "summary": data.get("answer", ""),
        "places": [],
    }

    for item in data.get("results", []):
        destination_info["places"].append({
            "title": item.get("title", ""),
            "content": item.get("content", ""),
            "url": item.get("url", ""),
            "score": item.get("score")
        })
        
    print(f"[Destination Researcher] Completed research for: {destination}")

    return {
        **state,
        "destination_info": destination_info
    }


if __name__ == "__main__":
    state = { "destination": "Paris", "days": 5}
    updated = destination_researcher(state)
    from pprint import pprint
    pprint(updated["destination_info"])


"""from tools.tavily_tool import tavily_search

def destination_researcher(state: dict) -> dict:
    destination = state.get("destination", "")
    days = state.get("days", 3)

    if not destination:
        return {**state, "destination_info": "No destination specified."}

    # Single combined search — halves Tavily latency vs two separate calls
    research = tavily_search(
        f"travel guide {destination} top attractions things to do tourist places, "
        f"travel tips best time to visit local food culture",
        max_results=5
    )

    destination_info = (
        f"=== Destination Research: {destination} ===\n\n"
        f"{research}"
    )
    
    print(f"[Destination Researcher] Completed research for: {destination}")

    return {**state, "destination_info": destination_info}

if __name__ == "main":
    # Example usage
    state = {
        "destination": "Paris",
        "days": 5
    }
    updated_state = destination_researcher(state)
    print(updated_state["destination_info"])"""