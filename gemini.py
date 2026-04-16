from google import genai
import dotenv
import os

# 503 alta demanda

dotenv.load_dotenv()

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

def conectar_y_ejecutar_gemini(descripcion_tarea) -> str:
    prompt = f'''
    Necesito que me des elementos para una "to do list" sin descripción alguna para un proyecto.
    Sin envabezados, solo los elementos.
    Un elemento por línea.
    A veces serán tareas, a veces serán ingredientes, a veces serán componentes, etc.
    El proyecto es: {descripcion_tarea}.
    '''
    client = genai.Client()
    
    response = client.models.generate_content(
        model='gemini-2.5-flash-lite',
        contents=prompt
    )

    return response.text

if __name__ == "__main__":
    # Ejemplo de uso
    prompt_ejemplo = "pequeño proyecto en flask / python"
    try:
        resultado = conectar_y_ejecutar_gemini(prompt_ejemplo)
        print("Resultado de la API de Gemini:")
        print(resultado)
    except ValueError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"Ocurrió un error inesperado: {e}")
