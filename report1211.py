# cmd -->> pip install fastapi uvicorn python-multipart

from fastapi import FastAPI, Form, HTTPException
from pydantic import BaseModel

app = FastAPI()

products = [
    {"id": 1, "name": "키보드", "price": 35000, "stock": 10},
    {"id": 2, "name": "마우스", "price": 20000, "stock": 15},
    {"id": 3, "name": "모니터", "price": 250000, "stock": 5},
    {"id": 4, "name": "책상", "price": 150000, "stock": 3},
    {"id": 5, "name": "의자", "price": 80000, "stock": 8}
]

# cmd -->> uvicorn report1211:app --reload

''' 
문제 1. 상품 목록 조회
- GET /products
- 요청 방식: Query String
- `size`를 전달하지 않으면 전체 상품을 반환합니다.
- `size`를 전달하면 앞에서부터 해당 개수만큼 반환합니다.
- `size`가 전체 상품 개수보다 크면 전체 상품을 반환합니다.
- `size`가 0 이하이면 400으로 응답합니다.
'''

@app.get("/products")
def f01(size:int | None=None):
    if size is None:
        return products
    elif size <= 0:
        raise HTTPException(status_code=400)
    else:
        return products[:size]


'''
문제 2. 상품 상세 조회
- GET /products/{product_id}
- 상품 번호는 정수로 전달받습니다.
- 상품이 존재하면 해당 상품의 딕셔너리를 반환합니다.
- 상품이 존재하지 않으면 404로 응답합니다.
'''

@app.get("/products/{products_id}")
def f02(products_id: int):
    if not 0 < products_id <= len(products):
        raise HTTPException(
            status_code=404 ,
            detail="상품을 찾을 수 없습니다."
        )
    x = products_id - 1
    return products[x]


'''
문제 3. 상품 등록
- POST /products
- `BaseModel`을 상속받는 클래스를 사용합니다.
- 상품 번호는 서버에서 자동으로 생성합니다.
- 상품 이름은 빈 문자열 또는 공백일 수 없습니다.
- 가격은 0보다 커야 합니다.
- 재고는 0 이상이어야 합니다.
- 동일한 이름의 상품은 중복 등록할 수 없습니다.
- 등록에 성공하면 201로 응답하고 등록된 상품 정보를 반환합니다.
- 등록에 실패하면 상품을 추가하지 않습니다.
'''

class New(BaseModel):
    name: str
    price: int
    stock: int


@app.post("/products" , status_code=201)
def f03(x:New):

    x.name = x.name.strip()

    if not x.name:
        raise HTTPException(
            status_code=400 ,
            detail="상품명은 공백일 수 없습니다."
        )

    for p in products:
        if x.name == p["name"]:
            raise HTTPException(
                status_code=409 ,
                detail="동일한 상품명이 있습니다."
            )

    if x.price <= 0:
        raise HTTPException(
            status_code=400 ,
            detail="가격은 0보다 커야 합니다."
        )

    elif x.stock < 0:
        raise HTTPException(
            status_code=400 ,
            detail="재고는 0 이상이어야 합니다."
        )

    new_product = {
        "id": len(products) + 1 ,
        "name": x.name ,
        "price" : x.price ,
        "stock" : x.stock ,
    }
    products.append(new_product)

    return new_product


'''
문제 4. 상품 주문
- POST /orders
- 주문 수량은 1 이상이어야 합니다.
- 주문자 이름은 공백만 입력할 수 없습니다.
- 존재하는 상품만 주문할 수 있습니다.
- 재고보다 많은 수량을 주문할 수 없습니다.
- 주문에 성공하면 총 주문 금액을 계산하고 재고를 감소시킵니다.
- 주문에 실패하면 재고가 변경되면 안 됩니다.
'''

@app.post("/orders")
def f04(
        product_id:int = Form(...) ,
        quantity:int = Form(...) ,
        customer:str = Form(...)
):
    customer = customer.strip()

    if not quantity > 0:
        raise HTTPException(
            status_code=400 ,
            detail="주문 수량은 1 이상이어야 합니다."
        )

    if not customer:
        raise HTTPException(
            status_code=400 ,
            detail="주문자 이름은 공백일 수 없습니다."
        )

    for p in products:
        if product_id == p["id"]:
            break
    else:
            raise HTTPException(
                status_code=404 ,
                detail="존재하지 않는 상품입니다."
            )

    if quantity > p["stock"]:
        raise HTTPException(
            status_code=400 ,
            detail="재고보다 많은 수량을 주문할 수 없습니다."
        )

    p["stock"] -= quantity

    order = {
        "message" : "주문이 완료되었습니다." ,
        "customer" : customer ,
        "product_id" : product_id ,
        "product_name" : p["name"] ,
        "quantity" : quantity ,
        "total_price" : p["price"] * quantity ,
        "remaining_stock" : p["stock"]
    }

    return order