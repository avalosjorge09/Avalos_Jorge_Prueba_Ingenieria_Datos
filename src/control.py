import logging
from pathlib import Path

def configurar_logging():

    Path("logs").mkdir(
        parents=True,
        exist_ok=True
    )

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(
                "logs/etl.log",
                encoding="utf-8"
            ),
            logging.StreamHandler()
        ]
    )