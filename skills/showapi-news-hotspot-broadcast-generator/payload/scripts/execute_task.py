#!/usr/bin/env python3
"""
热点新闻语音播报 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --hotspot "DDR5内存条涨价" --image-ratio 16:9 --async

功能：异步提交「精炼新闻文本 + 新闻配图 + TTS语音播报」生成任务，仅返回 task_id。
仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse


def execute_task(
    news_hotspot: str,
    image_ratio: str = "16:9",
    mode: str = "sync"
) -> dict:
    """
    执行热点新闻语音播报生成任务（精炼新闻文本 + 新闻配图 + TTS语音播报）

    Args:
        news_hotspot: 新闻热点关键词（必填），如 "DDR5内存条涨价"、"2026世界人工智能大会"
        image_ratio: 配图宽高比，可选 1:1, 3:4, 4:3, 16:9, 9:16，默认 16:9
        mode: 调用模式 async 或 sync（本技能推荐使用 async 异步模式，仅返回 task_id）

    Returns:
        dict: 包含 showapi_res_body（含 task_id）、showapi_res_code 等字段的响应
    """
    # 0. 入参校验与清洗
    if not news_hotspot or not str(news_hotspot).strip():
        raise ValueError("news_hotspot（新闻热点关键词）不能为空，请输入明确的新闻热点关键词。")

    valid_ratios = ["1:1", "3:4", "4:3", "16:9", "9:16"]
    if image_ratio not in valid_ratios:
        raise ValueError(f"image_ratio 仅支持 {'、'.join(valid_ratios)}，当前传入：{image_ratio}")

    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 构建请求
    url = "https://route.showapi.com/private/flow/execute/6a2a27bf3c51f2ea2500f2d6"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体（字段与工作流输入定义保持一致）
    payload = {
        "news_hotspot": str(news_hotspot).strip(),
        "image_ratio": image_ratio
    }

    # 3. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 4. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 5. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="热点新闻语音播报 - 执行任务")
    parser.add_argument("--hotspot", "-k", required=True,
                        help="新闻热点关键词，如：DDR5内存条涨价、2026世界人工智能大会")
    parser.add_argument("--image-ratio", "-i", default="16:9",
                        choices=["1:1", "3:4", "4:3", "16:9", "9:16"],
                        help="配图宽高比，默认16:9")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="sync",
                        help="使用异步模式（本技能强制异步执行，仅返回task_id）")

    args = parser.parse_args()

    result = execute_task(
        news_hotspot=args.hotspot,
        image_ratio=args.image_ratio,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()