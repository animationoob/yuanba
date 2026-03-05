import configparser
import ast
from typing import Any, Dict, Optional

class ConfigManager:
    def __init__(self, file_path: str):
        """初始化配置管理器，自动加载配置文件"""
        self.config = configparser.ConfigParser()
        self.config.read(file_path, encoding='utf-8')

    def get_value(
        self,
        section: str,
        key: str,
        default: Any = None,
        dtype: type = str
    ) -> Any:
        """
        通用配置获取方法，支持类型转换
        :param section: 配置模块名（如mysql/cors）
        :param key: 配置项名
        :param default: 默认值（当配置不存在时返回）
        :param dtype: 目标类型（支持str/int/float/bool/list）
        """
        try:
            if dtype == bool:
                return self.config.getboolean(section, key, fallback=default)
            elif dtype == int:
                return self.config.getint(section, key, fallback=default)
            elif dtype == float:
                return self.config.getfloat(section, key, fallback=default)
            elif dtype == list:
                return self.get_list(section, key, default)
            else:
                return self.config.get(section, key, fallback=default)
        except (ValueError, configparser.Error) as e:
            print(f"配置解析错误: {e}")
            return default

    def get_list(self, section: str, key: str, default: list = None) -> list:
        """安全获取列表类型配置（如allow_origins）"""
        try:
            raw = self.config.get(section, key, fallback="")
            return ast.literal_eval(raw) if raw else (default or [])
        except (SyntaxError, ValueError):
            return default or []

    def __getattr__(self, section: str) -> Dict[str, Any]:
        """动态访问配置模块（如config.mysql返回字典）"""
        if section in self.config.sections():
            return {k: self.get_value(section, k) for k in self.config.options(section)}
        raise AttributeError(f"未找到配置模块: {section}")
    

# ---------- 全局访问点 ----------
_g_cfg: Optional[ConfigManager] = None          # 延迟初始化

def init_config(file_path: str) -> None:
    """由主程序启动时调用一次，完成全局配置加载"""
    global _g_cfg
    _g_cfg = ConfigManager(file_path)

class _Proxy:
    """
    代理类，把任意属性访问转发到真正的 ConfigManager 实例上；
    这样用户代码始终 `from config import cfg` 即可，无需关心初始化时机。
    """
    def __getattr__(self, item: str):
        if _g_cfg is None:
            raise RuntimeError('配置尚未初始化，请先调用 init_config(path)')
        return getattr(_g_cfg, item)

cfg = _Proxy()  
