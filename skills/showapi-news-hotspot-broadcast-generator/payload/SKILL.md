---
name: showapi-news-hotspot-broadcast-generator
description: 输入新闻热点关键词，自动完成意图解析、检索关键词生成、联网搜索、素材智能清洗、新闻体改写与风格精炼，并生成新闻配图与TTS语音播报；适用于新媒体热点资讯创作、图文新闻生成、语音播报制作、内容自动化生产场景
dependency:
  python: []
---

# 热点新闻语音播报

## 任务目标
- 输入新闻热点关键词，一键生成「精炼新闻文本 + 新闻配图 + TTS语音播报」三合一成品
- 具备热点意图深度解析、检索关键词生成、联网搜索、素材智能清洗、新闻体改写融合、风格精炼、配图生成、语音合成全链路能力
- 触发场景：新媒体热点资讯创作、图文新闻生成、语音播报制作、内容自动化生产

## 能力组成

### 能力流程描述
该技能以用户输入的新闻热点关键词（news_hotspot，必填）与配图宽高比（image_ratio，选填，默认 16:9）为起点，按以下 11 个步骤串联执行，除启动时的参数输入外全程自动化：

1. **热点意图深度解析（step_1_intent_analyzer）**：解析新闻热点的主题、角度与成功标准，产出结构化意图分析结果与后续行动建议。
2. **检索关键词生成（step_2_generate_keywords）**：基于结构化意图中的 topics（新闻角度）与分析结论，生成适合联网检索的新闻搜索关键词。
3. **联网搜索新闻（step_3_search_news，系统API 3395）**：使用检索关键词联网搜索，抓取实时新闻原始素材数据。
4. **新闻素材智能清洗（step_4_news_material_clean）**：结合结构化意图对原始素材去重、剔除冗余与低质信息，整理出关键实体、事实条目与事件时间线。
5. **新闻体改写与融合（step_5_news_rewrite）**：基于清洗后的事实内容、关键实体与逻辑时间线，按标准新闻体改写融合成稿。
6. **风格精炼与冗余剔除（step_6_news_style_refine）**：依据意图解析产出的成功标准对稿件二次精炼，剔除冗余话术，形成可直接播报的终稿文本（refined_news_text）。
7. **配图提示词生成（step_7_news_image_prompt_generate）**：综合结构化意图、关键实体、新闻标题与导语，生成新闻配图的文生图提示词。
8. **启动配图生成任务（step_8_generate_image，系统API 3373）**：按用户指定的宽高比（image_ratio）提交文生图任务。
9. **轮询配图生成状态（step_9_poll_image_status）**：每 5 秒轮询一次，最长等待 600 秒，直至任务状态为 SUCCEEDED，取得新闻配图URL。
10. **启动TTS语音合成任务（step_10_generate_audio，系统API 3322）**：将精炼终稿文本提交语音合成任务（模型 glm-tts，音色 tongtong，wav 格式，语速 1，音量 1）。
11. **轮询语音合成状态（step_11_poll_audio_status）**：每 5 秒轮询一次，最长等待 600 秒，直至任务状态为 SUCCEEDED，取得语音播报URL。

**数据流转方式**：上游节点的结构化结果（意图分析、新闻角度、关键实体、时间线、标题、导语）通过参数模板逐级注入下游节点；风格精炼完成后，「文生图」与「TTS语音合成」两条支线并行执行，最终汇聚输出精炼新闻文本、新闻配图URL、语音播报URL三项成品。

**人机协作节点**：仅需用户在启动时提供新闻热点关键词与配图比例（可选），其余解析、搜索、写作、配图、配音环节均自动完成。

### 技能能力组成流程图

```mermaid
flowchart TD
    A["用户输入<br/>news_hotspot: 新闻热点关键词(必填)<br/>image_ratio: 配图宽高比(默认16:9)"] --> B["step_1 热点意图深度解析"]
    B --> C["step_2 检索关键词生成"]
    C --> D["step_3 联网搜索新闻<br/>(系统API 3395)"]
    D --> E["step_4 新闻素材智能清洗"]
    E --> F["step_5 新闻体改写与融合"]
    F --> G["step_6 风格精炼与冗余剔除"]
    G --> M["refined_news_text<br/>精炼新闻文本"]
    G --> H["step_7 配图提示词生成"]
    H --> I["step_8 启动配图生成任务<br/>(系统API 3373)"]
    I --> J["step_9 轮询配图生成状态<br/>间隔5s / 超时600s"]
    J --> N["generated_image_url<br/>新闻配图URL"]
    G --> K["step_10 启动TTS语音合成任务<br/>(系统API 3322, glm-tts/tongtong/wav)"]
    K --> L["step_11 轮询语音合成状态<br/>间隔5s / 超时600s"]
    L --> O["generated_audio_url<br/>语音播报URL"]
```

官方流程图原图：

![技能能力组成流程图](https://oss.showapi.com/workflow/6a106f749e64f2c76379baf4/6a2a27bf3c51f2ea2500f2d6/snapshot/flow_chart/cb0ae79390.jpg?t=1783304246)

## 前置准备
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包
- 预估费用：约 0.28 元/次（包含网络搜索、文生图、语音生成等费用，实际费用会有一定波动）

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6a2a27bf3c51f2ea2500f2d6"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现精炼新闻文本、新闻配图与语音播报音频。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户需求**
   获取新闻热点关键词（必填，如"DDR5内存条涨价"、"2026世界人工智能大会"），确认配图宽高比（选填，默认 16:9，可选 1:1、3:4、4:3、16:9、9:16）。

2. **异步提交生成任务**
   调用脚本异步执行新闻图文与语音播报生成任务，**仅返回唯一 task_id**，不阻塞等待。
   调用示例：
   ```bash
   python scripts/execute_task.py --hotspot "DDR5内存条涨价" --image-ratio 16:9 --async
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**，直至获取完整结果。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```
4. 等待结果完成
   必须轮询直到完成。

5. **结果解析与落地应用**
   提取 refined_news_text（精炼新闻文本）、generated_image_url（新闻配图URL）、generated_audio_url（语音播报URL）三项成品，直接用于新媒体内容发布或二次创作。

6. 生成html页面
   生成一个简单的html页面来融合返回的主要信息，特别是图片与语音播报音频（配置为音频播放器）。

## 使用示例
### 示例1：科技财经热点资讯播报
- 输入：热点关键词"DDR5内存条涨价"，配图比例 16:9
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：精炼新闻终稿 + 横版新闻配图 + TTS语音播报
- 配置要点：image_ratio=16:9，适配公众号头图与横版视频封面

### 示例2：大会类热点图文新闻
- 输入：热点关键词"2026世界人工智能大会"，配图比例 1:1
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：方图新闻卡片 + 可直接播放的播报语音
- 配置要点：image_ratio=1:1，适配朋友圈/社群转发卡片场景

### 示例3：短视频热点口播内容
- 输入：跟进当日热点关键词，配图比例 9:16
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：竖版配图 + 口播文本与TTS音频，可直接用于短视频配音
- 配置要点：image_ratio=9:16，适配抖音/视频号竖版场景

## 生成效果示例
### 描述
技能运行完成后输出三项核心成品：
- **refined_news_text（精炼新闻文本）**：Markdown 格式的播报终稿。该文本经过联网搜索、素材清洗、新闻体改写与冗余剔除多道工序，语言符合新闻播报风格，可直接用于发布或作为口播稿。
- **generated_image_url（新闻配图URL）**：依据新闻标题、导语与关键实体自动生成提示词，并按指定宽高比（如 16:9、1:1、9:16）生成的新闻配图文件访问地址。
- **generated_audio_url（语音播报URL）**：由 glm-tts 模型（音色 tongtong）将精炼终稿合成的语音播报音频访问地址，wav 格式。

可视化呈现方式：可将新闻配图直接嵌入图文页面，将语音播报 URL 配置为音频播放器，形成「图文 + 语音」一体化的热点资讯页面，适合公众号、社群、短视频等多渠道分发。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

![生成效果示例1](https://oss.showapi.com/workflow/6a106f749e64f2c76379baf4/6a2a27bf3c51f2ea2500f2d6/snapshot/caseImgs/bdb66775e1.png?t=1782657053)

![生成效果示例2](https://oss.showapi.com/workflow/6a106f749e64f2c76379baf4/6a2a27bf3c51f2ea2500f2d6/snapshot/caseImgs/962586d2c1.png?t=1782657057)

![生成效果示例3](https://oss.showapi.com/workflow/6a106f749e64f2c76379baf4/6a2a27bf3c51f2ea2500f2d6/snapshot/caseImgs/4612ee736b.png?t=1786947231)

接口返回 JSON 示例（任务完成后查询所得）：
```json
{
  "showapi_res_body": {
    "refined_news_text": "**DDR5内存条价格持续上涨** 受上游产能调整与AI服务器需求激增影响，近期DDR5内存条现货价格连续走高……（Markdown格式精炼新闻终稿，剔除冗余话术后的播报稿）",
    "generated_image_url": "https://oss.showapi.com/.../generated_image_xxx.png",
    "generated_audio_url": "https://oss.showapi.com/.../generated_audio_xxx.wav"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交新闻图文与语音播报生成任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
```json
{
  "showapi_res_body": {
    "refined_news_text": "剔除冗余话术后的播报终稿文本（Markdown格式）",
    "generated_image_url": "生成的新闻配图文件访问地址",
    "generated_audio_url": "生成的TTS语音播报音频文件访问地址"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 注意事项
1. news_hotspot 为必填项，需输入明确的新闻热点关键词，如"DDR5内存条涨价"、"2026世界人工智能大会"。
2. image_ratio 为选填项，默认 16:9，可选值：1:1、3:4、4:3、16:9、9:16。
3. 所有任务**强制异步执行**，不支持同步模式。
4. 轮询查询过程中，**每次获取接口返回数据后，立即将主要内容反馈给用户**。
5. 配图与语音生成内部轮询超时上限均为 600 秒（间隔 5 秒），若上游任务失败需重新提交整个任务。
6. 新闻内容由联网搜索与AI改写生成，发布前建议人工复核事实准确性与时效性。
7. 预估费用约 0.28 元/次（包含网络搜索、文生图、语音生成等费用），实际费用会有一定波动。
8. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。