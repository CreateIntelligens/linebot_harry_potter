import logging
import logging.config
import os

def setup_logger():
    #-- use absolute path to avoid FileNotFoundError
    absolute_path = os.path.abspath(__file__)
    #-- get the directory name
    dir_name = os.path.dirname(absolute_path)
    #-- get the logging configuration file
    logging_conf_path = os.path.join(dir_name, 'logging.conf')
    logging.config.fileConfig(logging_conf_path)

def get_logger(name='root'):
    return logging.getLogger(name)

setup_logger()
