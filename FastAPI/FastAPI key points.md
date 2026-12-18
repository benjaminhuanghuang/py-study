# FastAPI key points

- Pydantic
- async 写法
- Depends() 依赖注入
- asyncio vs uvloop

```py
@app.post("/books", response_model=BookOut, status_code=201)
async def create_book(
    book: BookCreate,                                  # ① Pydantic：校验请求体
    user: User = Depends(get_current_user),            # ③ Depends：认证
    db: AsyncSession = Depends(get_db),                # ③ Depends：数据库会话
):
    new_book = Book(**book.model_dump(), owner_id=user.id)
    db.add(new_book)
    await db.commit()                                  # ② async：等待数据库时不阻塞
    return new_book                                    # ① Pydantic：按 BookOut 过滤响应

```

## Pydantic

Pydantic 是一个用 Python 类型注解来定义数据结构、自动校验和转换数据的库。FastAPI 用它来处理请求体和响应体
跟 Spring 对比：BookCreate 相当于 Java 的 DTO（Data Transfer Object），

## async

千万不要在 async def 里调用同步阻塞的代码，否则会卡住整个事件循环。

## Depends()

Depends() 依赖注入：把可复用的逻辑"注入"到路由里

很多路由都需要同样的东西：数据库连接、当前登录的用户、分页参数等等。Depends() 让你把这些逻辑写成一个函数，FastAPI 会在调用路由之前先执行它，再把结果传进来。

同一个请求里，同一个依赖只会执行一次，结果会被缓存复用。

```py
# 最简单的用法：复用分页参数
def pagination(skip: int = 0, limit: int = Query(20, le=100)):
    return {"skip": skip, "limit": limit}

@app.get("/books")
async def list_books(page: dict = Depends(pagination)):
    return await book_repo.list(**page)


# 数据库会话：用 yield 自动清理资源
async def get_db():
    async with SessionLocal() as session:
        yield session              # yield 之前：建立连接；把 session 交给路由使用
                                   # 请求结束后：自动执行 async with 的清理，关闭连接

@app.get("/books/{isbn}")
async def get_book(isbn: str, db: AsyncSession = Depends(get_db)):
    return await db.get(Book, isbn)

## 获取当前用户
async def get_current_user(authorization: str = Header(...)) -> User:
    token = authorization.removeprefix("Bearer ")
    user = await verify_token(token)          # 比如验证 Clerk 签发的 JWT
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user

@app.post("/books")
async def create_book(book: BookCreate, user: User = Depends(get_current_user)):
    ...   # 走到这里一定是已登录的用户

## 依赖嵌套
python
async def get_admin(user: User = Depends(get_current_user)) -> User:
    if not user.is_admin:
        raise HTTPException(status_code=403)
    return user

@app.delete("/books/{isbn}")
async def delete_book(isbn: str, admin: User = Depends(get_admin)): ...
```

## asyncio vs uvloop

asyncio 是 Python 标准库里的一个模块（Python 3.4 加入），用来写异步并发的程序。它提供了运行 async/await 代码所需的一整套基础设施，最核心的就是事件循环（event loop）。FastAPI、Uvicorn、httpx 的异步模式、各家 LLM SDK 的 async client，底层都是基于它

它是单线程的：同一时刻只有一个协程在执行，但只要大家遇到 I/O 就主动让出，就能交替推进几千个请求。这叫协作式多任务（cooperative multitasking）。

```txt
while True:
    1. 问操作系统：哪些 socket 有数据可读、可写了？
    2. 把对应的、正在等待的协程标记为"可以继续执行"
    3. 依次运行这些协程，直到它们遇到下一个 await 又暂停
```

Uvicorn 可以换成更快的 uvloop，uvloop 也是 asyncio 事件循环的一种实现
