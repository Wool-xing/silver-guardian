from app.services.ai_client import ask_ai


async def generate_brief_summary(activity_logs: list[dict]) -> str:
    if not activity_logs:
        return "今日暂无活动记录。"
    prompt = f"""你是老人活动监测助理。基于以下活动日志为家属生成每日简报摘要(50字以内):

活动日志: {activity_logs}

请生成简短中文每日简报摘要:"""
    result = await ask_ai(prompt)
    return result.strip() if result else f"今日共记录{len(activity_logs)}条活动。"
