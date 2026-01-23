"""Load the Hetionet JSON

Extract nodes and edges

Filter node types and edge types

Normalize names / prepare lookup tables
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import json 
from src.logger import logger
from src.utils import extract_nodes_edges, enforce_uniqueness_with_aliases, normalize_names, save_nodes_edges_to_json

DATA_DIR = PROJECT_ROOT / "data"


def normalize_hetionet_data(json_data, allowed_node_kinds=None, allowed_edge_types=None):
    """
    Normalize Hetionet data by extracting nodes and edges,
    filtering by allowed kinds/types, and normalizing names.

    Parameters
    ----------
    json_data : list
        List of JSON objects representing Hetionet data
    allowed_node_kinds : set or None
        Set of allowed node kinds. If None, all kinds are allowed.
    allowed_edge_types : set or None
        Set of allowed edge types. If None, all types are allowed.

    Returns
    -------
    tuple
        (nodes, edges) - normalized and filtered data
    """
    # Extract nodes and edges
    nodes, edges = extract_nodes_edges(json_data)

    # Enforce uniqueness with aliases
    nodes = enforce_uniqueness_with_aliases(nodes)

    # Normalize names
    nodes = normalize_names(nodes)

    # Filter nodes by allowed kinds if provided
    if allowed_node_kinds is not None:
        nodes = [node for node in nodes if node['kind'] in allowed_node_kinds]

    # Create a set of valid node identifiers for filtering edges
    valid_node_ids = set((node['kind'], node['identifier']) for node in nodes)

    # Filter edges by allowed types and valid nodes if provided
    if allowed_edge_types is not None:
        edges = [
            edge for edge in edges
            if edge['type'] in allowed_edge_types and
               (edge['source_kind'], edge['source_id']) in valid_node_ids and
               (edge['target_kind'], edge['target_id']) in valid_node_ids
        ]
    else:
        edges = [
            edge for edge in edges
            if (edge['source_kind'], edge['source_id']) in valid_node_ids and
               (edge['target_kind'], edge['target_id']) in valid_node_ids
        ]

    save_nodes_edges_to_json(nodes, edges, str(DATA_DIR))
    
    return nodes, edges


if __name__ == "__main__":
    
    # Load the Hetionet data
    input_file = DATA_DIR / "hetionet-v1.0.json"
    logger.info(f"Loading Hetionet data from {input_file}...")
    with open(input_file, "r") as f:
        hetionet_data = json.load(f)
    
    allowed_node_kinds = None
    allowed_edge_types = None
    
    logger.info("Processing Hetionet data...")
    
    nodes, edges = normalize_hetionet_data(
        hetionet_data,
        allowed_node_kinds=allowed_node_kinds,
        allowed_edge_types=allowed_edge_types
    )
    
    logger.info(f"Processing complete: {len(nodes)} nodes, {len(edges)} edges")
    

