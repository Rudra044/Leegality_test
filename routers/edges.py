from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from models.database import get_db
from models.models import Node, Edge
from schemas.nodes import EdgeCreate

edge_route = APIRouter(prefix="/edges", tags=["Edges"])

@edge_route.post("/create-edge")
def create_edge(edge: EdgeCreate, db: Session = Depends(get_db)):

    source_node = db.query(Node).filter(Node.name == edge.source).first()
    destination_node = db.query(Node).filter(Node.name == edge.destination).first()

    if not source_node:
        raise HTTPException(status_code=400, detail="Source node does not exist")

    if not destination_node:
        raise HTTPException(status_code=400, detail="Destination node does not exist")

    existing_edge = db.query(Edge).filter(Edge.source_id == source_node.id, Edge.destination_id == destination_node.id).first()

    if existing_edge:
        raise HTTPException(status_code=400, detail="Edge already exists")

    new_edge = Edge(
        source_id=source_node.id,
        destination_id=destination_node.id,
        latency=edge.latency
    )

    try:
        db.add(new_edge)
        db.commit()
        db.refresh(new_edge)

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Unable to create edge")

    return JSONResponse(
        content={
            "id": new_edge.id,
            "source": source_node.name,
            "destination": destination_node.name,
            "latency": new_edge.latency
        },
        status_code=201
    )
    
@edge_route.get("/get-edges")
def get_edges(db: Session = Depends(get_db)):

    edges = db.query(Edge).all()
    edge_list = []
    for edge in edges:
        source_node = db.query(Node).filter(Node.id == edge.source_id).first()
        destination_node = db.query(Node).filter(Node.id == edge.destination_id).first()
        edge_list.append({
            "id": edge.id,
            "source": source_node.name,
            "destination": destination_node.name,
            "latency": edge.latency
        })

    return JSONResponse(
        content=edge_list,
        status_code=200
    )
    
@edge_route.delete("/delete-edge/{edge_id}")
def delete_edge(edge_id: int, db: Session = Depends(get_db)):

    edge = db.query(Edge).filter(Edge.id == edge_id).first()
    if not edge:
        raise HTTPException(status_code=404, detail="Edge not found")
    try:
        db.delete(edge)
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Unable to delete edge")

    return JSONResponse(
        content={"message": "Edge deleted successfully"},
        status_code=200
    )