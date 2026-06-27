import logging

from openai import OpenAI

from app.services.settings import Settings


logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = None
        if settings.dashscope_api_key:
            self.client = OpenAI(
                api_key=settings.dashscope_api_key,
                base_url=settings.dashscope_base_url,
            )
        logger.info("LLM mode: %s", "real" if self.client else "mock")

    def answer(self, question: str, contexts: list[dict]) -> str:
        if not self.client:
            return self._mock_answer(question=question, contexts=contexts)

        context_blocks = []
        for item in contexts:
            context_blocks.append(
                f"[{item['chunk_id']}] (page {item['page_number']}, file {item['source_file']})\n"
                f"{item['text']}"
            )

        prompt = (
            "You are a concise PDF RAG assistant.\n"
            "Answer only based on the retrieved context. "
            "If the context is insufficient, say so clearly.\n\n"
            f"Question:\n{question}\n\n"
            "Context:\n"
            + "\n\n".join(context_blocks)
        )

        try:
            response = self.client.chat.completions.create(
                model=self.settings.llm_model,
                messages=[
                    {"role": "system", "content": "You answer with grounded, factual summaries."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
            )
            logger.info("LLM mode: real")
            return response.choices[0].message.content or "未获取到模型回答。"
        except Exception as exc:
            logger.warning("LLM mode: mock, fallback reason: %s", exc)
            return self._mock_answer(question=question, contexts=contexts)

    def _mock_answer(self, question: str, contexts: list[dict]) -> str:
        if not contexts:
            return "当前没有可检索的 PDF 内容。请先上传文档后再提问。"
        preview = " ".join(item["text"][:120] for item in contexts[:2]).strip()
        return (
            f"[Mock Answer] 问题：{question}\n"
            "已根据检索到的片段生成示例回答。你可以配置 API Key 后获得真实模型输出。\n"
            f"上下文摘要：{preview}"
        )
