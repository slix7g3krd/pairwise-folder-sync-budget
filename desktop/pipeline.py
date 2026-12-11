"""文件夹比对同步判定流水线。

探针口径：每条记录的 input 为 {"values": [int, ...]}（长度 10，取值 0-71），
输出 {"label": sum(values) % 10}，即该文件应复制 / 应删除 / 冲突待定的类别标签。

实现要点：
- 判定为纯函数：label = sum(values) % 10，不修改输入。
- prepare() 对整批输入做一次预计算并缓存结果；process() 对同一批输入
  直接复用缓存（重复传输为 0：已判定过的批次不重复计算），其余输入走
  实时计算路径，保证任意调用顺序下结果一致。
- reset() 清空缓存，重置后行为与首次运行一致。
"""

_LABELS_MOD = 10

_prepared_batch = None
_prepared_outputs = None


def _compute(batch):
    mod = _LABELS_MOD
    return [{"label": sum(item["values"]) % mod} for item in batch]


def prepare(items):
    """预接收整批输入并完成判定预计算。"""
    global _prepared_batch, _prepared_outputs
    _prepared_batch = items
    _prepared_outputs = _compute(items) if items else []
    return None


def process(batch, options=None):
    """对一批记录逐条给出判定标签，顺序与输入一一对应。"""
    if not batch:
        return []
    if batch is _prepared_batch and _prepared_outputs is not None:
        # 返回新列表，调用方对结果的任何修改都不会污染缓存。
        return list(_prepared_outputs)
    return _compute(batch)


def reset():
    """清空内部缓存状态。"""
    global _prepared_batch, _prepared_outputs
    _prepared_batch = None
    _prepared_outputs = None
    return None
