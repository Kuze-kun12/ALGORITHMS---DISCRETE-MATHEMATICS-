import networkx as nx
import matplotlib.pyplot as plt
import heapq

class GraphSuite:
    def __init__(self):
        # Creating a sample weighted graph
        self.G = nx.Graph()
        self.edges = [
            ('A', 'B', 4), ('A', 'C', 2), ('B', 'C', 5),
            ('B', 'D', 10), ('C', 'D', 3), ('D', 'E', 8), ('E', 'A', 7)
        ]
        for u, v, w in self.edges:
            self.G.add_edge(u, v, weight=w)

    def show_graph(self, title="Current Graph", highlighted_edges=None):
        pos = nx.spring_layout(self.G)
        plt.figure(figsize=(8, 6))
        nx.draw(self.G, pos, with_labels=True, node_color='lightblue', node_size=2000, font_size=15)
        
        labels = nx.get_edge_attributes(self.G, 'weight')
        nx.draw_networkx_edge_labels(self.G, pos, edge_labels=labels)
        
        if highlighted_edges:
            nx.draw_networkx_edges(self.G, pos, edgelist=highlighted_edges, edge_color='r', width=3)
        
        plt.title(title)
        plt.show()

    def kruskal(self):
        """Minimum Spanning Tree - Kruskal's Algorithm"""
        mst = nx.minimum_spanning_tree(self.G, algorithm='kruskal')
        print("Kruskal's MST Edges:", mst.edges(data=True))
        self.show_graph("Kruskal's MST", mst.edges())

    def prim(self):
        """Minimum Spanning Tree - Prim's Algorithm"""
        mst = nx.minimum_spanning_tree(self.G, algorithm='prim')
        print("Prim's MST Edges:", mst.edges(data=True))
        self.show_graph("Prim's MST", mst.edges())

    def boruvka(self):
        """Minimum Spanning Tree - Boruvka's Algorithm"""
        # NetworkX has Boruvka built-in via the same MST function
        mst = nx.minimum_spanning_tree(self.G, algorithm='boruvka')
        print("Boruvka's MST Edges:", mst.edges(data=True))
        self.show_graph("Boruvka's MST", mst.edges())

    def dijkstra(self, start_node='A'):
        """Shortest Path - Dijkstra's Algorithm"""
        path_lengths = nx.single_source_dijkstra_path_length(self.G, start_node)
        print(f"Dijkstra Shortest Paths from {start_node}:", path_lengths)
        self.show_graph(f"Dijkstra Source: {start_node}")

    def dials(self, start_node='A'):
        """
        Shortest Path - Dial's Algorithm 
        (Optimized Dijkstra for small integer weights)
        """
        # Dial's is essentially Dijkstra using buckets instead of a priority queue
        # For general purposes in Python, we demonstrate the logic
        max_weight = max([d['weight'] for u, v, d in self.G.edges(data=True)])
        num_nodes = self.G.number_of_nodes()
        dist = {node: float('inf') for node in self.G.nodes()}
        dist[start_node] = 0
        
        buckets = [[] for _ in range(num_nodes * max_weight + 1)]
        buckets[0].append(start_node)
        
        idx = 0
        while idx < len(buckets):
            while buckets[idx]:
                u = buckets[idx].pop(0)
                for v in self.G.neighbors(u):
                    weight = self.G[u][v]['weight']
                    if dist[v] > dist[u] + weight:
                        dist[v] = dist[u] + weight
                        buckets[dist[v]].append(v)
            idx += 1
        
        print(f"Dial's Algorithm Path Lengths from {start_node}:", dist)
        self.show_graph(f"Dial's Algorithm Result")

def menu():
    suite = GraphSuite()
    while True:
        print("\n--- Graph Algorithm Menu ---")
        print("1. Show Graph")
        print("2. Kruskal's (MST)")
        print("3. Boruvka's (MST)")
        print("4. Prim's (MST)")
        print("5. Dial's (Shortest Path)")
        print("6. Dijkstra's (Shortest Path)")
        print("7. Exit")
        
        choice = input("Select an option (1-7): ")
        
        if choice == '1': suite.show_graph()
        elif choice == '2': suite.kruskal()
        elif choice == '3': suite.boruvka()
        elif choice == '4': suite.prim()
        elif choice == '5': suite.dials()
        elif choice == '6': suite.dijkstra()
        elif choice == '7': break
        else: print("Invalid choice, try again.")

if __name__ == "__main__":
    menu()