--
-- PostgreSQL database dump
--

\restrict tDuNU7TAdKZfJzC42IK2zTKV1F9Z6Ysbg2miqfssvJedwgIcnxkFiSPhKTy8ghx

-- Dumped from database version 16.13 (Homebrew)
-- Dumped by pg_dump version 16.13 (Homebrew)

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
-- Name: sales; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.sales (
    sale_id integer NOT NULL,
    sale_date date NOT NULL,
    region text NOT NULL,
    category text NOT NULL,
    quantity integer NOT NULL,
    unit_price numeric(10,2) NOT NULL,
    CONSTRAINT sales_quantity_check CHECK ((quantity > 0)),
    CONSTRAINT sales_unit_price_check CHECK ((unit_price >= (0)::numeric))
);


--
-- Name: sales_sale_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.sales ALTER COLUMN sale_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.sales_sale_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Data for Name: sales; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.sales (sale_id, sale_date, region, category, quantity, unit_price) FROM stdin;
1	2026-10-02	North	Electronics	2	300.00
2	2026-10-08	North	Electronics	1	300.00
3	2026-10-05	North	Clothing	6	100.00
4	2026-10-09	North	Home	2	150.00
5	2026-10-18	South	Clothing	8	100.00
\.


--
-- Name: sales_sale_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.sales_sale_id_seq', 5, true);


--
-- Name: sales sales_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sales
    ADD CONSTRAINT sales_pkey PRIMARY KEY (sale_id);


--
-- Name: sales national_sales_read; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY national_sales_read ON public.sales FOR SELECT TO national_analyst USING (true);


--
-- Name: sales north_sales_only; Type: POLICY; Schema: public; Owner: -
--

CREATE POLICY north_sales_only ON public.sales FOR SELECT TO north_manager USING ((region = 'North'::text));


--
-- Name: sales; Type: ROW SECURITY; Schema: public; Owner: -
--

ALTER TABLE public.sales ENABLE ROW LEVEL SECURITY;

--
-- Name: TABLE sales; Type: ACL; Schema: public; Owner: -
--

GRANT SELECT ON TABLE public.sales TO north_manager;
GRANT SELECT ON TABLE public.sales TO national_analyst;


--
-- PostgreSQL database dump complete
--

\unrestrict tDuNU7TAdKZfJzC42IK2zTKV1F9Z6Ysbg2miqfssvJedwgIcnxkFiSPhKTy8ghx

