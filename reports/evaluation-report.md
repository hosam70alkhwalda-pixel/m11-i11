# M11 Integration -- Evaluation Report

## Headline

- **NER Precision:** 1.0000
- **NER Recall:** 1.0000
- **NER F1:** 1.0000 (floor: >= 0.65)
- **NL -> Cypher Exact-Match:** 1.0000 (floor: >= 0.80)
- **RAG Grounding Rate:** 1.0000 (floor: >= 0.85)

## Per-Endpoint Detail

### NER Extraction (`/extract`)

| document_id | TP | FP | FN | Precision | Recall | F1 |
| --- | --- | --- | --- | --- | --- | --- |
| doc-001 | 3.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-002 | 3.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-003 | 1.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-004 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-005 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-006 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-007 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-008 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-009 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-010 | 3.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-011 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-012 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-013 | 3.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-014 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-015 | 3.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-016 | 3.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-017 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-018 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-019 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-020 | 3.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-021 | 3.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-022 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-023 | 3.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-024 | 3.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-025 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-026 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-027 | 3.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-028 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-029 | 2.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |
| doc-030 | 3.0000 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 1.0000 |

**Sample failures**

_No failures observed on this run._

### KG (/kg/query)

| question_id | status | gold_cypher | predicted_cypher | passed |
| --- | --- | --- | --- | --- |
| kg-001 | scored | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) WHERE r.neighborhood = 'North End' RETURN r.name` | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) WHERE r.neighborhood = 'North End' RETURN r.name` | True |
| kg-002 | scored | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Seafood'}) RETURN r.name` | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Seafood'}) RETURN r.name` | True |
| kg-003 | scored | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Thai'}) RETURN DISTINCT r.neighborhood` | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Thai'}) RETURN DISTINCT r.neighborhood` | True |
| kg-004 | scored | `MATCH (r:Restaurant) WHERE r.rating > 4.5 RETURN r.name ORDER BY r.rating DESC` | `MATCH (r:Restaurant) WHERE r.rating > 4.5 RETURN r.name ORDER BY r.rating DESC` | True |
| kg-005 | scored | `MATCH (r:Restaurant {name: 'Acme Bistro'})-[:SERVES]->(c:Cuisine) RETURN c.name` | `MATCH (r:Restaurant {name: 'Acme Bistro'})-[:SERVES]->(c:Cuisine) RETURN c.name` | True |
| kg-006 | scored | `MATCH (r:Restaurant) WHERE r.neighborhood = 'Back Bay' RETURN r.name` | `MATCH (r:Restaurant) WHERE r.neighborhood = 'Back Bay' RETURN r.name` | True |
| kg-007 | scored | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Mexican'}) RETURN r.name` | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Mexican'}) RETURN r.name` | True |
| kg-008 | scored | `MATCH (r:Restaurant) WHERE r.price_tier = '$$' RETURN r.name` | `MATCH (r:Restaurant) WHERE r.price_tier = '$$' RETURN r.name` | True |
| kg-009 | scored | `MATCH (r:Restaurant) RETURN r.name ORDER BY r.rating DESC LIMIT 10` | `MATCH (r:Restaurant) RETURN r.name ORDER BY r.rating DESC LIMIT 10` | True |
| kg-010 | scored | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Chinese'}) WHERE r.neighborhood = 'Chinatown' RETURN r.name` | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Chinese'}) WHERE r.neighborhood = 'Chinatown' RETURN r.name` | True |
| kg-011 | scored | `MATCH (r:Restaurant) WHERE r.open_late = true RETURN r.name` | `MATCH (r:Restaurant) WHERE r.open_late = true RETURN r.name` | True |
| kg-012 | scored | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Vegetarian'}) WHERE r.neighborhood = 'Cambridge' RETURN r.name` | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Vegetarian'}) WHERE r.neighborhood = 'Cambridge' RETURN r.name` | True |
| kg-013 | scored | `MATCH (r:Restaurant) WITH r.neighborhood AS hood, count(*) AS n RETURN hood ORDER BY n DESC LIMIT 5` | `MATCH (r:Restaurant) WITH r.neighborhood AS hood, count(*) AS n RETURN hood ORDER BY n DESC LIMIT 5` | True |
| kg-014 | scored | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Japanese'}) WHERE r.rating > 4.0 RETURN r.name` | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Japanese'}) WHERE r.rating > 4.0 RETURN r.name` | True |
| kg-015 | scored | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Pizza'}) WHERE r.neighborhood = 'Beacon Hill' RETURN r.name` | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Pizza'}) WHERE r.neighborhood = 'Beacon Hill' RETURN r.name` | True |
| kg-016 | scored | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'French'}) RETURN r.name` | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'French'}) RETURN r.name` | True |
| kg-017 | scored | `MATCH (r:Restaurant) RETURN avg(r.rating)` | `MATCH (r:Restaurant) RETURN avg(r.rating)` | True |
| kg-018 | scored | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Indian'}) WHERE r.neighborhood = 'Cambridge' RETURN r.name` | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Indian'}) WHERE r.neighborhood = 'Cambridge' RETURN r.name` | True |
| kg-019 | scored | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) MATCH (r)-[:SERVES]->(:Cuisine {name: 'Mediterranean'}) RETURN r.name` | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) MATCH (r)-[:SERVES]->(:Cuisine {name: 'Mediterranean'}) RETURN r.name` | True |
| kg-020 | scored | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'BBQ'}) RETURN DISTINCT r.neighborhood` | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'BBQ'}) RETURN DISTINCT r.neighborhood` | True |
| kg-021 | scored | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Korean'}) WHERE r.neighborhood = 'Allston' RETURN r.name` | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Korean'}) WHERE r.neighborhood = 'Allston' RETURN r.name` | True |
| kg-022 | scored | `MATCH (r:Restaurant) WHERE r.outdoor_seating = true RETURN r.name` | `MATCH (r:Restaurant) WHERE r.outdoor_seating = true RETURN r.name` | True |
| kg-023 | scored | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) RETURN avg(r.avg_entree_price)` | `MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) RETURN avg(r.avg_entree_price)` | True |
| kg-024 | scored | `MATCH (c:Chef {name: 'Maria Garcia'})-[:CHEF_AT]->(r:Restaurant) RETURN r.name` | `MATCH (c:Chef {name: 'Maria Garcia'})-[:CHEF_AT]->(r:Restaurant) RETURN r.name` | True |
| kg-025 | excluded | `MATCH (r:Restaurant) WHERE r.opened_year >= 2025 RETURN r.name` | `None` | None |

**Sample failures**

_No failures observed on this run._

### RAG (/rag/answer)

| question_id | status | grounded | citations |
| --- | --- | --- | --- |
| rag-001 | answered | True | [{'chunk_id': 'chunk-italian-northend-1'}, {'chunk_id': 'chunk-italian-northend-2'}] |
| rag-002 | answered | True | [{'chunk_id': 'chunk-seafood-1'}, {'chunk_id': 'chunk-waterfront-1'}] |
| rag-003 | answered | True | [{'chunk_id': 'chunk-thai-allston-1'}] |
| rag-004 | answered | True | [{'chunk_id': 'chunk-brunch-cambridge-1'}, {'chunk_id': 'chunk-brunch-cambridge-2'}] |
| rag-005 | answered | True | [{'chunk_id': 'chunk-pizza-bh-1'}] |
| rag-006 | answered | True | [{'chunk_id': 'chunk-veg-mit-1'}] |
| rag-007 | answered | True | [{'chunk_id': 'chunk-tapas-1'}] |
| rag-008 | answered | True | [{'chunk_id': 'chunk-ramen-bb-1'}] |
| rag-009 | answered | True | [{'chunk_id': 'chunk-mexican-jp-1'}] |
| rag-010 | answered | True | [{'chunk_id': 'chunk-ethiopian-1'}] |
| rag-011 | answered | True | [{'chunk_id': 'chunk-kbbq-allston-1'}] |
| rag-012 | answered | True | [{'chunk_id': 'chunk-late-chinatown-1'}] |
| rag-013 | answered | True | [{'chunk_id': 'chunk-brunch-downtown-1'}] |
| rag-014 | answered | True | [{'chunk_id': 'chunk-greek-brookline-1'}] |
| rag-015 | answered | True | [{'chunk_id': 'chunk-icecream-1'}] |
| rag-016 | answered | True | [{'chunk_id': 'chunk-finedining-1'}, {'chunk_id': 'chunk-finedining-2'}] |
| rag-017 | answered | True | [{'chunk_id': 'chunk-vegan-cam-1'}] |
| rag-018 | answered | True | [{'chunk_id': 'chunk-burgers-som-1'}] |
| rag-019 | answered | True | [{'chunk_id': 'chunk-dimsum-1'}] |
| rag-020 | answered | True | [{'chunk_id': 'chunk-fenway-family-1'}] |

**Sample failures**

_No failures observed on this run._

## Derived /metrics Signals

| Endpoint | p95 Latency (s) | Error Rate | Request Count |
| --- | --- | --- | --- |
| `/extract` | 0.0048 | 0.0000 | 270 |
| `/kg/query` | 0.0048 | 0.0400 | 225 |
| `/rag/answer` | 0.0048 | 0.0000 | 180 |
