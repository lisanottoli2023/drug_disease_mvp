"""
Train Node2Vec embeddings on Hetionet graph

Steps:
1. Load graph from pickle
2. Extract largest connected component
3. Configure Node2Vec hyperparameters
4. Run random walks and train embeddings
5. Save embeddings and model
"""
import sys
from pathlib import Path
import pickle
import numpy as np
import networkx as nx
from node2vec import Node2Vec

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.logger import logger
from src.graph.graph_utils import load_graph_pickle
from src.embeddings.embeddings_utils import get_largest_connected_component, save_embeddings

DATA_DIR = PROJECT_ROOT / "data"

def train_node2vec_embeddings(
    graph,
    dimensions=128,
    walk_length=80,
    num_walks=10,
    p=1,
    q=1,
    workers=4,
    window=10,
    min_count=1,
    batch_words=4
):
    """
    Train Node2Vec embeddings on the graphs
    
    Parameters
    ----------
    graph : networkx.Graph
        Input graph
    dimensions : int
        Embedding dimensions
    walk_length : int
        Length of random walks
    num_walks : int
        Number of walks per node
    p : float
        Return parameter
    q : float
        In-out parameter
    workers : int
        Number of parallel workers
    window : int
        Word2Vec window size
    min_count : int
        Minimum count for Word2Vec
    batch_words : int
        Batch size for Word2Vec
        
    Returns
    -------
    tuple
        (node2vec_model, embeddings_dict)
    """
    # Initialize Node2Vec
    logger.info("Initializing Node2Vec and generating random walks...")
    node2vec = Node2Vec(
        graph,
        dimensions=dimensions,
        walk_length=walk_length,
        num_walks=num_walks,
        p=p,
        q=q,
        workers=workers,
        quiet=False
    )
    
    # Train embeddings using Word2Vec
    logger.info("Training Word2Vec model on walks...")
    model = node2vec.fit(
        window=window,
        min_count=min_count,
        batch_words=batch_words,
        workers=workers
    )
    
    # Extract embeddings as dictionary
    logger.info("Extracting embeddings...")
    embeddings = {}
    for node in graph.nodes():
        embeddings[node] = model.wv[node]
    
    logger.info(f"Generated embeddings for {len(embeddings)} nodes")
    logger.info(f"Embedding shape: ({len(embeddings)}, {dimensions})")
    
    logger.info("=" * 60)
    logger.info("Training completed")
    logger.info("=" * 60)
    
    return model, embeddings





if __name__ == "__main__":
    graph_path = DATA_DIR / "hetionet_graph.pkl"
    logger.info(f"Loading graph from {graph_path}")
    graph, id_mapping, metadata = load_graph_pickle(graph_path)

    graph_lcc = get_largest_connected_component(graph)


    hyperparams = {
        'dimensions': 128,      # Embedding size (trade-off: quality vs memory)
        'walk_length': 80,      # Longer walks capture more context
        'num_walks': 10,        # More walks = better coverage but slower
        'p': 1,                 # Default: balanced return probability
        'q': 1,                 # Default: balanced BFS/DFS (try 0.5 for more global structure)
        'workers': 4,           # Adjust based on your CPU
        'window': 10,           # Word2Vec context window
        'min_count': 1,         # Keep all nodes
        'batch_words': 4        # Word2Vec batch size
    }
    

    model, embeddings = train_node2vec_embeddings(graph_lcc, **hyperparams)
    

    output_dir = DATA_DIR / "embeddings"
    save_embeddings(
        embeddings=embeddings,
        model=model,
        id_mapping=id_mapping,
        output_dir=output_dir,
        metadata={
            'hyperparameters': hyperparams,
            'graph_stats': {
                'num_nodes': graph_lcc.number_of_nodes(),
                'num_edges': graph_lcc.number_of_edges()
            }
        }
    )
    
    logger.info("Node2Vec training pipeline completed!")
