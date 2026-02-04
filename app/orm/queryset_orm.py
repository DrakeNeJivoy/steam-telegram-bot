from os.path import split


class QuerySetORM():
    def __init__(self, data):
        self.data = data
        self.pipeline = []
        self.values_list = []
        self.filter_ops = {
            "eq": lambda *args: args[0] == args[1],
            "gte": lambda *args: args[0] >= args[1],
            "gt": lambda *args: args[0] > args[1],
            "lte": lambda *args: args[0] <= args[1],
            "lt": lambda *args: args[0] < args[1],
            "in": lambda *args: args[0] in args[1],
            "contains": lambda *args: args[1] in args[0],
            "in_range": lambda *args: args[1] <= args[0] <= args[2]
        }

    def __iter__(self):
        return iter(self.execute())

    def clone(self):
        qs = QuerySetORM(self.data)
        qs.pipeline = self.pipeline.copy()
        return qs

    def _add_step(self, name, params):
        qs = self.clone()
        qs.pipeline.append((name, params))
        return qs

    def filter(self, **kwargs):
        return self._add_step("filter", kwargs)

    def annotate(self, **kwargs):
        return self._add_step("annotate", kwargs)

    def values(self, *args):
        qs = self.clone()
        qs.values_list = args
        return qs

    def filter_execute(self, data, filters):
        result = []
        for line in data:
            for f_key, f_value in filters.items():
                parts = f_key.split("__", 1)
                field = parts[0]
                operation = parts[1] if len(parts) == 2 else 'eq'

                if operation not in self.filter_ops:
                    raise ValueError("Invalid filter operation")

                args = f_value if isinstance(f_value, (list, tuple)) else [f_value]
                if not operation:
                    operation = '=='
                if self.filter_ops[operation](line.get(field), *args):
                    result.append(line)

        return result

    def values_execute(self, data: list[dict]):
        result = []
        if not self.values_list:
            raise ValueError("No values")

        for line in data:
            extra_key = set(self.values_list) - line.keys()
            if extra_key:
                raise KeyError(
                    f"Extra key {extra_key} not found in data"
                    f"Available keys: {list(line.keys())}"
                )

            result.append({value: line[value] for value in self.values_list})

        return result

    def execute(self):
        data = self.data
        for key_pipe, param_pipe in self.pipeline:
            match key_pipe:
                case "filter":
                    data = self.filter_execute(data, param_pipe)

        data = self.values_execute(data)

        return data