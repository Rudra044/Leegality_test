from fastapi import FastAPI
from routers.nodes import node_route
from routers.edges import edge_route
from routers.route_history import route_history

app = FastAPI(title="Leegality")

app.include_router(node_route)
app.include_router(edge_route)
app.include_router(route_history)