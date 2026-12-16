import atexit
import os

from config import Config  # noqa: F401  (carrega o .env antes de ler as variáveis)
from app import app
from app.services.StreamlitService import StreamlitService


if __name__ == "__main__":
    # evita subir os apps Streamlit duas vezes por causa do reloader do Flask
    if os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        StreamlitService.iniciar_apps()
        atexit.register(StreamlitService.encerrar_apps)

    # Local: padrão (127.0.0.1, debug ligado). Servidor: defina FLASK_HOST=0.0.0.0
    # e FLASK_DEBUG=0 no .env (o modo debug não deve ficar ativo em produção).
    app.run(
        host=os.getenv("FLASK_HOST", "127.0.0.1"),
        port=int(os.getenv("FLASK_PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "1") == "1",
    )
