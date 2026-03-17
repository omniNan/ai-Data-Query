"""修复 backend/main.py 第 79 行 docstring 合并问题"""
with open('backend/main.py', encoding='utf-8') as f:
    lines = f.readlines()

# line index 78 (line 79): '      data: {...}    """\n'
bad = lines[78]
marker = '    """'
if marker in bad:
    content_part = bad[:bad.index(marker)].rstrip()
    lines[78] = content_part + '\n'
    lines.insert(79, '    """\n')
    with open('backend/main.py', 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print('Fixed. Lines 77-82:')
    for i in range(76, 82):
        print(f'  {i+1}: {lines[i]!r}')
else:
    print('Pattern not found in line 79:', repr(bad))
