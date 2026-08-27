"""异常体系"""

class PPenguinException(Exception):
    """PPenguin基础异常类"""
    pass

class LLMException(PPenguinException):
    """LLM相关异常"""
    pass

class AgentException(PPenguinException):
    """Agent相关异常"""
    pass

class ConfigException(PPenguinException):
    """配置相关异常"""
    pass

class ToolException(PPenguinException):
    """工具相关异常"""
    pass

