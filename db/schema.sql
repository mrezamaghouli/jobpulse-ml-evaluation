--
-- PostgreSQL database dump
--

\restrict ylCjExkDL4FPtbdrKwo0Q1Segfg1GEC1u0pgT6Y6d35xf4k1iot2hYzsaMmZ7Sd

-- Dumped from database version 16.16
-- Dumped by pg_dump version 16.16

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

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: collector_runs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.collector_runs (
    id integer NOT NULL,
    provider text NOT NULL,
    keywords text,
    location text,
    started_at timestamp with time zone DEFAULT now() NOT NULL,
    finished_at timestamp with time zone,
    status text DEFAULT 'running'::text NOT NULL,
    raw_jobs_count integer DEFAULT 0,
    added_count integer DEFAULT 0,
    skipped_duplicate_count integer DEFAULT 0,
    skipped_non_linkedin_count integer DEFAULT 0,
    skipped_invalid_count integer DEFAULT 0,
    error_message text,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: collector_runs_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.collector_runs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: collector_runs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.collector_runs_id_seq OWNED BY public.collector_runs.id;


--
-- Name: companies; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.companies (
    id integer NOT NULL,
    linkedin_company_url text,
    name text,
    logo_url text,
    website_url text,
    industry text,
    company_size text,
    headquarters text,
    about text,
    last_enriched_at timestamp without time zone,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


--
-- Name: companies_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.companies_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: companies_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.companies_id_seq OWNED BY public.companies.id;


--
-- Name: job_search_demand_queue; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.job_search_demand_queue (
    id integer NOT NULL,
    raw_query text NOT NULL,
    normalized_query text NOT NULL,
    job_family text,
    filters_json jsonb DEFAULT '{}'::jsonb,
    search_count integer DEFAULT 1,
    zero_result_count integer DEFAULT 0,
    low_result_count integer DEFAULT 0,
    last_result_count integer DEFAULT 0,
    priority_score numeric DEFAULT 0,
    status text DEFAULT 'pending'::text,
    first_seen_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    last_seen_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    locked_at timestamp without time zone,
    last_collected_at timestamp without time zone,
    fail_count integer DEFAULT 0,
    last_error text
);


--
-- Name: job_search_demand_queue_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.job_search_demand_queue_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: job_search_demand_queue_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.job_search_demand_queue_id_seq OWNED BY public.job_search_demand_queue.id;


--
-- Name: job_search_embeddings; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.job_search_embeddings (
    job_id integer NOT NULL,
    model_name text NOT NULL,
    text_hash text NOT NULL,
    embedding_json jsonb NOT NULL,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


--
-- Name: job_search_events; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.job_search_events (
    id integer NOT NULL,
    raw_query text,
    normalized_query text,
    filters_json jsonb DEFAULT '{}'::jsonb,
    result_count integer DEFAULT 0,
    search_mode text,
    searched_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


--
-- Name: job_search_events_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.job_search_events_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: job_search_events_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.job_search_events_id_seq OWNED BY public.job_search_events.id;


--
-- Name: jobs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.jobs (
    id integer NOT NULL,
    linkedin_job_id text,
    title text NOT NULL,
    company text NOT NULL,
    company_linkedin_url text,
    location text NOT NULL,
    remote boolean DEFAULT false NOT NULL,
    job_type text,
    seniority text,
    salary_min integer,
    salary_max integer,
    currency text,
    source text NOT NULL,
    job_url text NOT NULL,
    poster_name text,
    poster_title text,
    poster_profile_url text,
    date_posted text,
    company_id integer,
    company_logo_url text,
    job_description text,
    job_about text,
    work_mode character varying(50),
    date_posted_text text,
    date_posted_at timestamp without time zone,
    apply_type character varying(50) DEFAULT 'unknown'::character varying,
    apply_url text,
    apply_label character varying(100),
    first_seen_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    last_seen_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    is_active boolean DEFAULT true,
    inactive_at timestamp without time zone,
    inactive_reason text,
    archived_at timestamp without time zone,
    deleted_at timestamp without time zone
);


--
-- Name: jobs_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.jobs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: jobs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.jobs_id_seq OWNED BY public.jobs.id;


--
-- Name: linkedin_collection_targets; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.linkedin_collection_targets (
    id integer NOT NULL,
    target_query text NOT NULL,
    normalized_query text NOT NULL,
    job_family text,
    location text,
    work_mode text,
    demand_score numeric DEFAULT 0,
    inventory_score numeric DEFAULT 0,
    zero_result_score numeric DEFAULT 0,
    priority_score numeric DEFAULT 0,
    demand_percentile numeric DEFAULT 0,
    status text DEFAULT 'active'::text,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


--
-- Name: linkedin_collection_targets_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.linkedin_collection_targets_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: linkedin_collection_targets_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.linkedin_collection_targets_id_seq OWNED BY public.linkedin_collection_targets.id;


--
-- Name: linkedin_query_runs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.linkedin_query_runs (
    id integer NOT NULL,
    query_signature text NOT NULL,
    category text,
    keywords text,
    location text,
    work_mode text,
    lookback_days integer,
    status text DEFAULT 'unknown'::text NOT NULL,
    started_at timestamp without time zone,
    finished_at timestamp without time zone,
    duration_seconds numeric,
    jobs_before integer,
    jobs_after integer,
    jobs_delta integer,
    failed_queries integer DEFAULT 0,
    profile_level integer,
    profile_name text,
    error text,
    log_file text,
    created_at timestamp without time zone DEFAULT CURRENT_TIMESTAMP
);


--
-- Name: linkedin_query_runs_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.linkedin_query_runs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: linkedin_query_runs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.linkedin_query_runs_id_seq OWNED BY public.linkedin_query_runs.id;


--
-- Name: collector_runs id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.collector_runs ALTER COLUMN id SET DEFAULT nextval('public.collector_runs_id_seq'::regclass);


--
-- Name: companies id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.companies ALTER COLUMN id SET DEFAULT nextval('public.companies_id_seq'::regclass);


--
-- Name: job_search_demand_queue id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.job_search_demand_queue ALTER COLUMN id SET DEFAULT nextval('public.job_search_demand_queue_id_seq'::regclass);


--
-- Name: job_search_events id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.job_search_events ALTER COLUMN id SET DEFAULT nextval('public.job_search_events_id_seq'::regclass);


--
-- Name: jobs id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.jobs ALTER COLUMN id SET DEFAULT nextval('public.jobs_id_seq'::regclass);


--
-- Name: linkedin_collection_targets id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.linkedin_collection_targets ALTER COLUMN id SET DEFAULT nextval('public.linkedin_collection_targets_id_seq'::regclass);


--
-- Name: linkedin_query_runs id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.linkedin_query_runs ALTER COLUMN id SET DEFAULT nextval('public.linkedin_query_runs_id_seq'::regclass);


--
-- Name: collector_runs collector_runs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.collector_runs
    ADD CONSTRAINT collector_runs_pkey PRIMARY KEY (id);


--
-- Name: companies companies_linkedin_company_url_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.companies
    ADD CONSTRAINT companies_linkedin_company_url_key UNIQUE (linkedin_company_url);


--
-- Name: companies companies_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.companies
    ADD CONSTRAINT companies_pkey PRIMARY KEY (id);


--
-- Name: job_search_demand_queue job_search_demand_queue_normalized_query_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.job_search_demand_queue
    ADD CONSTRAINT job_search_demand_queue_normalized_query_key UNIQUE (normalized_query);


--
-- Name: job_search_demand_queue job_search_demand_queue_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.job_search_demand_queue
    ADD CONSTRAINT job_search_demand_queue_pkey PRIMARY KEY (id);


--
-- Name: job_search_embeddings job_search_embeddings_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.job_search_embeddings
    ADD CONSTRAINT job_search_embeddings_pkey PRIMARY KEY (job_id);


--
-- Name: job_search_events job_search_events_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.job_search_events
    ADD CONSTRAINT job_search_events_pkey PRIMARY KEY (id);


--
-- Name: jobs jobs_job_url_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.jobs
    ADD CONSTRAINT jobs_job_url_key UNIQUE (job_url);


--
-- Name: jobs jobs_linkedin_job_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.jobs
    ADD CONSTRAINT jobs_linkedin_job_id_key UNIQUE (linkedin_job_id);


--
-- Name: jobs jobs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.jobs
    ADD CONSTRAINT jobs_pkey PRIMARY KEY (id);


--
-- Name: linkedin_collection_targets linkedin_collection_targets_normalized_query_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.linkedin_collection_targets
    ADD CONSTRAINT linkedin_collection_targets_normalized_query_key UNIQUE (normalized_query);


--
-- Name: linkedin_collection_targets linkedin_collection_targets_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.linkedin_collection_targets
    ADD CONSTRAINT linkedin_collection_targets_pkey PRIMARY KEY (id);


--
-- Name: linkedin_query_runs linkedin_query_runs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.linkedin_query_runs
    ADD CONSTRAINT linkedin_query_runs_pkey PRIMARY KEY (id);


--
-- Name: idx_collector_runs_provider; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_collector_runs_provider ON public.collector_runs USING btree (provider);


--
-- Name: idx_collector_runs_started_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_collector_runs_started_at ON public.collector_runs USING btree (started_at DESC);


--
-- Name: idx_companies_last_enriched_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_companies_last_enriched_at ON public.companies USING btree (last_enriched_at);


--
-- Name: idx_companies_linkedin_company_url; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_companies_linkedin_company_url ON public.companies USING btree (linkedin_company_url);


--
-- Name: idx_companies_linkedin_url; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_companies_linkedin_url ON public.companies USING btree (linkedin_company_url);


--
-- Name: idx_companies_name; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_companies_name ON public.companies USING btree (name);


--
-- Name: idx_job_search_demand_status_priority; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_job_search_demand_status_priority ON public.job_search_demand_queue USING btree (status, priority_score DESC, last_seen_at DESC);


--
-- Name: idx_job_search_embeddings_model; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_job_search_embeddings_model ON public.job_search_embeddings USING btree (model_name);


--
-- Name: idx_job_search_embeddings_updated_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_job_search_embeddings_updated_at ON public.job_search_embeddings USING btree (updated_at);


--
-- Name: idx_job_search_events_normalized_query; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_job_search_events_normalized_query ON public.job_search_events USING btree (normalized_query);


--
-- Name: idx_job_search_events_searched_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_job_search_events_searched_at ON public.job_search_events USING btree (searched_at);


--
-- Name: idx_jobs_apply_type; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_apply_type ON public.jobs USING btree (apply_type);


--
-- Name: idx_jobs_archived_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_archived_at ON public.jobs USING btree (archived_at);


--
-- Name: idx_jobs_company; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_company ON public.jobs USING btree (company);


--
-- Name: idx_jobs_company_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_company_id ON public.jobs USING btree (company_id);


--
-- Name: idx_jobs_date_posted; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_date_posted ON public.jobs USING btree (date_posted);


--
-- Name: idx_jobs_date_posted_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_date_posted_at ON public.jobs USING btree (date_posted_at);


--
-- Name: idx_jobs_deleted_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_deleted_at ON public.jobs USING btree (deleted_at);


--
-- Name: idx_jobs_first_seen_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_first_seen_at ON public.jobs USING btree (first_seen_at);


--
-- Name: idx_jobs_inactive_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_inactive_at ON public.jobs USING btree (inactive_at);


--
-- Name: idx_jobs_is_active; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_is_active ON public.jobs USING btree (is_active);


--
-- Name: idx_jobs_job_type; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_job_type ON public.jobs USING btree (job_type);


--
-- Name: idx_jobs_job_url; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_job_url ON public.jobs USING btree (job_url);


--
-- Name: idx_jobs_last_seen_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_last_seen_at ON public.jobs USING btree (last_seen_at);


--
-- Name: idx_jobs_linkedin_job_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_linkedin_job_id ON public.jobs USING btree (linkedin_job_id);


--
-- Name: idx_jobs_location; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_location ON public.jobs USING btree (location);


--
-- Name: idx_jobs_remote; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_remote ON public.jobs USING btree (remote);


--
-- Name: idx_jobs_salary_max; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_salary_max ON public.jobs USING btree (salary_max);


--
-- Name: idx_jobs_salary_min; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_salary_min ON public.jobs USING btree (salary_min);


--
-- Name: idx_jobs_seniority; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_seniority ON public.jobs USING btree (seniority);


--
-- Name: idx_jobs_source; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_source ON public.jobs USING btree (source);


--
-- Name: idx_jobs_title; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_title ON public.jobs USING btree (title);


--
-- Name: idx_jobs_work_mode; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_jobs_work_mode ON public.jobs USING btree (work_mode);


--
-- Name: idx_linkedin_collection_targets_priority; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_linkedin_collection_targets_priority ON public.linkedin_collection_targets USING btree (status, priority_score DESC);


--
-- Name: idx_linkedin_query_runs_category; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_linkedin_query_runs_category ON public.linkedin_query_runs USING btree (category);


--
-- Name: idx_linkedin_query_runs_location; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_linkedin_query_runs_location ON public.linkedin_query_runs USING btree (location);


--
-- Name: idx_linkedin_query_runs_signature; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_linkedin_query_runs_signature ON public.linkedin_query_runs USING btree (query_signature);


--
-- Name: idx_linkedin_query_runs_started_at; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_linkedin_query_runs_started_at ON public.linkedin_query_runs USING btree (started_at);


--
-- Name: idx_linkedin_query_runs_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_linkedin_query_runs_status ON public.linkedin_query_runs USING btree (status);


--
-- Name: job_search_embeddings job_search_embeddings_job_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.job_search_embeddings
    ADD CONSTRAINT job_search_embeddings_job_id_fkey FOREIGN KEY (job_id) REFERENCES public.jobs(id) ON DELETE CASCADE;


--
-- Name: jobs jobs_company_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.jobs
    ADD CONSTRAINT jobs_company_id_fkey FOREIGN KEY (company_id) REFERENCES public.companies(id);


--
-- PostgreSQL database dump complete
--

\unrestrict ylCjExkDL4FPtbdrKwo0Q1Segfg1GEC1u0pgT6Y6d35xf4k1iot2hYzsaMmZ7Sd

