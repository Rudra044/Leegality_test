
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from models.database import get_db
from models.models import Node, Edge, RouteHistory
from schemas.nodes import ShortestRouteRequest
from utils.helpers import find_shortest_path

route_history = APIRouter(prefix="/routes", tags=["Routes"])

@route_history.post("/shortest")
def shortest_route(route: ShortestRouteRequest, db: Session = Depends(get_db)):

    source_node = db.query(Node).filter(Node.name == route.source).first()
    destination_node = db.query(Node).filter(Node.name == route.destination).first()
    if not source_node or not destination_node:
        raise HTTPException(status_code=400, detail="Invalid source or destination node")
    nodes = db.query(Node).all()
    edges = db.query(Edge).all()
    graph = {node.name: [] for node in nodes}
    node_names = {node.id: node.name for node in nodes}
    for edge in edges:
        source = node_names[edge.source_id]
        destination = node_names[edge.destination_id]
        graph[source].append((destination, edge.latency))
    result = find_shortest_path(graph, route.source, route.destination)
    if result is None:
        raise HTTPException(status_code=404, detail="No route exists between the given nodes")
    history = RouteHistory(source=route.source, destination=route.destination, total_latency=result["total_latency"], path=result["path"])
    try:
        db.add(history)
        db.commit()
        db.refresh(history)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Unable to save route history")
    return JSONResponse(
        content={
            "total_latency": result["total_latency"],
            "path": result["path"]
        }, status_code=200)


@route_history.get("/history")
def get_route_history(
    source: Optional[str] = None,
    destination: Optional[str] = None,
    limit: int = Query(default=10, ge=1),
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    db: Session = Depends(get_db)):

    query = db.query(RouteHistory)
    if source:
        query = query.filter(RouteHistory.source == source)
    if destination:
        query = query.filter(RouteHistory.destination == destination)
    if date_from:
        query = query.filter(RouteHistory.created_at >= date_from)
    if date_to:
        query = query.filter(RouteHistory.created_at <= date_to)
    history_records = query.order_by(RouteHistory.created_at.desc()).limit(limit).all()
    
    history_list = []
    for record in history_records:
        history_list.append({
            "id": record.id,
            "source": record.source,
            "destination": record.destination,
            "total_latency": record.total_latency,
            "path": record.path,
            "created_at": record.created_at.isoformat()
        })
    return JSONResponse(content=history_list, status_code=200)
