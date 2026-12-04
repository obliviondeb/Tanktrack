--
-- PostgreSQL database dump
--

\restrict i3GrqsWqHAeB4dSwMScdvVHEdSKLfmaX15SR4J8yi7vfTb79tJ1vLS3qmAhtiYy

-- Dumped from database version 19.0
-- Dumped by pg_dump version 19.0

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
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
-- Name: app_user; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.app_user (
    userid integer NOT NULL,
    fullname character varying(60) NOT NULL,
    username character varying(30) NOT NULL,
    passwordhash character varying(255) NOT NULL
);


--
-- Name: app_user_userid_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.app_user_userid_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: app_user_userid_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.app_user_userid_seq OWNED BY public.app_user.userid;


--
-- Name: category; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.category (
    categoryid integer NOT NULL,
    categoryname character varying(40) NOT NULL,
    isfish boolean DEFAULT false NOT NULL
);


--
-- Name: category_categoryid_seq; Type: SEQUENCE; Schema: public; Owner: -
--
-- Default product categories
INSERT INTO public.category (categoryname, isfish)
VALUES
    ('Freshwater Fish', TRUE),
    ('Saltwater Fish', TRUE),
    ('Fish Food', FALSE),
    ('Aquarium Accessories', FALSE),
    ('Aquarium Equipment', FALSE),
    ('Fish Medicine', FALSE)
ON CONFLICT (categoryname) DO NOTHING;

CREATE SEQUENCE public.category_categoryid_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: category_categoryid_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.category_categoryid_seq OWNED BY public.category.categoryid;


--
-- Name: customer; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.customer (
    customerid integer NOT NULL,
    fullname character varying(60) NOT NULL,
    contactno character varying(15) NOT NULL
);


--
-- Name: customer_customerid_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.customer_customerid_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: customer_customerid_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.customer_customerid_seq OWNED BY public.customer.customerid;


--
-- Name: fish_care; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.fish_care (
    productid integer NOT NULL,
    tempmin numeric(4,1),
    tempmax numeric(4,1),
    phmin numeric(3,1),
    phmax numeric(3,1),
    caretips text NOT NULL,
    causeofdeath text NOT NULL,
    funfacts text NOT NULL,
    CONSTRAINT fish_care_check CHECK ((tempmin <= tempmax)),
    CONSTRAINT fish_care_check1 CHECK ((phmin <= phmax))
);


--
-- Name: fish_health_log; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.fish_health_log (
    logid integer NOT NULL,
    productid integer NOT NULL,
    userid integer NOT NULL,
    logdate timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    status character varying(12) NOT NULL,
    notes text,
    CONSTRAINT fish_health_log_status_check CHECK (((status)::text = ANY ((ARRAY['Healthy'::character varying, 'Observation'::character varying, 'Sick'::character varying, 'Quarantine'::character varying])::text[])))
);


--
-- Name: fish_health_log_logid_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.fish_health_log_logid_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: fish_health_log_logid_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.fish_health_log_logid_seq OWNED BY public.fish_health_log.logid;


--
-- Name: payment; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.payment (
    paymentid integer NOT NULL,
    saleid integer,
    reservationid integer,
    paymentdate timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    amount numeric(10,2) NOT NULL,
    CONSTRAINT payment_amount_check CHECK ((amount > (0)::numeric)),
    CONSTRAINT payment_check CHECK ((num_nonnulls(saleid, reservationid) = 1))
);


--
-- Name: payment_paymentid_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.payment_paymentid_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: payment_paymentid_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.payment_paymentid_seq OWNED BY public.payment.paymentid;


--
-- Name: product; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.product (
    productid integer NOT NULL,
    productname character varying(80) NOT NULL,
    categoryid integer NOT NULL,
    price numeric(10,2) NOT NULL,
    stock integer DEFAULT 0 NOT NULL,
    reorderlevel integer DEFAULT 5 NOT NULL,
    CONSTRAINT product_price_check CHECK ((price > (0)::numeric)),
    CONSTRAINT product_reorderlevel_check CHECK ((reorderlevel >= 0)),
    CONSTRAINT product_stock_check CHECK ((stock >= 0))
);


--
-- Name: product_productid_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.product_productid_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: product_productid_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.product_productid_seq OWNED BY public.product.productid;


--
-- Name: reservation; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.reservation (
    reservationid integer NOT NULL,
    customerid integer NOT NULL,
    productid integer NOT NULL,
    saleid integer,
    quantity integer NOT NULL,
    reserveddate timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    status character varying(10) DEFAULT 'Active'::character varying NOT NULL,
    CONSTRAINT reservation_check CHECK (((((status)::text = 'Completed'::text) AND (saleid IS NOT NULL)) OR (((status)::text = ANY ((ARRAY['Active'::character varying, 'Cancelled'::character varying])::text[])) AND (saleid IS NULL)))),
    CONSTRAINT reservation_quantity_check CHECK ((quantity > 0)),
    CONSTRAINT reservation_status_check CHECK (((status)::text = ANY ((ARRAY['Active'::character varying, 'Cancelled'::character varying, 'Completed'::character varying])::text[])))
);


--
-- Name: reservation_reservationid_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.reservation_reservationid_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: reservation_reservationid_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.reservation_reservationid_seq OWNED BY public.reservation.reservationid;


--
-- Name: sale; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.sale (
    saleid integer NOT NULL,
    saledatetime timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    userid integer NOT NULL,
    customerid integer,
    channel character varying(6) NOT NULL,
    saletype character varying(9) NOT NULL,
    CONSTRAINT sale_channel_check CHECK (((channel)::text = ANY ((ARRAY['Store'::character varying, 'Online'::character varying])::text[]))),
    CONSTRAINT sale_saletype_check CHECK (((saletype)::text = ANY ((ARRAY['Retail'::character varying, 'Wholesale'::character varying])::text[])))
);


--
-- Name: sale_item; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.sale_item (
    saleid integer NOT NULL,
    productid integer NOT NULL,
    quantity integer NOT NULL,
    unitprice numeric(10,2) NOT NULL,
    CONSTRAINT sale_item_quantity_check CHECK ((quantity > 0)),
    CONSTRAINT sale_item_unitprice_check CHECK ((unitprice > (0)::numeric))
);


--
-- Name: sale_saleid_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.sale_saleid_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: sale_saleid_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.sale_saleid_seq OWNED BY public.sale.saleid;


--
-- Name: app_user userid; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.app_user ALTER COLUMN userid SET DEFAULT nextval('public.app_user_userid_seq'::regclass);


--
-- Name: category categoryid; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.category ALTER COLUMN categoryid SET DEFAULT nextval('public.category_categoryid_seq'::regclass);


--
-- Name: customer customerid; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.customer ALTER COLUMN customerid SET DEFAULT nextval('public.customer_customerid_seq'::regclass);


--
-- Name: fish_health_log logid; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fish_health_log ALTER COLUMN logid SET DEFAULT nextval('public.fish_health_log_logid_seq'::regclass);


--
-- Name: payment paymentid; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.payment ALTER COLUMN paymentid SET DEFAULT nextval('public.payment_paymentid_seq'::regclass);


--
-- Name: product productid; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.product ALTER COLUMN productid SET DEFAULT nextval('public.product_productid_seq'::regclass);


--
-- Name: reservation reservationid; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reservation ALTER COLUMN reservationid SET DEFAULT nextval('public.reservation_reservationid_seq'::regclass);


--
-- Name: sale saleid; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sale ALTER COLUMN saleid SET DEFAULT nextval('public.sale_saleid_seq'::regclass);


--
-- Name: app_user app_user_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.app_user
    ADD CONSTRAINT app_user_pkey PRIMARY KEY (userid);


--
-- Name: app_user app_user_username_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.app_user
    ADD CONSTRAINT app_user_username_key UNIQUE (username);


--
-- Name: category category_categoryname_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.category
    ADD CONSTRAINT category_categoryname_key UNIQUE (categoryname);


--
-- Name: category category_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.category
    ADD CONSTRAINT category_pkey PRIMARY KEY (categoryid);


--
-- Name: customer customer_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.customer
    ADD CONSTRAINT customer_pkey PRIMARY KEY (customerid);


--
-- Name: fish_care fish_care_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fish_care
    ADD CONSTRAINT fish_care_pkey PRIMARY KEY (productid);


--
-- Name: fish_health_log fish_health_log_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fish_health_log
    ADD CONSTRAINT fish_health_log_pkey PRIMARY KEY (logid);


--
-- Name: payment payment_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.payment
    ADD CONSTRAINT payment_pkey PRIMARY KEY (paymentid);


--
-- Name: product product_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.product
    ADD CONSTRAINT product_pkey PRIMARY KEY (productid);


--
-- Name: product product_productname_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.product
    ADD CONSTRAINT product_productname_key UNIQUE (productname);


--
-- Name: reservation reservation_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reservation
    ADD CONSTRAINT reservation_pkey PRIMARY KEY (reservationid);


--
-- Name: sale_item sale_item_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sale_item
    ADD CONSTRAINT sale_item_pkey PRIMARY KEY (saleid, productid);


--
-- Name: sale sale_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sale
    ADD CONSTRAINT sale_pkey PRIMARY KEY (saleid);


--
-- Name: fish_care fish_care_productid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fish_care
    ADD CONSTRAINT fish_care_productid_fkey FOREIGN KEY (productid) REFERENCES public.product(productid) ON DELETE CASCADE;


--
-- Name: fish_health_log fish_health_log_productid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fish_health_log
    ADD CONSTRAINT fish_health_log_productid_fkey FOREIGN KEY (productid) REFERENCES public.product(productid) ON DELETE CASCADE;


--
-- Name: fish_health_log fish_health_log_userid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fish_health_log
    ADD CONSTRAINT fish_health_log_userid_fkey FOREIGN KEY (userid) REFERENCES public.app_user(userid);


--
-- Name: payment payment_reservationid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.payment
    ADD CONSTRAINT payment_reservationid_fkey FOREIGN KEY (reservationid) REFERENCES public.reservation(reservationid);


--
-- Name: payment payment_saleid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.payment
    ADD CONSTRAINT payment_saleid_fkey FOREIGN KEY (saleid) REFERENCES public.sale(saleid);


--
-- Name: product product_categoryid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.product
    ADD CONSTRAINT product_categoryid_fkey FOREIGN KEY (categoryid) REFERENCES public.category(categoryid);


--
-- Name: reservation reservation_customerid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reservation
    ADD CONSTRAINT reservation_customerid_fkey FOREIGN KEY (customerid) REFERENCES public.customer(customerid);


--
-- Name: reservation reservation_productid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reservation
    ADD CONSTRAINT reservation_productid_fkey FOREIGN KEY (productid) REFERENCES public.product(productid);


--
-- Name: reservation reservation_saleid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.reservation
    ADD CONSTRAINT reservation_saleid_fkey FOREIGN KEY (saleid) REFERENCES public.sale(saleid);


--
-- Name: sale sale_customerid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sale
    ADD CONSTRAINT sale_customerid_fkey FOREIGN KEY (customerid) REFERENCES public.customer(customerid);


--
-- Name: sale_item sale_item_productid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sale_item
    ADD CONSTRAINT sale_item_productid_fkey FOREIGN KEY (productid) REFERENCES public.product(productid);


--
-- Name: sale_item sale_item_saleid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sale_item
    ADD CONSTRAINT sale_item_saleid_fkey FOREIGN KEY (saleid) REFERENCES public.sale(saleid);


--
-- Name: sale sale_userid_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sale
    ADD CONSTRAINT sale_userid_fkey FOREIGN KEY (userid) REFERENCES public.app_user(userid);


--
-- PostgreSQL database dump complete
--

\unrestrict i3GrqsWqHAeB4dSwMScdvVHEdSKLfmaX15SR4J8yi7vfTb79tJ1vLS3qmAhtiYy

