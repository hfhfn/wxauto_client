# 微信自动回复使用说明

基于 wxauto 项目实现的微信自动回复功能，支持智能消息识别和自动响应。

## 功能特点

- 支持完全匹配和关键词匹配两种回复模式
- 支持白名单/黑名单机制
- 支持配置文件管理回复规则
- 自动避免重复回复
- 只回复文本消息，过滤其他类型消息
- 支持监听多个联系人或群聊

## 环境要求

- Windows 10/11 或 Windows Server 2016+
- 微信 3.9.X 版本
- Python 3.9+

## 安装依赖

```bash
pip install wxauto
pip install pyyaml
```

## 使用方法

### 方式一：基础版本（代码配置）

使用 `auto_reply.py`，在代码中直接配置回复规则。

1. 修改 `auto_reply.py` 中的回复规则：

```python
self.reply_rules = {
    'exact': {
        '你好': '你好！很高兴收到你的消息😊',
        # 添加更多规则...
    },
    'keyword': {
        '价格': '关于价格的问题，请稍后我会详细回复您。',
        # 添加更多规则...
    }
}
```

2. 配置需要监听的聊天对象：

```python
# 方法1：直接指定监听列表
chat_list = ['张三', '工作群', '客户A']
auto_reply.start(chat_list)

# 方法2：手动添加
auto_reply.add_listen_chat('张三')
auto_reply.add_listen_chat('工作群')
```

3. 运行脚本：

```bash
python auto_reply.py
```

### 方式二：配置文件版本（推荐）

使用 `auto_reply_with_config.py` 和 `config.yaml`，通过配置文件管理所有规则。

1. 编辑 `config.yaml` 配置文件：

```yaml
# 自动回复规则
reply_rules:
  exact:
    "你好": "你好！很高兴收到你的消息😊"
    "在吗": "在的，有什么可以帮您的吗？"

  keyword:
    "价格": "关于价格的问题，请稍后我会详细回复您。"
    "产品": "关于产品的详细信息，我稍后发给您。"

# 监听的聊天列表
listen_chats:
  - "张三"
  - "工作群"

# 白名单（留空则对所有人回复）
whitelist: []

# 黑名单
blacklist:
  - "文件传输助手"
  - "微信团队"
```

2. 运行脚本：

```bash
python auto_reply_with_config.py
```

## 配置说明

### 回复规则类型

#### 1. 完全匹配（exact）

消息内容必须完全一致才会触发回复。

```yaml
exact:
  "你好": "你好！很高兴收到你的消息😊"
  "在吗": "在的，有什么可以帮您的吗？"
```

#### 2. 关键词匹配（keyword）

消息中包含关键词就会触发回复。

```yaml
keyword:
  "价格": "关于价格的问题，请稍后我会详细回复您。"
  "产品": "关于产品的详细信息，我稍后发给您。"
```

### 白名单和黑名单

#### 白名单（whitelist）

只对白名单中的联系人自动回复。留空表示对所有人回复。

```yaml
whitelist:
  - "张三"
  - "客户A"
```

#### 黑名单（blacklist）

不对黑名单中的联系人自动回复。

```yaml
blacklist:
  - "文件传输助手"
  - "微信团队"
  - "不想回复的人"
```

### 监听聊天列表（listen_chats）

指定需要自动回复的联系人或群聊。

```yaml
listen_chats:
  - "张三"
  - "李四"
  - "工作群"
  - "客户群"
```

## 使用示例

### 示例1：客服自动回复

```yaml
reply_rules:
  exact:
    "你好": "您好！欢迎咨询，请问有什么可以帮您的？"
    "在吗": "在的，请问有什么问题吗？"

  keyword:
    "价格": "关于价格，请稍等，我马上查询给您。"
    "发货": "关于发货问题，我会尽快帮您核实。"
    "退款": "关于退款，请提供订单号，我帮您处理。"
    "客服": "我是智能客服，人工客服稍后会联系您。"

listen_chats:
  - "客户A"
  - "客户B"
  - "客户咨询群"
```

### 示例2：工作场景自动回复

```yaml
reply_rules:
  exact:
    "在吗": "在的，有事请说。"
    "收到": "好的，已收到！"

  keyword:
    "会议": "关于会议的安排，我稍后回复您。"
    "文档": "关于文档，请稍等我查看一下。"
    "紧急": "已收到，我马上处理！"

listen_chats:
  - "工作群"
  - "项目组"
```

### 示例3：个人场景自动回复

```yaml
reply_rules:
  exact:
    "在吗": "在的～"
    "忙吗": "刚好有空，请说~"

  keyword:
    "谢谢": "不客气~"
    "辛苦": "应该的，不辛苦！"

whitelist:
  - "家人群"
  - "朋友A"
  - "朋友B"
```

## 注意事项

1. **首次运行**：确保微信已登录并保持在前台或后台运行
2. **监听对象**：监听的聊天对象名称必须精确匹配
3. **避免滥用**：请合理使用自动回复功能，避免给他人造成困扰
4. **隐私安全**：不要在配置文件中存储敏感信息
5. **仅限学习**：本工具仅供学习交流使用，请勿用于商业用途

## 常见问题

### Q1: 无法连接到微信？

A: 确保微信客户端已经登录，版本为 3.9.X。如果有多个微信实例，可能需要指定具体的微信窗口。

### Q2: 为什么没有自动回复？

A: 请检查：
- 监听的聊天对象名称是否正确
- 是否在黑名单中
- 如果设置了白名单，是否在白名单中
- 回复规则是否正确配置

### Q3: 如何停止自动回复？

A: 在终端按 `Ctrl+C` 即可停止。

### Q4: 可以同时监听多个联系人吗？

A: 可以，在 `listen_chats` 中添加多个联系人或群聊即可。

### Q5: 如何避免重复回复？

A: 程序会自动记录已回复的消息ID，避免重复回复同一条消息。

## 高级用法

### 动态添加/移除监听

```python
# 添加监听
auto_reply.add_listen_chat('新联系人')

# 移除监听（需要在代码中实现）
auto_reply.wx.RemoveListenChat('联系人', close_window=True)
```

### 自定义回复逻辑

可以在 `get_reply_content` 方法中添加更复杂的逻辑：

```python
def get_reply_content(self, message_text):
    # 时间相关的回复
    import datetime
    hour = datetime.datetime.now().hour

    if '早' in message_text and 5 <= hour < 12:
        return '早上好！'
    elif '晚' in message_text and 18 <= hour < 24:
        return '晚上好！'

    # 其他规则...
    return None
```

## 免责声明

本代码仅用于 UIAutomation 技术的交流学习使用，禁止用于实际生产项目，请勿用于非法用途和商业用途！如因此产生任何法律纠纷，均与作者无关！

## 参考资料

- [wxauto 项目文档](https://github.com/cluic/wxauto)
- [Python 官方文档](https://www.python.org/)
