========================
Real Estate (Odoo 17)
========================

.. image:: static/description/banner.png
   :alt: Real Estate
   :width: 100%

Real estate agency management for Odoo 17: listings, buildings, owners,
agents, visits, offers, a live dashboard and reporting, in one application.

Every card, column and button in this README is a screenshot of this module
running on a clean Odoo 17 database with its demo data.

Screenshots
===========

Dashboard
---------

.. image:: static/description/screenshots/01-dashboard.png
   :alt: Dashboard with the live agency KPIs
   :width: 100%

Eight KPI cards (available, reserved, sold this month, sales value, new
listings, visits today, offers waiting, listings on the market too long), each
one a button that opens the list behind the number, plus three panels for
today's visits, the offers waiting and the listings that sit on the market.

Listings, grouped by status
---------------------------

.. image:: static/description/screenshots/02-properties-kanban.png
   :alt: Listings kanban grouped by status
   :width: 100%

The kanban is grouped by status, so the pipeline reads left to right: what is
available, what is reserved, what is sold. Each card carries the cover photo,
the reference, the price, the type, the city, the agent and a red flag when the
listing is on the market too long.

Listing form
------------

.. image:: static/description/screenshots/03-property-form.png
   :alt: Listing form
   :width: 100%

A statusbar from Draft to Sold, the Sell, Schedule a visit and Change status
buttons, smart buttons for the visits and the offers, and the full record:
listing, price, address, surface, rooms, condition and cover photo.

Listing list
------------

.. image:: static/description/screenshots/04-properties-list.png
   :alt: Listing list with totals
   :width: 100%

A dense list with coloured status pills, days on market and totals on area,
asking price and sale price.

Visits calendar
---------------

.. image:: static/description/screenshots/05-visits-calendar.png
   :alt: Visits in a weekly calendar
   :width: 100%

Visits in a week grid, one colour per agent, with the client and the property
in the event.

Offers
------

.. image:: static/description/screenshots/06-offers.png
   :alt: Offers list
   :width: 100%

Every offer with its client, amount, validity date and status. Accepting an
offer reserves the property; a daily job expires the ones nobody answered.

Reporting, graph
----------------

.. image:: static/description/screenshots/07-graph.png
   :alt: Graph reporting on listings
   :width: 100%

Reporting, pivot
----------------

.. image:: static/description/screenshots/08-pivot.png
   :alt: Pivot reporting on listings
   :width: 100%

Graph and pivot on the listings, and the same pair on the visits, so the agency
can read the pipeline by type, city, agent, building or month.

Configuration
-------------

.. image:: static/description/screenshots/09-settings.png
   :alt: Real Estate settings
   :width: 100%

Two settings drive the automation: after how many days a listing is flagged as
too long on the market, and how many days an offer stays valid.

Features
========

Listings
--------

* Reference from a sequence (``PRP/00001``), title, type, tags and building.
* Owner and agent on every listing, with the owner's phone and email.
* Address, floor, orientation, area, bedrooms, bathrooms, garage, garden, year
  built, condition and a rich description.
* Asking price, sale price, the difference, and the price per square metre
  computed from the area.
* Statusbar from Draft to Available, Reserved, Sold and Cancelled, with a Sell
  button, a bulk Change status wizard and a Cancel action.
* Days on market computed from the listing date, and a flag for listings that
  sit too long, refreshed by a daily job that also schedules an activity for the
  agent.
* Cover photo on the kanban cards and the form, chatter and activities.

Buildings
---------

A building groups the listings of one address, with its own reference
(``BLD/00001``), address, image, floors and the count of its listings.

Owners
------

Owners are linked to a contact, so the phone, mobile, email and address are
maintained once. Each owner has a reference (``OWN/00001``), a smart button to
their listings and a chatter.

Agents
------

Agents are linked to an employee, with a commission rate, a colour used in the
visit calendar, a photo, a smart button to their listings and a chatter.

Visits
------

A visit carries the property, the client, the agent, a start and end time, a
state (planned, done, cancelled, no show) and the client's feedback. Visits are
scheduled from the listing with the Schedule a visit wizard and read in a
calendar coloured per agent.

Offers
------

An offer carries the property, the client, the amount, the date and a validity
date. It moves from draft to sent, accepted, refused and expired. Accepting an
offer reserves the property in one click. A daily job expires the offers whose
validity date has passed.

Dashboard
---------

A single saved page per company with eight live KPIs, three panels and the
average days on market. Every KPI is a button that opens the list behind it.

Reporting
---------

Graph and pivot views on the listings and on the visits, plus a printable
property sheet (QWeb PDF) with the cover photo, the price and the main facts.

Installation
============

1. Copy the ``real_estate`` folder into your Odoo addons path.
2. Restart the Odoo service and update the applications list.
3. Install **Real Estate**.
4. The demo data (12 listings, buildings, owners, agents, visits and offers) is
   loaded on a database created with demo data.

The module depends only on ``base``, ``mail``, ``hr`` and ``web``.

Configuration
=============

**Real Estate > Configuration > Settings**:

* **Days before a listing is flagged as on the market too long** (default 90).
* **Offer validity in days** (default 7), used as the default on new offers.

Sequences are editable under **Configuration > Sequences** (``PRP/``, ``BLD/``,
``OWN/``, ``VIS/``, ``OFR/``). Property types and tags are maintained in the
same menu.

Security
========

Three groups under the **Real Estate** category:

=============  ==========================================================
Agent          Works the listings they are responsible for: reads and
               creates listings, visits and offers.
Senior Agent   Sees every listing of the company and validates the offers.
Manager        Full access, including configuration, deletion and the
               settings.
=============  ==========================================================

Record rules restrict every model that carries a company to the companies the
user is allowed to work in, so a multi-company database stays separated. The
administrator is added to the Manager group on installation.

Automation
==========

* **Expire offers**: daily job that moves offers past their validity date to
  Expired.
* **Flag listings on the market too long**: daily job that flags the listings
  older than the configured number of days and schedules an activity for the
  agent.

Data model
==========

================================  ========================================
Model                             Purpose
================================  ========================================
``real_estate.property``          The listing, with its rooms
``real_estate.property.room``     A room of a listing
``real_estate.property.type``     Apartment, villa, office, land, ...
``real_estate.tag``               Free tags on the listings
``real_estate.building``          A building that groups listings
``real_estate.owner``             The owner, linked to a contact
``real_estate.agent``             The agent, linked to an employee
``real_estate.visit``             A visit to a listing
``real_estate.offer``             An offer on a listing
``real_estate.dashboard``         The single dashboard record
``hr.employee``                   Extended with the agent fields
``res.company``                   Extended with the real estate settings
``res.config.settings``           The settings page
================================  ========================================

Credits
=======

Author: **Abdelrahman Soliman**

License: LGPL-3.0 or later.
