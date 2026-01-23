# drug_disease_mvp

A drug-disease prediction system built on Hetionet knowledge graph using Node2Vec embeddings and graph analysis.

## Project Structure

```
drug_disease_mvp/
├── src/
│   ├── data/           # Data processing scripts
│   ├── graph/          # Graph construction
│   ├── embeddings/     # Node2Vec training
│   ├── inference/      # Prediction models
│   ├── logger.py       # Logging configuration
│   └── utils.py        # Shared utilities
├── app/                # Streamlit UI
├── data/               # Data files 
└── logs/               # Log files
```


## Data Pipeline

### 1. Download Data

Download the Hetionet knowledge graph data:

```bash
python -m src.data.download_data
```

This downloads and decompresses the Hetionet v1.0 JSON file (~712 MB) to `data/hetionet-v1.0.json`.

### 2. Normalize Data

Process and normalize the Hetionet data:

```bash
python src/data/normalize.py
```

**What it does:**
- Extracts nodes and edges from raw Hetionet JSON
- Deduplicates nodes while preserving alternative names as aliases
- Normalizes all names (lowercase, trimmed) for consistent matching
- Optionally filters by node kinds and edge types
- Saves processed data to `data/nodes.json` and `data/edges.json`

**Output:**
- `data/nodes.json` - Deduplicated, normalized nodes with aliases
- `data/edges.json` - Filtered edges connecting valid nodes

### 3. Build Graph 




