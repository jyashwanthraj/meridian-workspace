# Architecture

Document high-level data flow, storage layers, orchestration, and SLOs here.

```text
Sources -> Ingestion (src/ingestion) -> Bronze (Raw)
        -> Cleaning / Validation (src/transformation, src/quality, transform/models/staging) -> Silver
        -> Modeling (transform/models/marts) -> Gold (Analytics / BI / ML)
```
