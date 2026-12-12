import meteorjson
import pkgutil
from typing import Dict, Any, Union, List


def load_json_data(data_name: str) -> Union[List[Any], Dict[str, Any]]:
    return meteorjson.loads(pkgutil.get_data(__name__, "data/" + data_name).decode("utf-8-sig"))
