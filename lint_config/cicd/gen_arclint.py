#!/usr/bin/python
# -*- coding: UTF-8 -*-
import json
import os
import logging
from logging.handlers import RotatingFileHandler

logger_level = logging.INFO

logger = logging.getLogger(__name__)
logger.setLevel(level=logger_level)
REAL_PATH = os.path.dirname(os.path.realpath(__file__))
rHandler = RotatingFileHandler(os.path.join(REAL_PATH, "log.txt"))
rHandler.setLevel(logger_level)
formatter = logging.Formatter(
    "%(asctime)s %(pathname)s func: %(funcName)s \
 line: %(lineno)s %(levelname)s - %(message)s",
    "%Y-%m-%d %H:%M:%S")
rHandler.setFormatter(formatter)

console = logging.StreamHandler()
console.setLevel(logger_level)
console.setFormatter(formatter)

logger.addHandler(rHandler)
logger.addHandler(console)

file_dir = os.path.dirname(os.path.dirname((os.path.abspath(__file__))))


def gen_arclint():
    lint_config_path = f"{file_dir}/lint"
    configs = dict()

    for lint in os.listdir(lint_config_path):
        language = lint.split('.')[0]
        language_config = f"{lint_config_path}/{lint}"
        with open(language_config, "r") as f:
            config = json.load(f)
        configs[language] = config
    parse_lint(configs)
    return "success"


def parse_lint(configs):
    data = {"linters": configs}
    with open(".arclint", "w") as file:
        json.dump(data, file)


if __name__ == "__main__":
    gen_arclint()
