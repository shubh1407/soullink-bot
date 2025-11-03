import logging

def setup_logger(filename="soulAI.log"):
    logger = logging.getLogger("SoulAI")
    logger.setLevel(logging.INFO)
    fh = logging.FileHandler(filename)
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    fh.setFormatter(formatter)
    if not logger.handlers:
        logger.addHandler(fh)
    return logger
