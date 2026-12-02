# TankTrack – Inventory, Sales, and Payment Management System

TankTrack is a web-based Inventory, Sales, and Payment Management System developed for **Dragons Den Ornamental Fish Trading Co.** The system is designed to help the business owners manage daily operations by organizing product inventory, customer records, sales transactions, reservations, and payments in one centralized platform. It also includes a specialized Fish Health and Mortality Tracking System to help monitor the health conditions of ornamental fish and maintain mortality records.

## Developers

| Name | Role |
|---|---|
| Diane Beatrice Al-kasem | Lead Programmer |
| Dave John P. Cadigal | Assistant Programmer |
| Vince Diwetes | UI Developer |
| Jemebriks Osorio | Documenter |

## Features

- **Product Management** – Add, view, update, and manage products, including their categories, selling prices, stock quantities, and reorder levels.
- **Inventory Monitoring** – Track available stock and identify products that have reached or fallen below their reorder levels.
- **Customer Management** – Store and manage customer information.
- **Sales Management** – Record retail and wholesale transactions through store and online channels.
- **Reservation Management** – Create, monitor, cancel, and complete product reservations while accounting for reserved stock.
- **Payment Management** – Record payments for sales and reservations and monitor payment completion.
- **Fish Health and Mortality Tracking** – Monitor the health conditions of ornamental fish, record sick and deceased fish, automatically update available inventory based on mortality records, and maintain fish mortality history.
- **Sales Reports** – View daily sales summaries categorized by sales channel and type.
- **User Authentication** – Provide individual accounts for the three business owners.

## Technology Stack

- **Backend:** Python (Flask)
- **Frontend:** HTML and CSS
- **Database:** PostgreSQL

## Database and System Architecture

TankTrack uses a three-part architecture consisting of the web interface, application logic, and database. The Flask application handles user requests, data entry, reports, and business rules, while PostgreSQL stores and manages product, customer, sales, reservation, payment, and fish health and mortality records. Database constraints, transactions, and row-level locking support data integrity and help prevent conflicting stock updates.

## Intended Users

TankTrack is designed for the three owners of Dragons Den Ornamental Fish Trading Co. Each owner has an individual account with the same level of access to the system.

## Project Purpose

The project aims to improve the management of inventory, sales, reservations, and payments by replacing manual record-keeping with a centralized web-based system. Through its Fish Health and Mortality Tracking System, TankTrack also addresses the specific needs of an ornamental fish trading business by allowing owners to monitor fish health, record mortality, and keep inventory information updated.


## Project Status

Developed as an academic project for Dragons Den Ornamental Fish Trading Co.
