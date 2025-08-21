--
-- PostgreSQL database cluster dump
--

-- Started on 2024-11-11 18:46:48

SET default_transaction_read_only = off;

SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;

--
-- Roles
--

-- CREATE ROLE aicususer;
-- ALTER ROLE aicususer WITH SUPERUSER INHERIT CREATEROLE CREATEDB LOGIN REPLICATION BYPASSRLS;
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'aicususer') THEN
        CREATE ROLE "aicususer";
        ALTER ROLE "aicususer" WITH SUPERUSER INHERIT CREATEROLE CREATEDB LOGIN REPLICATION BYPASSRLS;
    END IF;
END
$$;

--
-- User Configurations
--








--
-- Databases
--

--
-- Database "template1" dump
--

\connect template1

--
-- PostgreSQL database dump
--

-- Dumped from database version 15.4
-- Dumped by pg_dump version 15.3

-- Started on 2024-11-11 18:46:48

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

-- Completed on 2024-11-11 18:46:49

--
-- PostgreSQL database dump complete
--

--
-- Database "ai_cus_srv" dump
--

--
-- PostgreSQL database dump
--

-- Dumped from database version 15.4
-- Dumped by pg_dump version 15.3

-- Started on 2024-11-11 18:46:49

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- TOC entry 3470 (class 1262 OID 16387)
-- Name: ai_cus_srv; Type: DATABASE; Schema: -; Owner: -
--
DROP DATABASE IF EXISTS "ai_cus_srv";

CREATE DATABASE ai_cus_srv WITH TEMPLATE = template0 ENCODING = 'UTF8' LOCALE_PROVIDER = libc LOCALE = 'en_US.utf8';


\connect ai_cus_srv

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- TOC entry 2 (class 3079 OID 16388)
-- Name: vector; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public;


--
-- TOC entry 3471 (class 0 OID 0)
-- Dependencies: 2
-- Name: EXTENSION vector; Type: COMMENT; Schema: -; Owner: -
--

COMMENT ON EXTENSION vector IS 'vector data type and ivfflat access method';


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 216 (class 1259 OID 46180)
-- Name: ec_product; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ec_product (
    id integer NOT NULL,
    product_id text NOT NULL,
    title text,
    description text,
    link text,
    keyword text[],
    is_online boolean,
    create_time timestamp without time zone DEFAULT now(),
    last_update timestamp without time zone DEFAULT now(),
    embedding public.vector
);


--
-- TOC entry 215 (class 1259 OID 46179)
-- Name: ec_product_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.ec_product_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 3472 (class 0 OID 0)
-- Dependencies: 215
-- Name: ec_product_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.ec_product_id_seq OWNED BY public.ec_product.id;


--
-- TOC entry 218 (class 1259 OID 46190)
-- Name: line_follower; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.line_follower (
    id integer NOT NULL,
    lineid text NOT NULL,
    create_date timestamp without time zone DEFAULT now() NOT NULL,
    picture_url character varying,
    display_name character varying,
    status_message character varying,
    language character varying,
    gender character varying,
    age integer,
    _updated timestamp without time zone DEFAULT now() NOT NULL
);


--
-- TOC entry 217 (class 1259 OID 46189)
-- Name: line_follower_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.line_follower_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 3473 (class 0 OID 0)
-- Dependencies: 217
-- Name: line_follower_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.line_follower_id_seq OWNED BY public.line_follower.id;


--
-- TOC entry 220 (class 1259 OID 46202)
-- Name: qa_bank; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.qa_bank (
    id integer NOT NULL,
    question text,
    answer text,
    question_embedding public.vector,
    answer_embedding public.vector,
    created timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    data_id character varying,
    qa_embedding public.vector,
    llm_adjust_qa text,
    qa_type character varying,
    question_keywords character varying[],
    answer_keywords character varying[]
);


--
-- TOC entry 3474 (class 0 OID 0)
-- Dependencies: 220
-- Name: TABLE qa_bank; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.qa_bank IS 'QA題庫';


--
-- TOC entry 219 (class 1259 OID 46201)
-- Name: qa_bank_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.qa_bank_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 3475 (class 0 OID 0)
-- Dependencies: 219
-- Name: qa_bank_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.qa_bank_id_seq OWNED BY public.qa_bank.id;


--
-- TOC entry 222 (class 1259 OID 46221)
-- Name: qa_history; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.qa_history (
    id integer NOT NULL,
    lineid text NOT NULL,
    input_text text,
    output_text text,
    send_method text NOT NULL,
    "timestamp" timestamp without time zone DEFAULT now() NOT NULL,
    promote_product text,
    embedding public.vector,
    spend_time real NOT NULL,
    input_text_keywords character varying[],
    material_id character varying,
    input_semantic_keyword character varying,
    source_ip character varying
);


--
-- TOC entry 3476 (class 0 OID 0)
-- Dependencies: 222
-- Name: COLUMN qa_history.send_method; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.qa_history.send_method IS 'reply(被動) or push(主動)';


--
-- TOC entry 3477 (class 0 OID 0)
-- Dependencies: 222
-- Name: COLUMN qa_history.spend_time; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.qa_history.spend_time IS '花費時間';


--
-- TOC entry 3478 (class 0 OID 0)
-- Dependencies: 222
-- Name: COLUMN qa_history.material_id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.qa_history.material_id IS '對應的素材id';


--
-- TOC entry 3479 (class 0 OID 0)
-- Dependencies: 222
-- Name: COLUMN qa_history.input_semantic_keyword; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.qa_history.input_semantic_keyword IS '指定的語意關鍵字';


--
-- TOC entry 221 (class 1259 OID 46220)
-- Name: qa_history_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.qa_history_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 3480 (class 0 OID 0)
-- Dependencies: 221
-- Name: qa_history_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.qa_history_id_seq OWNED BY public.qa_history.id;


--
-- TOC entry 224 (class 1259 OID 46231)
-- Name: qa_keywords; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.qa_keywords (
    id integer NOT NULL,
    keyword character varying NOT NULL,
    weight integer,
    pos character varying,
    embedding public.vector,
    created timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated timestamp without time zone NOT NULL
);


--
-- TOC entry 3481 (class 0 OID 0)
-- Dependencies: 224
-- Name: COLUMN qa_keywords.pos; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.qa_keywords.pos IS '詞性';


--
-- TOC entry 223 (class 1259 OID 46230)
-- Name: qa_keywords_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.qa_keywords_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 3482 (class 0 OID 0)
-- Dependencies: 223
-- Name: qa_keywords_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.qa_keywords_id_seq OWNED BY public.qa_keywords.id;


--
-- TOC entry 226 (class 1259 OID 46243)
-- Name: qa_setting; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.qa_setting (
    id integer NOT NULL,
    bot_name character varying,
    system_prompt text,
    default_response text,
    created timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL
);


--
-- TOC entry 3483 (class 0 OID 0)
-- Dependencies: 226
-- Name: TABLE qa_setting; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.qa_setting IS '智能客服設定';


--
-- TOC entry 225 (class 1259 OID 46242)
-- Name: qa_setting_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.qa_setting_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 3484 (class 0 OID 0)
-- Dependencies: 225
-- Name: qa_setting_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.qa_setting_id_seq OWNED BY public.qa_setting.id;


--
-- TOC entry 3296 (class 2604 OID 46183)
-- Name: ec_product id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ec_product ALTER COLUMN id SET DEFAULT nextval('public.ec_product_id_seq'::regclass);


--
-- TOC entry 3299 (class 2604 OID 46193)
-- Name: line_follower id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.line_follower ALTER COLUMN id SET DEFAULT nextval('public.line_follower_id_seq'::regclass);


--
-- TOC entry 3302 (class 2604 OID 46205)
-- Name: qa_bank id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.qa_bank ALTER COLUMN id SET DEFAULT nextval('public.qa_bank_id_seq'::regclass);


--
-- TOC entry 3304 (class 2604 OID 46224)
-- Name: qa_history id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.qa_history ALTER COLUMN id SET DEFAULT nextval('public.qa_history_id_seq'::regclass);


--
-- TOC entry 3306 (class 2604 OID 46234)
-- Name: qa_keywords id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.qa_keywords ALTER COLUMN id SET DEFAULT nextval('public.qa_keywords_id_seq'::regclass);


--
-- TOC entry 3308 (class 2604 OID 46246)
-- Name: qa_setting id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.qa_setting ALTER COLUMN id SET DEFAULT nextval('public.qa_setting_id_seq'::regclass);


--
-- TOC entry 3312 (class 2606 OID 46199)
-- Name: line_follower line_follower_ukey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.line_follower
    ADD CONSTRAINT line_follower_ukey UNIQUE (lineid);


--
-- TOC entry 3314 (class 2606 OID 46210)
-- Name: qa_bank qa_bank_pk; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.qa_bank
    ADD CONSTRAINT qa_bank_pk PRIMARY KEY (id);


--
-- TOC entry 3316 (class 2606 OID 46212)
-- Name: qa_bank qa_bank_ukey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.qa_bank
    ADD CONSTRAINT qa_bank_ukey UNIQUE (data_id);


--
-- TOC entry 3318 (class 2606 OID 46229)
-- Name: qa_history qa_history_pk; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.qa_history
    ADD CONSTRAINT qa_history_pk PRIMARY KEY (id);


--
-- TOC entry 3320 (class 2606 OID 46239)
-- Name: qa_keywords qa_keywords_pk; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.qa_keywords
    ADD CONSTRAINT qa_keywords_pk PRIMARY KEY (id);


--
-- TOC entry 3322 (class 2606 OID 46241)
-- Name: qa_keywords qa_keywords_ukey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.qa_keywords
    ADD CONSTRAINT qa_keywords_ukey UNIQUE (keyword);


--
-- TOC entry 3310 (class 1259 OID 46188)
-- Name: ec_product_keyword_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ec_product_keyword_idx ON public.ec_product USING btree (keyword);


-- Completed on 2024-11-11 18:46:50

--
-- PostgreSQL database dump complete
--

-- Completed on 2024-11-11 18:46:50

--
-- PostgreSQL database cluster dump complete
--

