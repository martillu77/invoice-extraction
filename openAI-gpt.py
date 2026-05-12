from openai import OpenAI, RateLimitError
import os
import time


# Inicialitza el client amb la teva clau API
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("No s'ha trobat la variable d'entorn OPENAI_API_KEY")
    
client = OpenAI(api_key=api_key)
#print(client.models.list())  # Llista els models disponibles

# role: Defineix qui envia el missatge. Els valors possibles són:
#
#"system": Missatge del sistema (per donar instruccions globals al model, com "Actua com un expert en Python").
#"user": Missatge de l'usuari (la teva pregunta o entrada).
#"assistant": Missatge del model (resposta prèvia del bot).

while True:
    try:
# Exemple: Fer una crida a l'API de ChatGPT
        response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        #model="gpt-4.1-mini"
        messages=[
            {"role": "user", "content": "Hola, com estàs?"}
        ]
        )

        print(response.choices[0].message.content)
        break
    except RateLimitError as e:
        print(f"Error de quota: {e}. Esperant 60 segons...")
        time.sleep(60)  # Espera 1 minut
    except Exception as e:
        print(f"Error inesperat: {e}")
        break
