OpenCode 里已经有模型名了，为什么还会报 401？
=================================================

我们用空目录跑了两次 OpenCode 2。第一次放好配置，没有设 Key。第二次又把地址故意填错。两次都能看到同一行：

```text
tommyapi/gpt-6.3-astra
```

所以遇到 401，我会先检查启动 OpenCode 的那个终端。先别充值，也别把 Key 贴到群里。

先查哪一项
------------

1. 运行 `opencode --version`。下面用的是 2.x 的 `providers`。还在用 1.x 的话，先看[旧版配置](https://tommyapi.com/docs/opencode/?utm_source=github&utm_medium=referral&utm_campaign=oc_setup&utm_content=oc_legacy#v1)。
2. 选一份样例：[GPT-6.3 Astra](../examples/opencode-2.astra.json) 或 [Kimi K3](../examples/opencode-2.example.json)。两份都定义了 `providers.tommyapi`，别把两份拼起来。已有配置就只核对这一项，保留其他服务商。
3. 看 `baseURL` 的结尾。这里填 `https://tommyapi.com/v1`，不用再写 `/chat/completions`。
4. 样例读的是 `TOMMYAPI_API_KEY`。这个仓库的几个 Python 调用脚本用的却是 `TOMMYAPI_KEY`，中间差了一个 `API`。

在准备启动 OpenCode 的终端里运行下面一行。它只显示变量有没有值。

```sh
python -c "import os; print('set' if os.getenv('TOMMYAPI_API_KEY', '').strip() else 'empty')"
```

显示 `empty`，先核对变量名和启动位置。换过终端或者刚改过变量，关掉旧进程再从这个终端启动。显示 `set`，还得去控制台看令牌是否有效。不要把密钥写进项目配置。

我们怎么复现的
----------------

2027 年 1 月 2 日，我们把 Linux 容器断网，分别用 OpenCode 2.6.7 和 2.7.0 测了下面这条命令。每次都换一个空目录和用户目录，文件名用 `opencode.json`。

```sh
opencode models --standalone
```

| 目录里放了什么 | 列表中包含 TommyAPI 的行 |
| --- | --- |
| 没放配置 | 没有 |
| Astra 样例，没有 Key | `tommyapi/gpt-6.3-astra` |
| Astra 样例，把地址改成完整的聊天接口 | `tommyapi/gpt-6.3-astra` |
| 换成 Kimi 样例 | `tommyapi/kimi-k3` |

这条命令能帮你看出读到了哪份配置。我们没发消息，所以没测到接口响应。

发第一条消息前，先算一笔
--------------------------

以 1 月 2 日 08:00 北京时间的 TommyAPI 默认组价格为例。每次输入 2,000 个 token、输出 500 个，按没有缓存和工具调用算：

| 型号 | 输入费 | 输出费 | 每次合计 |
| --- | ---: | ---: | ---: |
| gpt-6.3-astra | ¥0.016 | ¥0.020 | ¥0.036 |
| kimi-k3 | ¥0.006 | ¥0.0075 | ¥0.0135 |

拿 Astra 举例。账户里有 10 元，Key 最多还能用 6 元。按每次 0.036 元算，166 次共 5.976 元，第 167 次就到 6.012 元了。Key 不限额时，同样的账户余额约够 277 次。

[换个余额看能用多少次](https://tommyapi.com/pricing/compare/?utm_source=github&utm_medium=referral&utm_campaign=oc_setup&utm_content=oc_wallet#budget)。不需要登录或填 Key。新账号没有赠送余额。上表是单次请求的估算，实际价格以当下目录和账单为准。预扣、重试和缓存也会影响结果。

真正发消息会扣费。第一次先记下时间，只发一条短消息，再查控制台里这个时间段的全部请求，别漏掉重试。指定模型有硬性要求时，请先核实可用路由，文字接口故障时可能切换到 DeepSeek。

还报错就按[返回的错误码排查](https://tommyapi.com/support/?utm_source=github&utm_medium=referral&utm_campaign=oc_setup&utm_content=oc_support)。发给客服之前，删掉请求头、密钥和业务内容。
