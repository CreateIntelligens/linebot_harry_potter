import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))
from dotenv import load_dotenv
import pandas as pd
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import create_engine, text
import psycopg2
from psycopg2 import pool
from pgvector.psycopg2 import register_vector
from pgvector.sqlalchemy import Vector
import numpy as np
import requests
from utils.openai_tool import get_embeddings
from logger import get_logger

logger = get_logger()
logger.info("db_tool loaded")

load_dotenv()

db_name = os.getenv("DB_NAME")
db_url = os.getenv("DB_URL")
db_user = os.getenv("DB_USER")
db_pass = os.getenv("DB_PWD")
db_port = os.getenv("DB_PORT")

sqlalchemy_db_conn_str = f"postgresql://{db_user}:{db_pass}@{db_url}:{db_port}/{db_name}"
logger.info(sqlalchemy_db_conn_str)
engine = create_engine(sqlalchemy_db_conn_str) # .47

psycopg2_conn_string = f"host={db_url} user={db_user} dbname={db_name} password={db_pass}"
postgreSQL_pool = pool.SimpleConnectionPool(1, 20, psycopg2_conn_string)
logger.info(f"postgreSQL pool: {postgreSQL_pool}")

def get_sqlalchemy_connection():
    with engine.connect() as conn:
        conn.execute(text('CREATE EXTENSION IF NOT EXISTS vector'))
        # conn.commit()
    conn = engine.connect()
    return conn


def get_psycopg2_connection():
    #-- Build a connection string from the variables
    if (postgreSQL_pool):
        logger.info("Connection pool created successfully")
    # Get a connection from the connection pool
    conn = postgreSQL_pool.getconn()
    try:
        cursor = conn.cursor()
        with conn.cursor() as cur:
            cur.execute('CREATE EXTENSION IF NOT EXISTS vector')
            conn.commit()
        register_vector(conn)    
    finally:
        # Put the connection back to the connection pool
        postgreSQL_pool.putconn(conn)
    return conn


def save2sql(df, table_name, method=None, schema=None):
    conn = get_sqlalchemy_connection()
    try:
        # logger.info(df.info())
        df.to_sql(table_name, con=conn, schema=schema, if_exists="append", index=False, method=method)
        # logger.info("upload success")
    except Exception as error:
        logger.info(f"upload failed: {error}")
    conn.close()

def save2db(df, conn, table_name, method=None, schema=None):
    try:
        # logger.info(df.info())
        df.to_sql(table_name, con=conn, schema=schema, if_exists="append", index=False, method=method)
        # logger.info("save2db success")
    except Exception as error:
        logger.info(f"save2db failed: {error}")

def upsert_ukey(table, conn, keys, data_iter):
    data = [dict(zip(keys, row)) for row in data_iter]
    insert_statement = insert(table.table).values(data)
    upsert_statement = insert_statement.on_conflict_do_update(
        constraint=f"{table.table.name}_ukey",
        set_={c.key: c for c in insert_statement.excluded},
    )
    conn.execute(upsert_statement)
    conn.close()

def query_embedding(query_string):
    '''
    embedding query 
    TODO: 先判斷情緒(positive / negative)，再決定 vector operator(<-> / <#>)
    '''
    conn = get_psycopg2_connection()
    logger.info(query_string)
    query_embedding = get_embeddings(query_string)
    embedding_array = np.array(query_embedding)

    cur = conn.cursor()
    cur.execute(f"SELECT answer FROM qa_bank order by question_embedding <-> %s limit 1", (embedding_array,))

    res = cur.fetchall()
    df = pd.DataFrame(res)

    return df

def query_embedding_sql(query_sql):
    '''
    embedding query 
    TODO: 先判斷情緒(positive / negative)，再決定 vector operator(<-> / <#>)
    '''
    conn = get_psycopg2_connection()
    logger.info(query_sql)
    # query_embedding = ot.get_embeddings(query_string)
    # embedding_array = np.array(query_embedding)

    cur = conn.cursor()
    if isinstance(query_sql, tuple):
        cur.execute(*query_sql)
    else:
        cur.execute(query_sql)
    res = cur.fetchall()
    # logger.info(f'query result type: {type(res)}, content: {res}')
    df = pd.DataFrame(res)
    return df

def sql_select_execute(sql):
    conn = get_sqlalchemy_connection()
    df = pd.read_sql(sql=text(sql), con=conn)
    return df

def query_all_default_questions():
    sql = "select question from qa_bank"
    df = sql_select_execute(sql)
    # extract the question column
    df = df['question']
    # df to list
    questions = df.values.tolist()
    return questions