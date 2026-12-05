# Real Estate Management System

A professional real estate management system built as a custom Odoo 17 module.

## Tech Stack

- Odoo 17
- PostgreSQL 16
- Docker & Docker Compose
- Python, XML, QWeb Reports

## Getting Started

1. Clone this repository
2. Put the real_estate folder inside your Odoo addons path, or in /mnt/extra-addons when you run Odoo with Docker
3. Restart Odoo
4. In Apps, update the apps list, then search for Real Estate and install it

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

## Module Structure

```text
.
├── real_estate/
│   ├── controllers/
│   ├── data/
│   ├── i18n/
│   ├── models/
│   ├── report/
│   ├── security/
│   ├── static/
│   ├── tests/
│   ├── views/
│   ├── wizard/
│   ├── __init__.py
│   └── __manifest__.py
├── .gitignore
└── README.md
```
