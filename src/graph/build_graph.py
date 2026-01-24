"""
Build NetworkX graph from processed Hetionet data
"""
import sys
from pathlib import Path
import json
import networkx as nx

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.logger import logger  # noqa: E402

from src.graph.graph_utils import (  # noqa: E402
    filter_nodes_by_kind,
    filter_edges_based_on_nodes,
    id_mapping_for_nodes,
    qc_nodes_edges,
    save_graph_pickle
)

DATA_DIR = PROJECT_ROOT / "data"


def build_hetionet_graph(
    nodes_path,
    edges_path,
    allowed_node_kinds=None,
    output_path=None
):
    """
    Build NetworkX MultiGraph from processed Hetionet data
    
    Parameters
    ----------
    nodes_path : str or Path
        Path to nodes JSON file
    edges_path : str or Path
        Path to edges JSON file
    allowed_node_kinds : set, optional
        Filter to specific node kinds (e.g., {'Compound', 'Disease', 'Gene'})
    output_path : str or Path, optional
        Path to save the graph pickle file
        
    Returns
    -------
    tuple
        (graph, id_mapping, qc_results)
    """
    logger.info("=" * 60)
    logger.info("Starting graph construction")
    logger.info("=" * 60)
    
    # Load nodes and edges
    logger.info(f"Loading nodes from {nodes_path}")
    with open(nodes_path, 'r') as f:
        nodes = json.load(f)
    
    logger.info(f"Loading edges from {edges_path}")
    with open(edges_path, 'r') as f:
        edges = json.load(f)
    
    logger.info(f"Loaded {len(nodes)} nodes and {len(edges)} edges")
    
    # Filter nodes by kind if specified
    if allowed_node_kinds:
        logger.info(f"Filtering nodes to kinds: {allowed_node_kinds}")
        nodes, valid_node_ids = filter_nodes_by_kind(nodes, allowed_node_kinds)
        
        # Filter edges to match filtered nodes
        edges = filter_edges_based_on_nodes(edges, valid_node_ids)
    
    # Create ID mapping (kind, identifier) -> integer
    id_mapping = id_mapping_for_nodes(nodes)
    
    # Build NetworkX MultiGraph (undirected, allows parallel edges)
    logger.info("Building NetworkX MultiGraph")
    G = nx.MultiGraph()
    
    # Add nodes with metadata
    for node in nodes:
        node_id = id_mapping[(node['kind'], node['identifier'])]
        G.add_node(
            node_id,
            kind=node['kind'],
            identifier=node['identifier'],
            name=node['name'],
            aliases=node.get('aliases', [])
        )
    
    # Add edges with metadata
    for edge in edges:
        source_id = id_mapping[(edge['source_kind'], edge['source_id'])]
        target_id = id_mapping[(edge['target_kind'], edge['target_id'])]
        
        G.add_edge(
            source_id,
            target_id,
            edge_type=edge['type']
        )
    
    logger.info(f"Graph built: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    
    # Quality control checks
    qc_results = qc_nodes_edges(nodes, edges)
    
    # Graph connectivity stats
    if G.number_of_nodes() > 0:
        is_connected = nx.is_connected(G)
        num_components = nx.number_connected_components(G)
        logger.info(f"Graph connectivity: Connected={is_connected}, Components={num_components}")
        
        qc_results['is_connected'] = is_connected
        qc_results['num_components'] = num_components
    
    # Save graph if output path provided
    if output_path:
        save_graph_pickle(
            graph=G,
            id_mapping=id_mapping,
            output_path=output_path,
            metadata=qc_results
        )
    
    logger.info("=" * 60)
    logger.info("Graph construction completed")
    logger.info("=" * 60)
    
    return G, id_mapping, qc_results


if __name__ == "__main__":
    nodes_path = DATA_DIR / "nodes.json"
    edges_path = DATA_DIR / "edges.json"
    output_path = DATA_DIR / "hetionet_graph.pkl"
    allowed_kinds = {'Compound', 'Disease', 'Gene'}
    
    graph, id_mapping, qc_stats = build_hetionet_graph(
        nodes_path=nodes_path,
        edges_path=edges_path,
        allowed_node_kinds=allowed_kinds,
        output_path=output_path
    )
    
    logger.info(f"Final graph: {graph.number_of_nodes()} nodes, {graph.number_of_edges()} edges")
