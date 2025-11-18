import requests
from flask import Flask, render_template, request

FDC_API_KEY = "ROtzYmBUAVUlazQv8ZRAlRjC43wowmfZZgjo9dNZ" 
FDC_API_BASE_URL = "https://api.nal.usda.gov/fdc/v1/foods/search"

app = Flask(__name__)

def search_food_data(query):

    if not query:
        return {"error": "Por favor, introduce un término de búsqueda."}
    
    params = {
        "api_key": FDC_API_KEY,
        "query": query,
        "pageSize": 10, 
        "dataType": ["Foundation", "SR Legacy"] 
    }
    
    try:
        response = requests.get(FDC_API_BASE_URL, params=params, timeout=10)
        response.raise_for_status() 
        data = response.json()
        
        results = []
        for food in data.get("foods", []):
            food_info = {
                "fdc_id": food.get("fdcId"),
                "description": food.get("description", "N/A"),
                "data_type": food.get("dataType", "N/A"),
                "nutrients": {} 
            }

            
            food_info["nutrients"]["energy"] = food_info["nutrients"].get("energy", "N/A")
            food_info["nutrients"]["protein"] = food_info["nutrients"].get("protein", "N/A")
            food_info["nutrients"]["fat"] = food_info["nutrients"].get("fat", "N/A")
            food_info["nutrients"]["carb"] = food_info["nutrients"].get("carb", "N/A")
            
            results.append(food_info)

        return {"results": results}

    except resp.status_code == 500:
        flash(f"Ocurrió un error :c")

@app.route("/", methods=["GET", "POST"])
def index():
    context = {
        "search_query": "",
        "results": None,
        "error_message": None,
        "searched": False 
    }

    if request.method == "POST":
        query = request.form.get("query", "").strip()
        context["search_query"] = query
        context["searched"] = True

        api_response = search_food_data(query)

        if "error" in api_response:
            context["error_message"] = api_response["error"]
        elif "results" in api_response:
            context["results"] = api_response["results"]

    return render_template("index.html", **context)

if __name__ == "__main__":
    app.run(debug=True)