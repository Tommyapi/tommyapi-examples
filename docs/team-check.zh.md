WorkBuddy 接 TommyAPI：地址填到哪儿？报 403 还要再充钱吗？
============================================================

先停掉自动重试。已经付过钱，先对订单和余额。看到 403 就去充值，可能白跑一趟。

我们维护 TommyAPI。下面的[自检脚本](../examples/team_check.py)只算用量，列出两种地址，不读你的 Key、账户或 WorkBuddy 配置。报错直接看[这张对照表](#收到-401-或-403先看报错原文)。

接口地址：看它会不会帮你补路径
--------------------------------

在 WorkBuddy 里选自定义模型，看看高级配置里的「自定义协议」。

* 开着：它会照填入的地址发请求。用 Chat Completions 时，填完整的 `https://tommyapi.com/v1/chat/completions`。
* 关着：按[WorkBuddy 的说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Model)，它会校验并补全标准路径。检查工具最终使用的地址，末尾应该只有一段 `/chat/completions`。

如果你在写代码，SDK 要的是 `base_url`，并且会自己拼上接口路径，填 `https://tommyapi.com/v1`。把完整地址再拼一次，末尾就可能多出一段。

[复制 WorkBuddy 的完整地址和模型名](https://tommyapi.com/start/workbuddy/?utm_source=github&utm_medium=referral&utm_campaign=team_check&utm_content=kit_wb#astra)。不同版本界面可能不同。测试连接和发送消息都可能扣费。新账号没有赠送余额。

收到 401 或 403，先看报错原文
------------------------------

| 你看到的提示 | 先查这里 |
| --- | --- |
| 401 | 核对 Key 是哪家发的。刚换过 Key，再看工具有没有读到旧的环境变量。 |
| 403，用户额度不足 | 查账户余额和充值订单。付过款还没到账，保留订单号找支持，先别重复付。长对话也可能超出可用余额。 |
| 403，令牌额度不足 | 查这把 Key 的限额。账户里有钱，单独给它的额度也可能已经用完。调高限额不会增加余额。 |
| 403，没有提到额度 | 核对模型名、分组和这把 Key 的访问权限。充值未必能解决。 |

[到账户里核对余额和令牌额度](https://tommyapi.com/support/?utm_source=github&utm_medium=referral&utm_campaign=team_check&utm_content=kit_issue#error-403)。公开求助时只写错误码、模型名和打码后的提示。不要贴密钥、订单号或完整请求头。

10 元能跑多少次？
------------------

假设团队有 50 份文档，每份发 5 次请求。每次按 2,000 个输入 token 和 500 个输出 token 算，不计缓存、工具或图片。这里用 `gpt-6.3-astra` 在 2027 年 1 月 1 日 18:00 UTC 的默认组公开价举例，输入每百万 8 元，输出每百万 40 元。

每次花费 `(2000 × 8 + 500 × 40) ÷ 1000000 = 0.036` 元。250 次刚好 9 元。剩下 1 元，够再跑 27 次。

| 整批额外发出 | 总请求 | 预计费用 |
| ---: | ---: | ---: |
| 27 次 | 277 次 | 9.972 元 |
| 28 次 | 278 次 | 10.008 元 |
| 30 次 | 280 次 | 10.08 元 |

这里的额外请求指同样用量、会计费的调用。一次任务可能多次调用模型，失败的重试是否扣费要查用量记录。[把 280 次换成你的请求量，比较三款模型](https://tommyapi.com/pricing/compare/?utm_source=github&utm_medium=referral&utm_campaign=team_check&utm_content=kit_batch#calls=280&input=2000&output=500&cached=0&model=gpt-6.3-astra&model=kimi-k3&model=deepseek-v4.1-flash)。网页用当前目录里的单价。

在仓库根目录用 Python 3.10 或更新版运行。这四条都离线，第二条会提示超预算。`--extra` 是整批多发的次数。

```sh
python examples/team_check.py --extra 27
python examples/team_check.py --extra 28 --json
python examples/team_check.py --issue account
python examples/team_check.py --issue limit
```

想用刚查到的公开价重算，才加 `--live`。下面这条只读所选站点的 `/api/status` 和 `/catalog.json`，不发模型请求。`--site` 可填 `main`、`cn` 或 `sg`。

```sh
python examples/team_check.py --live --site main --model gpt-6.3-astra --tasks 50 --per-task 5 --extra 30 --input 2000 --output 500 --budget 10
```

退出码 0 表示预算够或已显示排错提示，3 表示按这组数字会超预算，2 表示参数或公开数据检查没通过。查价失败不会改用旧价。脚本不会帮你限额，也不能证明 Key 有效或模型有回答。实际费用看各次请求的用量和账单。
