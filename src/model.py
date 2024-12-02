from pgmpy.models import BayesianNetwork

def main():
    # Initialize baysian network 
    G = BayesianNetwork()                                   # G for graph
    node_container = ['a', 'b', 'c']                        # Choose nodes

    G.add_nodes_from(node_container)                        # Add node to graph G
    G.add_edges_from([('a', 'b'), ('b', 'c')])              # Create edges between nodes 

    # G.add_cpds()                                           # Add CPD (Conditional Probability Distribution) to the Bayesian Model.

    print(len(G))
    print('a' in G)