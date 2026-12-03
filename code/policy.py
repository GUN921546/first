def parse_runtime(spec):
    """TASK-1A: teaching runtime spec:str -> (os_arch:str, python_tag:str, abi_tag:str).

    Format 'os_arch|python_tag|abi_tag', e.g. 'linux_x86_64|cp39|cp39'.
    Strip surrounding whitespace; also strip each field.
    Reject empty or malformed specs (wrong number of fields, empty field)
    with ValueError. No filesystem or network I/O.
    """
    # 0) 输入必须是字符串，否则无法按教学格式解析。
    if not isinstance(spec, str):
        raise ValueError('runtime spec must be a string, got %r' % (type(spec).__name__,))

    # 1) 先去掉整段首尾空白；整段为空即非法。
    text = spec.strip()
    if not text:
        raise ValueError('empty runtime spec')

    # 2) 按竖线拆分，字段数量必须恰好是 3（两段或四段都要失败，不补默认值）。
    parts = text.split('|')
    if len(parts) != 3:
        raise ValueError('runtime spec must have 3 fields, got %d: %r' % (len(parts), spec))

    # 3) 每个字段单独去空白，任一为空即非法（例如 'linux_x86_64||cp39'）。
    fields = [part.strip() for part in parts]
    for index, value in enumerate(fields, start=1):
        if not value:
            raise ValueError('runtime spec field %d is empty: %r' % (index, spec))

    # 4) 返回三元组。
    return (fields[0], fields[1], fields[2])


def classify_compatibility(artifact, host):
    """TASK-1B: artifact:dict, host:dict -> one of
    'compatible' | 'abi-mismatch' | 'missing-library' | 'env-missing'.

    Check in this exact order:
    1) If artifact os_arch or python_tag or abi_tag != host counterparts
       -> 'abi-mismatch'
    2) Else if any name in artifact['libs'] is absent from host['libs']
       -> 'missing-library'
    3) Else if any key in artifact['env'] is missing from host['env']
       or has an empty string value there -> 'env-missing'
    4) Else 'compatible'

    Teaching classifier, not a complete security/loader model.
    Pure function, no I/O.
    """
    # 规则 1：三个标记逐个精确字符串比较。任一不等即 abi-mismatch。
    # 注意先做这一步，所以"标记不同且同时缺库"仍然归为 abi-mismatch。
    # 本课不把 cp39 与 abi3 视为自动兼容，必须完全相等才算通过。
    for key in ('os_arch', 'python_tag', 'abi_tag'):
        if artifact.get(key) != host.get(key):
            return 'abi-mismatch'

    # 规则 2：artifact 声明的每个库名都必须出现在主机库里。
    host_libs = host.get('libs') or []
    for lib_name in artifact.get('libs') or []:
        if lib_name not in host_libs:
            return 'missing-library'

    # 规则 3：artifact['env'] 的键只用于声明"需要哪些键"，
    # 分类时只看主机是否提供了非空值——键缺失或值为 "" 都算 env-missing。
    host_env = host.get('env') or {}
    for env_key in (artifact.get('env') or {}):
        if env_key not in host_env or host_env[env_key] == '':
            return 'env-missing'

    # 规则 4：以上三条都不成立。仅表示教学目录层面的标记/库/环境都满足，
    # 不代表真实模型可部署，也没有启动任何容器。
    return 'compatible'
