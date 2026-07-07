"""Strategy registry pattern for mapping XML tags to extraction strategies."""

from typing import Dict, Callable, Optional, Any
from xml.etree import ElementTree as ET


class StrategyRegistry:
    """Registry for mapping XML tags to extraction strategies."""
    
    def __init__(self):
        self._strategies: Dict[str, Callable] = {}
    
    def register(self, tag: str, strategy: Callable) -> None:
        """Register a strategy for a specific XML tag."""
        self._strategies[tag] = strategy
    
    def get(self, tag: str) -> Optional[Callable]:
        """Get the strategy for a specific XML tag."""
        return self._strategies.get(tag)
    
    def has_strategy(self, tag: str) -> bool:
        """Check if a strategy is registered for a tag."""
        return tag in self._strategies
    
    def list_strategies(self) -> Dict[str, Callable]:
        """Return all registered strategies."""
        return self._strategies.copy()
    
    def unregister(self, tag: str) -> None:
        """Remove a strategy for a specific tag."""
        if tag in self._strategies:
            del self._strategies[tag]


# Global registry instance
registry = StrategyRegistry()
