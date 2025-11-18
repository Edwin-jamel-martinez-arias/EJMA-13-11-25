import requests
import os
from flask import Flask, render_template, request

FDC_API_KEY = "ROtzYmBUAVUlazQv8ZRAlRjC43wowmfZZgjo9dNZ" 
FDC_API_BASE_URL = "https://api.nal.usda.gov/fdc/v1/foods/search"

app = Flask(__name__)

def search_food_data(query):
    """
    Busca alimentos en la API de FoodData Central.
    """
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

            for nutrient in food.get("foodNutrients", []):
                name = nutrient.get("nutrientName", "").lower()
                amount = nutrient.get("value")
                unit = nutrient.get("unitName")

                if "energy" in name or "calor" in name:
                    food_info["nutrients"]["energy"] = f"{amount} {unit}"
                elif "protein" in name:
                    food_info["nutrients"]["protein"] = f"{amount} {unit}"
                elif "fat" in name and "total" in name:
                    food_info["nutrients"]["fat"] = f"{amount} {unit}"
                elif "carbohydrate" in name:
                    food_info["nutrients"]["carb"] = f"{amount} {unit}"
            
            food_info["nutrients"]["energy"] = food_info["nutrients"].get("energy", "N/A")
            food_info["nutrients"]["protein"] = food_info["nutrients"].get("protein", "N/A")
            food_info["nutrients"]["fat"] = food_info["nutrients"].get("fat", "N/A")
            food_info["nutrients"]["carb"] = food_info["nutrients"].get("carb", "N/A")
            
            results.append(food_info)

        return {"results": results}

    except requests.exceptions.HTTPError as errh:
        return {"error": f"Error HTTP: {errh}. Verifica tu clave API."}
    except requests.exceptions.ConnectionError as errc:
        return {"error": f"Error de Conexión: {errc}. Revisa tu conexión a internet."}
    except requests.exceptions.Timeout as errt:
        return {"error": f"Tiempo de Espera Agotado: {errt}. Inténtalo de nuevo."}
    except requests.exceptions.RequestException as err:
        return {"error": f"Error inesperado al hacer la petición: {err}"}
    except Exception as e:
        return {"error": f"Error interno del servidor: {e}"}


@app.route("/", methods=["GET", "POST"])
def index():
    """
    Ruta principal para la búsqueda de alimentos.
    Maneja la lógica de búsqueda y renderiza el template.
    """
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
    app.run(debug=True, port=8000)