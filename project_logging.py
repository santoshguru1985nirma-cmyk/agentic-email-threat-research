import logging

from logging.handlers import RotatingFileHandler

from config import LOG_LEVEL, LOG_FILE


def setup_logger():

    logger = logging.getLogger(
        "email_threat_agent"
    )

    level = getattr(
        logging,
        LOG_LEVEL,
        logging.INFO
    )

    if not isinstance(level, int):
        level = logging.INFO

    logger.setLevel(level)

    logger.propagate = False

    # Prevent duplicate handlers
    if logger.handlers:

        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    # Console logging
    console_handler = logging.StreamHandler()

    console_handler.setFormatter(formatter)

    logger.addHandler(console_handler)


    # File logging
    try:

        LOG_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        file_handler = RotatingFileHandler(
            LOG_FILE,
            maxBytes=1024 * 1024,
            backupCount=3,
            encoding="utf-8"
        )

        file_handler.setFormatter(formatter)

        logger.addHandler(file_handler)

    except OSError:

        logger.warning(
            "File logging unavailable. "
            "Using console logging only."
        )

    return logger


logger = setup_logger()