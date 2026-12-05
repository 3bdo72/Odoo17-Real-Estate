# Real Estate Management System

An Odoo 17 custom module for managing properties, owners, buildings, property sales, and the full lifecycle of a property record.

## Overview

The Real Estate Management System is a custom Odoo module built to organize property listings and the people and deals behind them in one place.

It connects properties, their owners, buildings, tags, sale orders and invoices, and keeps a full history of every state change a property goes through.

## Features

- Property Management
- Property Lines for Bedrooms, Bathrooms and Garden
- Owner Management
- Building Management
- Property Tags
- Automatic Property Reference (PRT Sequence)
- Property State Workflow
- Property History Tracking
- Change State Wizard with Reason
- Smart Buttons for Related Records
- Price Validation
- Chatter and Activity Tracking
- Sales Order Integration
- Invoice Integration
- Custom PDF Property Report
- REST API for Property Creation
- Arabic Translation
- Search and Filter Views
- Unit Tests

## Main Workflow

The basic workflow is:

Property (Draft)
→ Owner Assigned
→ Pending
→ Sale Order Confirmed
→ Sold
→ Closed
→ Change State Wizard to reopen a closed property

## Technical Stack

- Odoo 17
- Python
- XML
- PostgreSQL
- Odoo ORM
- QWeb Reports
- Docker

## Module Structure

text
addons/
└── real_estate/
    ├── controllers/
    ├── data/
    ├── i18n/
    ├── models/
    ├── report/
    ├── security/
    ├── static/
    ├── tests/
    ├── views/
    ├── wizard/
    ├── __init__.py
    └── __manifest__.py
