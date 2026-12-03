def find_shortest_path(graph, source, destination):

    distances = {node: float("inf") for node in graph}
    previous = {}
    visited = set()

    distances[source] = 0

    while len(visited) < len(graph):

        current_node = min(
            (node for node in graph if node not in visited),
            key=lambda node: distances[node],
            default=None
        )

        if current_node is None or distances[current_node] == float("inf"):
            break

        visited.add(current_node)

        if current_node == destination:
            break

        for neighbor, latency in graph[current_node]:

            if neighbor in visited:
                continue

            new_distance = distances[current_node] + latency

            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = current_node

    if distances[destination] == float("inf"):
        return None

    path = []
    current_node = destination

    while current_node != source:
        path.append(current_node)
        current_node = previous[current_node]

    path.append(source)
    path.reverse()

    return {
        "total_latency": distances[destination],
        "path": path
    }