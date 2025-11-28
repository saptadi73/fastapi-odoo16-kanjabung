import logging
import logging.config


def get_logger(name, level=logging.DEBUG) -> logging.Logger:
    logging.config.fileConfig('logging.conf')
    logger = logging.getLogger(__name__)
    return logger