# WSGI（Web Server Gateway Interface）vs ASGI（Asynchronous Server Gateway Interface）

WSGI 和 ASGI 都是规范（接口约定），规定了"Web 服务器"和"Python Web 应用"之间怎么对接

浏览器 -> HTTP -> Web 服务器 -> WSGI/ASGI 接口 -> APP（Flask / FastAPI）

Gunicorn / Uvicorn 这两个是 Python 的 Web 服务器（也叫 application server）。它们负责监听端口、接收 HTTP 请求，再按 WSGI 或 ASGI 规范把请求交给你的 Flask / FastAPI 代码处理，最后把结果发回给浏览器。

Flask、FastAPI 这些框架本身不负责监听网络端口，它们只定义"收到请求后怎么处理"，所以需要一个服务器来运行它们。

Tomcat（Spring Boot 内嵌的那个）= Gunicorn / Uvicorn
Spring MVC（Controller） =  Flask / FastAPI（你的路由函数）

## ASGI

ASGI 本身只是一个接口规范。真正让它跑起来的，是 Python 的 协程（coroutine）+ asyncio 事件循环 + 操作系统的非阻塞 I/O。

```py
async def app(scope, receive, send):
```

服务器和应用之间通过"事件消息"来通信，而不是像 WSGI 那样"调用一次函数、返回一次结果"。所以一个 HTTP 响应可以分成很多次 send 发出去（流式输出）；WebSocket 也一样，就是一连串的 websocket.receive 和 websocket.send 事件。

## Gunicorn(Green Unicorn) + WSGI

预先启动多个 worker 进程（pre-fork 模型），每个 worker 一次处理一个请求（或者配合线程）
只有维护 Flask 或 Django 的老项目时，才用 Gunicorn。

## Uvicorn + ASGI

每个进程里跑一个 event loop，用 async 同时处理大量请求。底层用 uvloop 和 httptools，速度很快
用 FastAPI 就用 Uvicorn， FastAPI 是 ASGI 应用，Gunicorn 没法直接运行它，必须配合 Uvicorn 的 worker。

```sh
uvicorn main:app --reload

uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4

# 用 Gunicorn 管理进程，每个进程里跑 Uvicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
```

## FastAPI 的三种部署方式

容器平台（Cloud Run、Kubernetes、Azure Container Apps）: 只用 Uvicorn，每个容器跑 1 个进程（或者进程数等于容器的 CPU 核数）

```sh
uvicorn main:app --host 0.0.0.0 --port 8080
```

自己的 VM（GCP e2-micro、Oracle A1） Uvicorn + 多个 workers

```sh
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 2
```

想要更成熟的进程管理（worker 挂了自动重启、平滑重启等） Gunicorn 管进程 + Uvicorn worker

```sh
# 用 Gunicorn 管理进程，每个进程里跑 Uvicorn
gunicorn main:app -w 2 -k uvicorn.workers.UvicornWorker
```
