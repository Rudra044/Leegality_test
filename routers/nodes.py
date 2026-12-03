from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from models.database import get_db
from models.models import Node
from schemas.nodes import NodeCreate

node_route = APIRouter(prefix="/nodes", tags=["Node_Module"])

@node_route.post("/create-node")
def create_node(node: NodeCreate, db: Session = Depends(get_db)):

    existing_node = db.query(Node).filter(Node.name == node.name).first()
    if existing_node:
        raise HTTPException(status_code=400, detail="Node already exists")
    new_node = Node(name=node.name)
    try:
        db.add(new_node)
        db.commit()
        db.refresh(new_node)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Unable to create node")

    return JSONResponse({"id": new_node.id, "name": new_node.name}, status_code=201)
    
@node_route.get("/get-nodes")
def get_nodes(db: Session = Depends(get_db)):

    nodes = db.query(Node).all()
    node_list = []
    for node in nodes:
        node_list.append({
            "id": node.id, "name": node.name})

    return JSONResponse(content=node_list, status_code=200)
    
@node_route.delete("/delete-node/{node_id}")
def delete_node(node_id: int, db: Session = Depends(get_db)):

    node = db.query(Node).filter(Node.id == node_id).first()
    if not node:
        raise HTTPException(status_code=404, detail="Node not found")
    try:
        db.delete(node)
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Unable to delete node")

    return JSONResponse(content={"message": "Node deleted successfully"}, status_code=200)
    