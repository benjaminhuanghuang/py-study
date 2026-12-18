# Flask vs fastAPI

- Flask 是通用、老牌、自由度高的 Web 框架；

```py
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.post("/api/urls/shorten")
def shorten():
    data = request.get_json()
    long_url = data.get("longUrl")
    if not long_url:
        return jsonify(error="Long URL is required"), 400   # 自己手动校验
    return jsonify(shortUrl="abc123", longUrl=long_url)
```

- FastAPI 是专门为写 API 设计的现代框架，自带类型校验和异步支持。

```py
from fastapi import FastAPI
from pydantic import BaseModel, HttpUrl

app = FastAPI()

class ShortenRequest(BaseModel):
    longUrl: HttpUrl          # 自动校验：必填，而且必须是合法 URL

@app.post("/api/urls/shorten")
async def shorten(req: ShortenRequest):
    return {"shortUrl": "abc123", "longUrl": req.longUrl}
```

| 对比项 | Flask | FastAPI |
| --- | --- | --- |
| 诞生时间 | 2010 年 | 2018 年 |
| 底层协议 | WSGI（Web Server Gateway Interface），同步为主 | ASGI（Asynchronous Server Gateway Interface），原生支持 async/await |
| 数据校验 | 要自己写，或者另外用 Marshmallow 等库 | 用 Python 类型注解 + Pydantic 自动校验 |
| API 文档 | 要装插件 | 自动生成 OpenAPI 文档，打开 /docs 就有可交互的 Swagger UI |
| 性能 | 一般 | 处理 I/O 密集型请求（调用数据库、外部 API、LLM）时更好，因为异步不阻塞 |
| 依赖注入 | 没有内置 | 内置 Depends()，处理认证、数据库连接很方便 |
| 流式响应 / WebSocket | 能做，但比较别扭 | 原生支持 StreamingResponse、WebSocket |
| 网页模板（服务端渲染 HTML） | 内置 Jinja2，做传统网站很方便 | 能用，但不是它的重点 |
| 生态 | 非常成熟，插件极多（Flask-Login、Flask-Admin 等） | 增长很快，但历史比 Flask 短 |
| 学习曲线 | 很低，几行就能跑起来 | 也低，但要熟悉类型注解、Pydantic 和异步 |

## scenario

AI 应用后端：调用 LLM API、流式输出、RAG， 选FastAPI：异步调用 LLM 不阻塞，流式输出很顺手，现在 AI 圈的教程和项目大多用它
前后端分离的 REST API（前端用 React）： 选FastAPI
传统网站（服务端渲染页面）、管理后台 ： 选 Flask（或者 Django）
