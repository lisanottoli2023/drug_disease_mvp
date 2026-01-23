"""
Shared utility functions for data processing
"""
import os
import json
from pathlib import Path
import sys

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.logger import logger


def load_json(file_path):
    """Load JSON data from a file"""
    logger.info(f"Loading JSON from {file_path}")
    with open(file_path, 'r') as f:
        data = json.load(f)
    logger.info(f"Loaded {len(data)} items")
    return data


def extract_nodes_edges(json_data):
    """Extract nodes and edges from Hetionet JSON data
    
    Expects json_data to be a dict with 'nodes' and 'edges' keys
    
    Parameters
    ----------
    json_data : dict
        Dictionary containing 'nodes' and 'edges' lists
        
    Returns
    -------
    tuple
        (nodes, edges) lists
    """
    logger.info("Extracting nodes and edges from JSON data")
    
    nodes = []
    edges = []

    # Extract nodes
    for node in json_data.get('nodes', []):
        nodes.append({
            'kind': node['kind'],
            'identifier': node['identifier'],
            'name': node['name'],
        })

    # Extract edges
    for edge in json_data.get('edges', []):
        # Parse source and target which are in format [kind, id]
        source_kind, source_id = edge['source_id']
        target_kind, target_id = edge['target_id']
        
        edges.append({
            'source_kind': source_kind,
            'source_id': source_id,
            'target_kind': target_kind,
            'target_id': target_id,
            'type': edge['kind'],
        })

    logger.info(f"Extracted {len(nodes)} nodes and {len(edges)} edges")
    return nodes, edges


def enforce_uniqueness_with_aliases(nodes):
    """
    Ensure unique nodes based on (kind, identifier)
    Keep first name as canonical, store other names in 'aliases'
    
    Parameters
    ----------
    nodes : list
        List of node dictionaries
        
    Returns
    -------
    list
        List of unique nodes with aliases
    """
    logger.info("Enforcing uniqueness with aliases")
    unique_nodes = {}

    for node in nodes:
        key = (node['kind'], node['identifier'])

        if key not in unique_nodes:
            unique_nodes[key] = {
                'kind': node['kind'],
                'identifier': node['identifier'],
                'name': node['name'],   # canonical name
                'aliases': []           # empty list for other names
            }
        else:
            # duplicate node : append name to aliases if it's different
            current_name = node['name']
            canonical_name = unique_nodes[key]['name']
            if current_name != canonical_name and current_name not in unique_nodes[key]['aliases']:
                unique_nodes[key]['aliases'].append(current_name)

    result = list(unique_nodes.values())
    logger.info(f"Reduced to {len(result)} unique nodes")
    return result


def normalize_names(nodes):
    """Normalize canonical names and aliases (strip + lowercase)
    
    Parameters
    ----------
    nodes : list
        List of node dictionaries
        
    Returns
    -------
    list
        List of nodes with normalized names
    """
    logger.info("Normalizing node names")
    for node in nodes:
        node['name'] = node['name'].strip().lower()

        aliases = node.get('aliases', [])
        node['aliases'] = [alias.strip().lower() for alias in aliases]

    return nodes


def save_nodes_edges_to_json(nodes, edges, output_dir):
    """Save nodes and edges to JSON files
    
    Parameters
    ----------
    nodes : list
        List of node dictionaries
    edges : list
        List of edge dictionaries
    output_dir : str or Path
        Directory to save the JSON files
    """
    logger.info(f"Saving {len(nodes)} nodes and {len(edges)} edges to {output_dir}")
    
    os.makedirs(output_dir, exist_ok=True)

    nodes_file = os.path.join(output_dir, "nodes.json")
    edges_file = os.path.join(output_dir, "edges.json")
    
    with open(nodes_file, "w") as f:
        json.dump(nodes, f, indent=2)
    
    with open(edges_file, "w") as f:
        json.dump(edges, f, indent=2)
    
    logger.info(f"Successfully saved nodes to {nodes_file}")
    logger.info(f"Successfully saved edges to {edges_file}")
