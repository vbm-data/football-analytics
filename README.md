# ⚽ Football Data Platform

A lightweight football data platform built using the StatsBomb Open Data to demonstrate:

* event-level data ingestion and modelling
* analytical querying for performance and scouting use cases
* data cleansing and identity resolution across sources

---

## 📂 Repository Structure

### 📦 Part 1 — ELT Pipeline

Design and implementation of a layered pipeline from raw JSON → analytical model.

* 🧠 Design & Modelling

  https://github.com/vbm-data/football-analytics/blob/main/01_pipeline_design/01_documentation/02-planning/01-design-and-modelling.md

* ⚙️ Production Considerations

  https://github.com/vbm-data/football-analytics/blob/main/01_pipeline_design/01_documentation/02-planning/02-production-considerations.md

* 🗄️ Database Schemas

  https://github.com/vbm-data/football-analytics/blob/main/01_pipeline_design/02_database_creation

* 🔄 Pipeline Code (Ingestion, Staging and Analytics)

  https://github.com/vbm-data/football-analytics/tree/main/01_pipeline_design/04_data_ingestion

  https://github.com/vbm-data/football-analytics/tree/main/01_pipeline_design/05_data_staging

  https://github.com/vbm-data/football-analytics/tree/main/01_pipeline_design/06_data_analytics

* 📊 Analytical Views

  https://github.com/vbm-data/football-analytics/blob/main/01_pipeline_design/06_data_utilisation

---

### 👤 Part 2 — Player Identity Mapping

Example of resolving player identities across multiple datasets into a unified mapping.

* 📄 Approach & Code

  https://github.com/vbm-data/football-analytics/tree/main/02_player_mapping

---

## 📌 Summary

This repository focuses on building a clean, queryable football data model and demonstrating practical approaches to handling real-world data challenges such as nested event data and inconsistent entity identifiers.
