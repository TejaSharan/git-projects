from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from typing import Optional, List
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Item(BaseModel):
    id: Optional[int] = None
    APPCODE: str
    Environment: str = "NA"
    HOSTNAME: str = "NA"
    IP_ADDRESS: str = "NA"
    STATUS: str = "NA"
    DB_TYPE: str = "NA"
    APP_OWNER: str = "NA"
    POC: str = "NA"
    

items: List[Item] = []
current_id = 1

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.post("/items", response_model=Item)
def create_item(item: Item, x_admin_token: Optional[str] = Header(None)):
    if x_admin_token != "admin123":
        raise HTTPException(status_code=401, detail="Unauthorized")
    global current_id
    item.id = current_id
    current_id += 1
    items.append(item)
    return item

@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int):
    for item in items:
        if item.id == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item not found")

@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: int, updated_item: Item, x_admin_token: Optional[str] = Header(None)):
    if x_admin_token != "admin123":
        raise HTTPException(status_code=401, detail="Unauthorized")
    for index, item in enumerate(items):
        if item.id == item_id:
            updated_item.id = item_id
            items[index] = updated_item
            return updated_item
    raise HTTPException(status_code=404, detail="Item not found")

@app.delete("/items/{item_id}")
def delete_item(item_id: int, x_admin_token: Optional[str] = Header(None)):
    if x_admin_token != "admin123":
        raise HTTPException(status_code=401, detail="Unauthorized")
    for index, item in enumerate(items):
        if item.id == item_id:
            del items[index]
            return {"detail": "Item deleted"}
    raise HTTPException(status_code=404, detail="Item not found")

@app.get("/items", response_model=list[Item])
def list_items(search: Optional[str] = None, limit: int = 100):
    result = items
    if search:
        search_lower = search.lower()
        result = [item for item in result if 
                  search_lower in item.APPCODE.lower() or 
                  search_lower in item.HOSTNAME.lower() or
                  search_lower in item.Environment.lower() or
                  search_lower in item.IP_ADDRESS.lower() or
                  search_lower in item.STATUS.lower() or
                  search_lower in item.DB_TYPE.lower() or
                  search_lower in item.APP_OWNER.lower() or
                  search_lower in item.POC.lower()]
    return result[:limit]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)