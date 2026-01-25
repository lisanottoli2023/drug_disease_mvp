

from src.logger import logger
import pickle
from pathlib import Path
import os


def filter_nodes_by_kind(nodes_json, allowed_kinds):
    """Filter nodes by allowed kinds
    
    Parameters
    ----------
    nodes_json : list
        List of node dictionaries in JSON format
    allowed_kinds : set
        Set of allowed node kinds
        
    Returns
    -------
    list
        Filtered list of nodes
    """
    logger.info("Filtering nodes by allowed kinds")
    filtered_nodes = [node for node in nodes_json if node['kind'] in allowed_kinds]
    identifier_nodes = set((node['kind'], node['identifier']) for node in filtered_nodes)
    logger.info(f"Filtered nodes count: {len(filtered_nodes)}")
    return filtered_nodes, identifier_nodes

def filter_edges_based_on_nodes(edges_json, valid_node_ids):
    """Filter edges to ensure both source and target nodes exist in the node set
    
    Parameters
    ----------
    edges_json : list
        List of edge dictionaries
    valid_node_ids : set
        Set of valid (kind, identifier) tuples for nodes
        
    Returns
    -------
    list
        Filtered list of edges
    """
    logger.info("Filtering edges based on existing nodes")
    filtered_edges = [
        edge for edge in edges_json
        if (edge['source_kind'], edge['source_id']) in valid_node_ids and
            (edge['target_kind'], edge['target_id']) in valid_node_ids
    ]
    logger.info(f"Filtered edges count: {len(filtered_edges)}")
    return filtered_edges




def id_mapping_for_nodes(nodes_json):
    """Create a mapping from (kind, identifier) to unique integer IDs
    
    Parameters
    ----------
    nodes : list
        List of node dictionaries
        
    Returns
    -------
    dict
        Mapping from (kind, identifier) to unique integer ID
    """
    logger.info("Creating ID mapping for nodes")
    id_mapping = {}
    for idx, node in enumerate(nodes_json):
        key = (node['kind'], node['identifier'])
        id_mapping[key] = idx
    logger.info(f"Created ID mapping for {len(id_mapping)} nodes")
    return id_mapping
    


def qc_nodes_edges(nodes, edges):
    """Perform quality control checks on nodes and edges
    
    Parameters
    ----------
    nodes : list
        List of node dictionaries
    edges : list
        List of edge dictionaries
        
    Returns
    -------
    dict
        Dictionary containing QC statistics and validation results
    """
    logger.info("Performing quality control checks on nodes and edges")
    
    qc_results = {
        'total_nodes': len(nodes),
        'total_edges': len(edges),
        'duplicate_nodes': 0,
        'invalid_edges': 0,
        'self_loops': 0,
        'node_kinds': {},
        'edge_types': {},
        'issues': []
    }
    
    # Check for duplicate nodes and count by kind
    node_keys = set()
    for node in nodes:
        key = (node['kind'], node['identifier'])
        if key in node_keys:
            qc_results['duplicate_nodes'] += 1
            qc_results['issues'].append(f"Duplicate node: {key}")
            logger.warning(f"Duplicate node found: {key}")
        node_keys.add(key)
        
        # Count node kinds
        kind = node['kind']
        qc_results['node_kinds'][kind] = qc_results['node_kinds'].get(kind, 0) + 1
    
    # Check for edges referencing non-existent nodes and count edge types
    valid_node_ids = set((node['kind'], node['identifier']) for node in nodes)
    for edge in edges:
        source_key = (edge['source_kind'], edge['source_id'])
        target_key = (edge['target_kind'], edge['target_id'])
        
        # Check for invalid edges
        if source_key not in valid_node_ids:
            qc_results['invalid_edges'] += 1
            qc_results['issues'].append(f"Edge source missing: {source_key}")
            logger.warning(f"Edge source node does not exist: {source_key}")
        if target_key not in valid_node_ids:
            qc_results['invalid_edges'] += 1
            qc_results['issues'].append(f"Edge target missing: {target_key}")
            logger.warning(f"Edge target node does not exist: {target_key}")
        
        # Check for self-loops
        if source_key == target_key:
            qc_results['self_loops'] += 1
            logger.info(f"Self-loop detected: {source_key}")
        
        # Count edge types
        edge_type = edge['type']
        qc_results['edge_types'][edge_type] = qc_results['edge_types'].get(edge_type, 0) + 1
    
    # Log summary
    logger.info(f"QC Summary: {qc_results['total_nodes']} nodes, {qc_results['total_edges']} edges")
    logger.info(f"Node kinds: {qc_results['node_kinds']}")
    logger.info(f"Edge types: {qc_results['edge_types']}")
    logger.info(f"Issues found: {qc_results['duplicate_nodes']} duplicates, {qc_results['invalid_edges']} invalid edges, {qc_results['self_loops']} self-loops")
    logger.info("Quality control checks completed")
    
    return qc_results

def save_graph_pickle(graph, id_mapping, output_path, metadata=None):
    """Save NetworkX graph and id_mapping to a pickle file
    
    Parameters
    ----------
    graph : networkx.Graph
        NetworkX graph object
    id_mapping : dict
        Mapping from (kind, identifier) to integer node IDs
    output_path : str or Path
        Path to save the pickle file
    metadata : dict, optional
        Additional metadata to save (e.g., QC results, node counts)
        
    Returns
    -------
    None
    """

    
    output_path = Path(output_path)
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Saving graph to pickle file at {output_path}")
    logger.info(f"Graph stats: {graph.number_of_nodes()} nodes, {graph.number_of_edges()} edges")
    
    try:
        data_to_save = {
            'graph': graph,
            'id_mapping': id_mapping,
            'metadata': metadata or {}
        }
        
        with open(output_path, 'wb') as f:
            pickle.dump(data_to_save, f, protocol=pickle.HIGHEST_PROTOCOL)
        
        file_size = os.path.getsize(output_path)
        file_size_mb = file_size / (1024 * 1024)
        logger.info(f"Graph saved successfully ({file_size_mb:.2f} MB)")
        
    except Exception as e:
        logger.error(f"Failed to save graph: {e}")
        raise


def load_graph_pickle(input_path):
    """Load NetworkX graph and id_mapping from a pickle file
    
    Parameters
    ----------
    input_path : str or Path
        Path to the pickle file
        
    Returns
    -------
    tuple
        (graph, id_mapping, metadata)
    """
    input_path = Path(input_path)
    
    # Check if file exists
    if not input_path.exists():
        logger.error(f"Graph pickle file not found: {input_path}")
        raise FileNotFoundError(f"Graph pickle file not found: {input_path}")
    
    # Log file size
    file_size = os.path.getsize(input_path)
    file_size_mb = file_size / (1024 * 1024)
    logger.info(f"Loading graph from pickle file at {input_path} ({file_size_mb:.2f} MB)")
    
    try:
        with open(input_path, 'rb') as f:
            data_loaded = pickle.load(f)
        
        # Validate loaded data structure
        if 'graph' not in data_loaded or 'id_mapping' not in data_loaded:
            raise ValueError("Invalid pickle file format: missing 'graph' or 'id_mapping'")
        
        graph = data_loaded['graph']
        id_mapping = data_loaded['id_mapping']
        metadata = data_loaded.get('metadata', {})
        
        logger.info(f"Graph loaded successfully: {graph.number_of_nodes()} nodes, {graph.number_of_edges()} edges")
        if metadata:
            logger.info(f"Metadata keys: {list(metadata.keys())}")
        
        return graph, id_mapping, metadata
    
    except Exception as e:
        logger.error(f"Failed to load graph: {e}")
        raise
