"""
backend/model_config.py - 模型配置管理
"""
from typing import List, Dict, Optional
from pydantic import BaseModel


class ModelConfig(BaseModel):
    """单个模型配置"""
    id: str  # 唯一标识，如 "deepseek"
    name: str  # 显示名称，如 "DeepSeek"
    provider: str  # LLM_PROVIDER
    api_key: str  # LLM_API_KEY
    base_url: str  # LLM_BASE_URL
    model: str  # LLM_MODEL
    description: str = ""  # 模型描述
    icon: str = ""  # 图标（emoji 或 URL）


# 预定义的模型配置
PREDEFINED_MODELS: List[ModelConfig] = [
    ModelConfig(
        id="deepseek",
        name="DeepSeek",
        provider="deepseek",
        api_key="sk-7e00562ef0864ef4bb6a70ba1865e7f0",
        base_url="https://api.deepseek.com/v1",
        model="deepseek-chat",
        description="DeepSeek 深度求索 - 高性价比推理模型",
        icon="🔷"
    ),
    ModelConfig(
        id="claude",
        name="Claude Sonnet 4.5",
        provider="openai",  # New API 网关使用 OpenAI 兼容格式
        api_key="sk-MNph27R0prmPo3xYQ3ALwiHRUMcZY1PLU2FAEf0Q6LL3za6E",
        base_url="https://code.o2oe.net/v1",  # 添加 /v1 路径
        model="claude-sonnet-4-5-20250929",
        description="Claude 4.5 - Anthropic 最新旗舰模型",
        icon="🤖"
    ),
    ModelConfig(
        id="qwen",
        name="通义千问",
        provider="qwen",
        api_key="sk-52f4672926f2496aa8973fdb0fcd7b91",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        model="qwen-max",
        description="通义千问 - 阿里云大模型",
        icon="🌟"
    ),
]


class ModelManager:
    """模型管理器 - 单例模式"""
    _instance = None
    _current_model_id: str = "claude"  # 默认使用 Claude

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def get_all_models(self) -> List[Dict]:
        """获取所有可用模型（不包含敏感信息）"""
        return [
            {
                "id": m.id,
                "name": m.name,
                "description": m.description,
                "icon": m.icon,
            }
            for m in PREDEFINED_MODELS
        ]

    def get_current_model_id(self) -> str:
        """获取当前使用的模型 ID"""
        return self._current_model_id

    def set_current_model(self, model_id: str) -> bool:
        """设置当前使用的模型"""
        if any(m.id == model_id for m in PREDEFINED_MODELS):
            self._current_model_id = model_id
            return True
        return False

    def get_current_config(self) -> Optional[ModelConfig]:
        """获取当前模型的完整配置"""
        for model in PREDEFINED_MODELS:
            if model.id == self._current_model_id:
                return model
        return None

    def get_config_by_id(self, model_id: str) -> Optional[ModelConfig]:
        """根据 ID 获取模型配置"""
        for model in PREDEFINED_MODELS:
            if model.id == model_id:
                return model
        return None


# 全局单例
model_manager = ModelManager()
