def _parse_pairs(section, label):
    """把 'name=value,name=value' 解析成字典。label 用于错误信息（库 / 环境）。"""
    # 清单为空（例如 'a|b|c;;KEY=v' 的中间段）必须失败，不能当成空清单放行。
    if not section.strip():
        raise ValueError('%s list is empty' % label)

    result = {}
    for raw in section.split(','):
        pair = raw.strip()
        if not pair:
            raise ValueError('empty pair in %s list' % label)

        # 必须在"第一个等号"处拆，取值里再出现等号也不会被切断。
        if '=' not in pair:
            raise ValueError('%s pair lacks "=": %r' % (label, raw))
        name, _, value = pair.partition('=')
        name = name.strip()
        value = value.strip()

        if not name:
            raise ValueError('%s name is empty: %r' % (label, raw))
        # 版本或取值为空串都不是可用值，不补默认值。
        if not value:
            raise ValueError('%s value is empty: %r' % (label, raw))
        if name in result:
            raise ValueError('duplicate %s name: %r' % (label, name))

        result[name] = value
    return result


def build_lock(spec):
    """TASK-2A: teaching lock spec:str -> dict with
    os_arch, python_tag, abi_tag, libs, env.

    Format:
    os_arch|python_tag|abi_tag;lib=version,lib=version;KEY=value,KEY=value
    Example:
    linux_x86_64|cp39|cp39;libc.so.6=2.31,libvision.so.1=1.4.0;MODEL_HOME=/opt/models

    Strip surrounding whitespace of the whole spec and of each field.
    There must be exactly three semicolon-separated sections.
    Section 1 must have exactly three non-empty pipe fields.
    Sections 2 and 3 must each contain at least one name=value pair.
    Split each pair on the first '='. Names and values must be non-empty
    after strip. Duplicate library names or environment keys raise ValueError.
    Empty environment values are not usable and must raise ValueError.
    Reject malformed specs with ValueError. No filesystem or network I/O.
    """
    # 0) 输入必须是字符串。
    if not isinstance(spec, str):
        raise ValueError('lock spec must be a string, got %r' % (type(spec).__name__,))

    # 1) 先去掉整段首尾空白；整段为空即非法。
    text = spec.strip()
    if not text:
        raise ValueError('empty lock spec')

    # 2) 按分号拆分，段数必须恰好是 3。
    sections = text.split(';')
    if len(sections) != 3:
        raise ValueError('lock spec must have 3 sections, got %d: %r' % (len(sections), spec))
    sections = [section.strip() for section in sections]

    # 3) 第一段按竖线拆成三个标记，逐项去空白后都不能为空。
    marks = sections[0].split('|')
    if len(marks) != 3:
        raise ValueError('section 1 must have 3 pipe fields, got %d' % (len(marks),))
    marks = [mark.strip() for mark in marks]
    for index, mark in enumerate(marks, start=1):
        if not mark:
            raise ValueError('section 1 field %d is empty: %r' % (index, spec))

    # 4) 第二段是库名=版本，第三段是环境键=非空值。
    libs = _parse_pairs(sections[1], 'library')
    env = _parse_pairs(sections[2], 'environment')

    # 5) 返回教学锁字典，键顺序与框架约定一致。
    return {
        'os_arch': marks[0],
        'python_tag': marks[1],
        'abi_tag': marks[2],
        'libs': libs,
        'env': env,
    }


def classify_reproduction(lock, candidate):
    """TASK-2B: lock:dict, candidate:dict -> one of
    'lock-mismatch' | 'host-drift' | 'isolation-missing' | 'reproduced'.

    Check in this exact order:
    1) If candidate os_arch or python_tag or abi_tag != lock counterparts,
       or set(lock libs names) != set(candidate libs names),
       or set(lock env keys) != set(candidate env keys)
       -> 'lock-mismatch'
    2) Else if any library version differs, or any environment value differs,
       or either side has an empty-string environment value
       -> 'host-drift'
    3) Else if candidate isolation != 'isolated'
       or leaked_host_paths is a non-empty list
       -> 'isolation-missing'
    4) Else 'reproduced'

    Teaching classifier, not a real container runtime or loader.
    Pure function, no I/O. Use exact string comparison.
    """
    # 规则 1：先确认"对照的是不是同一份被声明的对象"。
    # 三个标记任一不等，或库名集合、环境键集合不同，都属于合同不同。
    # 注意这里比的是名字集合，不是版本；多一个库或少一个库都先归为 lock-mismatch。
    for key in ('os_arch', 'python_tag', 'abi_tag'):
        if candidate.get(key) != lock.get(key):
            return 'lock-mismatch'

    lock_libs = lock.get('libs') or {}
    candidate_libs = candidate.get('libs') or {}
    if set(lock_libs) != set(candidate_libs):
        return 'lock-mismatch'

    lock_env = lock.get('env') or {}
    candidate_env = candidate.get('env') or {}
    if set(lock_env) != set(candidate_env):
        return 'lock-mismatch'

    # 规则 2：集合已相同，只可能是清单发生了漂移。
    # 空字符串不是可用值——键还在但值变成 ""，按取值不匹配归 host-drift。
    # 即使同时还没隔离，也因为在规则 2 就已命中，不会走到规则 3。
    for lib_name, locked_version in lock_libs.items():
        if candidate_libs[lib_name] != locked_version:
            return 'host-drift'

    for env_key, locked_value in lock_env.items():
        current_value = candidate_env[env_key]
        if locked_value == '' or current_value == '' or current_value != locked_value:
            return 'host-drift'

    # 规则 3：只有精确等于 'isolated' 才被承认为隔离快照；
    # unpacked-host、缺省或其他标记都不算。泄漏路径只要有一条也不算。
    if candidate.get('isolation') != 'isolated':
        return 'isolation-missing'
    if candidate.get('leaked_host_paths') or []:
        return 'isolation-missing'

    # 规则 4：以上三条都不成立。仅表示按本课四条规则对照通过，
    # 不代表真实模型可部署，也不代表 Docker 已在本课实施。
    return 'reproduced'
