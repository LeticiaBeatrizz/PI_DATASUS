import atexit
import os

from app import app
from app.services.StreamlitService import StreamlitService
from scripts.importar_json import garantir_banco
from scripts.importar_vacinacao import garantir_banco as garantir_banco_vacinacao


if __name__ == "__main__":
    # evita subir os apps Streamlit duas vezes por causa do reloader do Flask
    if os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        # cria o banco SQLite a partir dos JSONs se ele não existir ou estiver
        # desatualizado (precisa estar pronto antes dos painéis Streamlit subirem)
        garantir_banco()
        garantir_banco_vacinacao()
        StreamlitService.iniciar_apps()
        atexit.register(StreamlitService.encerrar_apps)

    app.run(debug=True)
