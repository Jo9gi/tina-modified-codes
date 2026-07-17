from tools.hotel_tool import research_hotels
from dotenv import load_dotenv
load_dotenv()

def hotel_researcher(state: dict) -> dict:

    destination = state.get("destination", "")
    budget = state.get("budget", "mid-range")

    if not destination:

        return {
            **state,
            "hotel_info": {
                "success": False,
                "error": "No destination specified."
            }
        }

    result = research_hotels(
        city=destination,
        budget=budget
    )

    if not result["success"]:

        return {
            **state,
            "hotel_info": result
        }

    hotel_info = {
        "destination": destination,
        "budget": budget,
        "coordinates": result.get("coordinates"),
        "hotels": result.get("results", [])
    }

    print(f"[Hotel Researcher] Completed hotel search for: {destination}")

    return {
        **state,
        "hotel_info": hotel_info
    }


if __name__ == "__main__":

    state = {
        "destination": "Paris",
        "budget": "mid-range"
    }

    from pprint import pprint

    pprint(hotel_researcher(state)["hotel_info"])