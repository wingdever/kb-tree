# Web 前端热更新机制

本文说明 `web/` 本地只读前端的热更新设计与实现。目标是改完源码保存后，浏览器自动呈现最新版本，无需手动重启服务或刷新页面。

## 问题拆解

静态文件（`index.html` / `app.js` / `style.css`）由服务端每次请求从磁盘读取，索引数据也每次重读，本身没有缓存层。实际需要手动重启的原因有两个：浏览器缓存了静态资源；`server.py` 作为 Python 模块在进程启动时加载，改源码不会生效。

## 设计

三层机制，各解决一层：

1. 禁用浏览器缓存：所有响应带 `Cache-Control: no-store`。
2. 前端自动刷新：页面轮询版本号，前端文件变化时执行 `location.reload()`。
3. 服务端自重启：`server.py` 变化时进程自行 execv，加载新代码。

不引入 WebSocket：标准库 `ThreadingHTTPServer` 没有推送能力，1.2 秒轮询对本地开发工具足够，且不增加依赖。

## 实现

### 版本号

`server.py` 的 `code_version()` 取四个被监控文件的 `st_mtime_ns` 最大值，通过 `GET /api/version` 输出。前端 `watchCode()` 每 1200ms 取一次，首次记录基线，后续变化即刷新页面。

被监控文件为 `server.py`、`index.html`、`app.js`、`style.css`。

### 服务端自重启

`watch_source()` 是独立守护线程，每 0.8 秒检查 `server.py` 的 `st_mtime_ns`。变化时等待 0.4 秒再确认一次（防抖，避开编辑器多次写入），然后用 `os.execv` 以当前解释器和源码路径重启进程，并去掉 `--open` 参数以免重复打开浏览器。

线程在 `serve()` 中启动。单元测试只导入 `server` 并调用 `Handler`，不会启动该线程。

### 响应头

页面与 API 响应统一带 `Cache-Control: no-store`，在 `Handler._json()` 和 `Handler._file()` 中设置。

## 边界

- 刷新延迟最多 1.2 秒；`server.py` 重启有短暂不可用窗口，重启期间的失败请求由前端忽略。
- 页面刷新会丢失当前视图状态，如图谱焦点。
- 索引数据文件不在监控列表：它们每次请求都重读，但重建索引后需手动刷新页面才能看到新数据。
- 防抖窗口 0.4 秒针对常规保存；若编辑器以多次原子写入保存，可能触发多次重启。

## 验证

- `node --check web/web/app.js`
- `python3 -m unittest discover -s web/tests -p 'test_*.py'`
- HTTP 实测 `/`、`/app.js`、`/api/version` 的 `Cache-Control` 与版本号
- 启动独立子进程后 touch `server.py`，确认日志出现「检测到 server.py 变更，正在重启…」且进程重新监听
