
from src.logger import logger
import networkx as nx
import numpy as np
from pathlib import Path
import pickle

def get_largest_connected_component(graph):
    """
    Extract the largest connected component from the graph
    
    Parameters
    ----------
    graph : networkx.Graph
        Input graph
    Returns
    -------
    networkx.Graph
        Largest connected component
    """
    logger.info("Extracting largest connected component")
    
    if nx.is_connected(graph):
        logger.info("Graph is already fully connected")
        return graph
    
    # Get all connected components sorted by size (descending)
    components = sorted(nx.connected_components(graph), key=len, reverse=True)
    
    logger.info(f"Found {len(components)} connected components")
    logger.info(f"Largest component: {len(components[0])} nodes")
    logger.info(f"Smallest component: {len(components[-1])} nodes")
    
    # Extract largest component as subgraph
    largest_cc = graph.subgraph(components[0]).copy()
    
    logger.info(f"Largest CC: {largest_cc.number_of_nodes()} nodes, {largest_cc.number_of_edges()} edges")
    
    return largest_cc



def save_embeddings(embeddings, model, id_mapping, output_dir, metadata=None):
    """
    Save embeddings and model to disk
    
    Parameters
    ----------
    embeddings : dict
        Node ID to embedding vector mapping
    model : Word2Vec
        Trained Word2Vec model
    id_mapping : dict
        Mapping from (kind, identifier) to node IDs
    output_dir : str or Path
        Directory to save outputs
    metadata : dict, optional
        Additional metadata to save
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Saving embeddings to {output_dir}")
    
    # Save embeddings as numpy array and mapping
    embeddings_path = output_dir / "node_embeddings.pkl"
    with open(embeddings_path, 'wb') as f:
        pickle.dump({
            'embeddings': embeddings,
            'id_mapping': id_mapping,
            'metadata': metadata or {}
        }, f)
    logger.info(f"Saved embeddings to {embeddings_path}")
    
    # Save Word2Vec model (for inference/similarity queries)
    model_path = output_dir / "node2vec_model.model"
    model.save(str(model_path))
    logger.info(f"Saved Word2Vec model to {model_path}")
    
    embedding_matrix = np.array([embeddings[i] for i in sorted(embeddings.keys())])
    np.save(output_dir / "embedding_matrix.npy", embedding_matrix)
    logger.info(f"Saved embedding matrix: {embedding_matrix.shape}")

def load_embeddings(embeddings_path):
    """
    Load embeddings from disk
    
    Parameters
    ----------
    embeddings_path : str or Path
        Path to embeddings pickle file
        
    Returns
    -------
    dict
        Loaded embeddings data
    """
    logger.info(f"Loading embeddings from {embeddings_path}")
    with open(embeddings_path, 'rb') as f:
        data = pickle.load(f)
    logger.info(f"Loaded embeddings for {len(data['embeddings'])} nodes")
    return data