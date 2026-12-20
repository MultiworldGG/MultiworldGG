from abc import ABC, abstractmethod
from typing import NamedTuple, Callable, Generator, TYPE_CHECKING

if TYPE_CHECKING:
    from ..regions import CandyBox2Room
    from ..rules import CandyBox2RuleMethod
    from .. import CandyBox2World


class CandyBox2LocationData(NamedTuple):
    name: str
    id: int | None
    parent_region: "CandyBox2Room | None"
    rules: list["CandyBox2RuleMethod"]
    is_included: Callable[["CandyBox2World"], bool] = lambda _: True
    description: str | None = None


class CandyBox2DynamicLocationGenerator(ABC):
    @abstractmethod
    def is_valid(self, index: int) -> bool:
        pass

    @abstractmethod
    def location_name(self, index: int) -> str:
        pass

    @abstractmethod
    def base_id(self) -> int:
        pass

    @abstractmethod
    def max_index(self) -> int:
        pass

    @abstractmethod
    def location_rule(self, index: int) -> list["CandyBox2RuleMethod"]:
        pass

    @abstractmethod
    def parent_region(self, index: int) -> "CandyBox2Room":
        pass

    def location_data(self) -> Generator[CandyBox2LocationData]:
        for i in range(self.max_index()):
            if self.is_valid(i):
                yield CandyBox2LocationData(
                    name=self.location_name(i),
                    id=self.base_id() + i,
                    parent_region=self.parent_region(i),
                    rules=self.location_rule(i)
                )
