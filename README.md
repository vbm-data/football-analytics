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

  https://github.com/vbm-data/football-analytics/blob/main/01_pipeline_design/01_documentation/02_planning/01_design_and_modelling.md

  https://github.com/vbm-data/football-analytics/blob/main/01_pipeline_design/01_documentation/03_diagrams/01_data_pipeline.png  

* ⚙️ Production Considerations

  https://github.com/vbm-data/football-analytics/blob/main/01_pipeline_design/01_documentation/02_planning/02_production_considerations.md

* 🗄️ Database Schemas

  https://github.com/vbm-data/football-analytics/blob/main/01_pipeline_design/02_database_creation

* 🔄 Pipeline Code (Ingestion, Staging and Analytics)

  https://github.com/vbm-data/football-analytics/blob/main/01_pipeline_design/03_data_ingestion

  https://github.com/vbm-data/football-analytics/blob/main/01_pipeline_design/04_data_staging

  https://github.com/vbm-data/football-analytics/blob/main/01_pipeline_design/05_data_analytics

* 📊 Analytical Views

  https://github.com/vbm-data/football-analytics/blob/main/01_pipeline_design/06_data_utilisation

---

### 👤 Part 2 — Player Identity Mapping

Example of resolving player identities across multiple datasets into one referanceable resource.

* 📄 Data Review

  https://github.com/vbm-data/football-analytics/blob/main/02_player_mapping/02_documents/01_data_review.md

* ➿ Approach

  https://github.com/vbm-data/football-analytics/blob/main/02_player_mapping/02_documents/02_approach.md

* 🔄 Transformation Code

  https://github.com/vbm-data/football-analytics/blob/main/02_player_mapping/03_code

* 💾 Final Data Output 

  https://github.com/vbm-data/football-analytics/blob/main/02_player_mapping/04_output/player_mapping.csv
