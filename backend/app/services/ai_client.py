import os
import logging

logger = logging.getLogger("silver-guardian")


async def ask_ai(prompt: str, max_tokens: int = 600) -> str:
    api_key = os.getenv("DASHSCOPE_API_KEY") or os.getenv("SILVERGUARDIAN_DASHSCOPE_API_KEY")
    if not api_key:
        logger.warning("No DASHSCOPE_API_KEY set, AI features disabled")
        return ""
    try:
        from dashscope import Generation
        response = Generation.call(model=os.getenv("DASHSCOPE_MODEL", "qwen-plus"), prompt=prompt, result_format="message", max_tokens=max_tokens)
        if response.status_code == 200:
            return response.output.choices[0].message.content
        logger.error("DashScope error: %s", response.message)
        return ""
    except Exception as e:
        logger.error("AI call failed: %s", e)
        return ""
