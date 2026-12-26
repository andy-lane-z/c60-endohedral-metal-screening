"""Shared parts of the two reports: page style, tables, embedded pictures, number formats.  Used by make_report.py and make_paper_report.py."""
import base64, csv, html as H, io, os, re
from decimal import ROUND_HALF_UP, Decimal
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); C = f'{ROOT}/calculations'; P = f'{ROOT}/figures/paper'
rows = lambda p: list(csv.DictReader(open(p)))
num = lambda x, d=2: str(Decimal(str(round(x, 8))).quantize(Decimal(1).scaleb(-d), ROUND_HALF_UP)).replace('-', '−')
span = lambda a, b, d=0: num(a, d) if num(a, d) == num(b, d) else f'{num(a, d)}–{num(b, d)}'
TODO = lambda t='待补': f'<span class="todo">{t}</span>'
NW = lambda t: f'<span class="nw">{t}</span>'
L = lambda u, t: f'<a href="{u}">{t}</a>'; doi = lambda d, t: L(f'https://doi.org/{d}', t)


def table(head, body, cls='t', first=True):
    h = ''.join(f'<th scope="col">{x}</th>' for x in head); b = ''.join('<tr>' + ''.join(f'<th scope="row">{x}</th>' if i == 0 and first else f'<td>{x}</td>' for i, x in enumerate(r)) + '</tr>' for r in body)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def img(path, alt, width=1800, cls='fw'):
    """embedded picture: PNG or JPEG, whichever is smaller"""
    im = Image.open(path).convert('RGB'); im = im.resize((width, round(width * im.height / im.width)), Image.LANCZOS); a, b = io.BytesIO(), io.BytesIO(); im.save(a, 'PNG', optimize=True); im.save(b, 'JPEG', quality=92, subsampling=0); k, s = ('png', a) if len(a.getvalue()) <= len(b.getvalue()) else ('jpeg', b)
    return f'<div class="{cls}"><img src="data:image/{k};base64,{base64.b64encode(s.getvalue()).decode()}" alt="{H.escape(alt)}" width="{im.width}" height="{im.height}"></div>'


def md(t):
    t = H.escape(t).replace('*k*B*T*', '<i>k</i><sub>B</sub><i>T</i>').replace('*C*₂D', '<i>C</i><sub>2D</sub>').replace('κL', 'κ<sub>L</sub>'); t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t); return re.sub(r'\*(.+?)\*', r'<i>\1</i>', t)


CSS = '''*{box-sizing:border-box}body{margin:0;background:#fff;color:#1c2126;font:16px/1.75 "Noto Sans CJK SC","Source Han Sans SC","PingFang SC","Microsoft YaHei",sans-serif}main{max-width:980px;margin:0 auto;padding:40px 24px 80px}h1{font-size:28px;line-height:1.35;margin:0 0 8px}h2{font-size:21px;margin:48px 0 12px;padding-top:16px;border-top:1px solid #d9dde1}h3{font-size:16.5px;margin:22px 0 4px}p{margin:0 0 12px}.sub{color:#5c656e;margin-bottom:20px}.tw{overflow-x:auto;margin:12px 0 18px}table{border-collapse:collapse;width:100%;font-size:14.5px;font-variant-numeric:tabular-nums}th,td{padding:7px 10px;border-bottom:1px solid #e1e5e8;text-align:right;vertical-align:top}th[scope=row]{text-align:left;font-weight:400}thead th{background:#dbe8f5;border-bottom:0;font-weight:600;vertical-align:bottom}thead th:first-child,table.t td,table.t thead th{text-align:left}figure{margin:18px 0 14px}img{display:block;max-width:100%;height:auto}figcaption{font-size:14px;line-height:1.6;color:#5c656e;margin-top:8px}figcaption b{color:#1c2126}.fw,.fs{overflow-x:auto}ul,ol{margin:0 0 10px;padding-left:22px}li{margin-bottom:6px}code{font:13.5px Consolas,Menlo,monospace;overflow-wrap:anywhere}nav{font-size:14.5px;margin:0 0 18px}nav a{display:inline-block;margin-right:14px;white-space:nowrap}a{color:#1f62a5;text-decoration:none}a:hover{text-decoration:underline}.todo{background:#fdf1cf;color:#6b4e00;padding:1px 6px;border-radius:3px;white-space:nowrap}.box{background:#fdf8ea;border:1px solid #ecdcae;border-radius:4px;padding:10px 14px;margin:0 0 22px;font-size:15px}.warn{background:#fbeeec;border:1px solid #e6bdb8;border-radius:4px;padding:12px 16px;margin:0 0 22px;font-size:15px}.warn p:last-child,.key p:last-child{margin:0}.key{background:#eef4fa;border-left:4px solid #12406f;padding:12px 16px;margin:0 0 20px}.nw{white-space:nowrap}.st{white-space:nowrap;font-weight:600}.ok{color:#0b7a55}.part{color:#8a5a00}.no{color:#5c656e}.en{background:#f6f7f8;border-radius:4px;padding:12px 16px;margin:0 0 14px;font-size:15px;line-height:1.65}details{border-bottom:1px solid #e1e5e8;padding:8px 0}summary{cursor:pointer}details figure{margin:12px 0}.sw{display:inline-block;width:12px;height:12px;border-radius:2px;margin-right:5px;vertical-align:-1px}@media(max-width:600px){.fw img{max-width:none;width:760px}main{padding:24px 16px 60px}h1{font-size:24px}table.o{min-width:640px}table.w{font-size:14px}table.w th,table.w td{padding:6px 6px}}@page{size:A4;margin:14mm 13mm}@media print{body{font-size:10.2pt;line-height:1.6}main{max-width:none;padding:0}h1{font-size:18pt}h2{font-size:14pt;margin-top:22px;break-after:avoid}h3{font-size:11pt;break-after:avoid}table{font-size:9pt}th,td{padding:4px 7px}figcaption{font-size:8.8pt}code{font-size:8.6pt}.tw,.fw,.fs{overflow:visible}.fw img{width:86%;margin:0 auto}.fw{text-align:center}table.o{min-width:0}figure,tr,.key,.warn,.box,.en{break-inside:avoid}thead{display:table-header-group}nav{display:none}details{border:0;padding:0}summary{break-after:avoid}details::details-content{content-visibility:visible;block-size:auto}}'''


def write(name, title, body):
    """one self-contained HTML file; the hidden parts are opened before printing"""
    t = (f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{CSS}</style></head><body><main>\n{body}\n</main>'
         "<script>addEventListener('beforeprint',()=>document.querySelectorAll('details').forEach(d=>d.open=true))</script></body></html>")
    open(f'{HERE}/{name}.html', 'w').write(t); print(f'report/{name}.html', round(len(t) / 1e6, 2), 'MB')
