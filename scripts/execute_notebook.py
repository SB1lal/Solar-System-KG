"""
Executes `chatbot/Solar_System_GraphRAG_Chatbot.ipynb` in-place using nbclient
so the submitted notebook includes genuine, reproducible execution outputs
from Neo4j + Gemini 3.5 Flash-Lite.
"""

from pathlib import Path
import nbformat
from nbclient import NotebookClient

ROOT_DIR = Path(__file__).resolve().parent.parent
NB_PATH = ROOT_DIR / "chatbot" / "Solar_System_GraphRAG_Chatbot.ipynb"


def main() -> None:
    nb = nbformat.read(NB_PATH, as_version=4)
    client = NotebookClient(
        nb,
        timeout=300,
        kernel_name="python3",
        resources={"metadata": {"path": str(NB_PATH.parent)}},
    )
    print(f"Executing notebook: {NB_PATH}")
    client.execute()
    nbformat.write(nb, NB_PATH)
    print(f"Successfully executed and saved outputs to: {NB_PATH}")


if __name__ == "__main__":
    main()
