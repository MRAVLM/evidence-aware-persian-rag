import re
t = open('fa_content.tex', encoding='utf-8').read()
for m in re.finditer(r'Q4', t):
    i = m.start()
    ctx = t[max(0,i-10):i+30]
    print('Q4 context:', repr(ctx))
print('---')
for m in re.finditer(r'Recall@', t):
    i = m.start()
    ctx = t[max(0,i-5):i+30]
    print('Recall@ context:', repr(ctx))
