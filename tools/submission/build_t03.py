"""Dựng hồ sơ nộp Template3: AI-Usage-T03, Commit-History-T03, Template3-KiemThu (md + pdf) và 10.zip.

Usage (từ gốc repo, Windows, đã git fetch và gh auth login):
    python -X utf8 tools/submission/build_t03.py --apk <đường dẫn APK> [--snapshot origin/dev] [--out ../Group10-Nop-T03]
Nguồn: repo này (báo cáo, docs/ai-usage/AI-Usage-T03.md) và PR trên GitHub qua gh.
Dùng lại khuôn trình bày của hồ sơ Template2 (build_submission.py, commit_report_template1.py); không sửa hai file đó.
Kết quả: <out>/HoSo-Nop/ (6 file) và <out>/10.zip (thêm Group10-Demo.apk nếu có --apk). Chạy lại được nhiều lần.
"""
import argparse, base64, hashlib, json, mimetypes, re, subprocess, sys, types, zipfile
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
REPO = BASE.parents[1]
_cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_cli.add_argument('--snapshot', default='origin/dev')
_cli.add_argument('--apk', type=Path, help='APK demo đưa vào 10.zip')
_cli.add_argument('--out', type=Path, default=REPO.parent / 'Group10-Nop-T03')
ARGS = _cli.parse_args()
OUT = ARGS.out.resolve() / 'HoSo-Nop'
APK = ARGS.apk
QA = OUT.parent / 'qa'
for d in (OUT, QA): d.mkdir(parents=True, exist_ok=True)
T2_END = '5096b4fa0fc9c5dc2d1be72e4c5d218ce7116ddd'
FIRST_T3_PR = 27
OWNER_REPO = 'nguyenngocphucmkkt-cyber/NMCNPM-Group10'


def load(name, *replacements):
    """Nạp module khuôn T02 với vài chuỗi ghi cứng được thay cho T03."""
    source = (BASE / f'{name}.py').read_text(encoding='utf-8')
    for old, new in replacements:
        assert old in source, (name, old)
        source = source.replace(old, new)
    module = types.ModuleType(name); module.__file__ = str(BASE / f'{name}.py')
    sys.modules[name] = module
    exec(compile(source, name, 'exec'), module.__dict__)
    return module


B = load('build_submission', ('NHÓM 10 / TEMPLATE 2', 'NHÓM 10 / TEMPLATE 3'), ('**Template:** 2', '**Template:** 3'))
C = load('commit_report_template1', ('assert edge_count==57', 'pass'), ('ASSETS.mkdir(parents=True,exist_ok=True)', 'pass'),
         ('không tính vào 49 commit Template 2', 'không tính vào phạm vi Template 3'),
         ('Dòng thay đổi trong các file thuộc phạm vi Template 2', 'Dòng thay đổi trong commit không merge'))


def run(*args):
    return subprocess.check_output(args, cwd=REPO).decode('utf-8')


def collect(snapshot):
    sha = run('git', 'rev-parse', snapshot).strip()
    in_dev = set(run('git', 'rev-list', 'origin/dev').split())
    prs = []
    listed = json.loads(run('gh', 'pr', 'list', '-R', OWNER_REPO, '--state', 'merged', '--base', 'dev',
                            '--limit', '200', '--json', 'number'))
    for n in sorted(p['number'] for p in listed if p['number'] >= FIRST_T3_PR):
        f = QA / f'pr-{n}.json'
        data = {'pr': json.loads(run('gh', 'api', f'repos/{OWNER_REPO}/pulls/{n}'))}
        for key, path in (('conversation', f'issues/{n}/comments'), ('inline', f'pulls/{n}/comments'),
                          ('reviews', f'pulls/{n}/reviews'), ('commits', f'pulls/{n}/commits')):
            data[key] = json.loads(run('gh', 'api', f'repos/{OWNER_REPO}/{path}?per_page=100'))
        f.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
        prs.append(data)
    commits = []
    for oid in run('git', 'rev-list', '--topo-order', '--reverse', f'{T2_END}..{sha}').split():
        _, parents, name, email, committed, subject = run(
            'git', 'show', '-s', '--format=%H%x00%P%x00%an%x00%ae%x00%cI%x00%s', oid).strip().split('\0')
        parents = parents.split(); added = deleted = binary = 0
        for line in run('git', 'diff', '--numstat', parents[0], oid).splitlines():
            a, d, _ = line.split('\t', 2)
            if a == '-': binary += 1
            else: added += int(a); deleted += int(d)
        commits.append(dict(sha=oid, short=oid[:7], parents=parents, member=B.author_member(name, email),
                            committed=committed, subject=subject, merge=len(parents) > 1, added=added, deleted=deleted,
                            binary_changes=binary, in_dev=oid in in_dev,
                            prs=[p['pr']['number'] for p in prs if any(x['sha'] == oid for x in p['commits'])]))
    return sha, commits, prs


def commit_report(sha, commits, prs):
    C.BASE_REF, C.SNAPSHOT, C.DATA, C.ASSETS = T2_END, sha, QA, OUT.parent / 'assets'
    C.ASSETS.mkdir(exist_ok=True)
    C.PACKAGE = OUT.parent
    C.git = lambda *a: run('git', *a)
    C.diff_chart(commits); charts_commit(commits); panels = C.metro(commits)
    plain = [c for c in commits if not c['merge']]; merges = len(commits) - len(plain)
    edges = sum(len(c['parents']) for c in commits)
    add, rem = sum(c['added'] for c in plain), sum(c['deleted'] for c in plain)
    comments = sum(len(p['conversation']) + len(p['inline']) for p in prs); reviews = sum(len(p['reviews']) for p in prs)
    r = B.Report('Lịch sử Git và Pull Request', 'Template 3 / Commit, sơ đồ nhánh và Pull Request', 'GIT-PR-T03',
                 [(str(len(commits)), 'commit riêng biệt'), (str(len(prs)), 'Pull Request'), (str(comments), 'comment')])
    r.add('h', '1. Tổng quan hoạt động')
    r.add('p', f'Trong phạm vi Template 3 có {len(commits)} commit riêng biệt, gồm {len(plain)} commit không merge và {merges} merge commit. '
               f'Có {len(prs)} PR đã merge vào dev, từ #{prs[0]["pr"]["number"]} đến #{prs[-1]["pr"]["number"]}.'
               + (f' Trao đổi trên GitHub gồm {comments} comment và {reviews} lượt review.' if comments or reviews else
                  ' Các PR này không có comment hoặc lượt review trên GitHub.'))
    r.add('p', f'Phạm vi Git là tập commit {T2_END[:7]}..{sha[:7]}, tính từ bản chốt Template 2 tới {C.sha_link(sha)} trên nhánh dev.')
    rows = []
    for m in B.MEMBERS:
        own = [c for c in commits if c['member'] == m]; content = [c for c in own if not c['merge']]
        rows.append([C.FULL[m][0] + ' / ' + C.FULL[m][2], str(len(content)), str(len(own) - len(content)),
                     f'+{C.num(sum(c["added"] for c in content))} / -{C.num(sum(c["deleted"] for c in content))}'])
    r.add('table', ['Thành viên / tài khoản', 'Không merge', 'Merge', 'Dòng thêm / xóa'],
          rows + [['Tổng', str(len(plain)), str(merges), f'+{C.num(add)} / -{C.num(rem)}']], [.38, .16, .12, .34])
    r.add('figure', 'assets/commit-theo-tac-gia.png', 'Hình 1. Số commit theo tác giả Git; tách commit không merge và merge commit.')
    r.add('figure', 'assets/git-diff.png', 'Hình 2. Tổng dòng thêm và xóa của commit không merge.')
    r.add('p', 'Số dòng là tổng thay đổi trong từng commit, gồm cả dữ liệu mẫu và HTML được sinh tự động, nên không dùng để tính tỷ lệ đóng góp. Nhóm đã xác nhận mỗi thành viên đóng góp 25%.')
    r.add('h', '2. Sơ đồ nhánh kiểu metro')
    r.add('p', f'Sơ đồ thể hiện {len(commits)} commit cùng {edges} quan hệ cha-con, chia thành {len(panels)} phần. Màu nút phân biệt tác giả; vòng đôi đánh dấu merge commit; nút rỗng là mốc trước Template 3, không tính vào số commit.')
    for i, p in enumerate(panels, 1):
        if i > 1: r.add('page')
        r.add('figure', 'assets/' + p.name, f'Hình {i + 2}. Metro commit, phần {i}/{len(panels)}.')
    r.add('page')
    r.add('h', '3. Lịch sử commit theo thành viên')
    r.add('p', 'Thời gian là committer date của Git, đổi sang UTC+7. M đánh dấu merge commit; B là số tệp nhị phân thay đổi.')
    for i, m in enumerate(B.MEMBERS, 1):
        full, student, login = C.FULL[m]
        r.add('h3', f'3.{i}. {full}')
        r.add('p', f'**MSSV:** {student} / **Tài khoản:** [{login}](https://github.com/{login}).')
        rows = []
        for c in reversed([c for c in commits if c['member'] == m]):
            diff = f'+{C.num(c["added"])} / -{C.num(c["deleted"])}' + (f'; {c["binary_changes"]} B' if c['binary_changes'] else '')
            rows.append([C.date(c['committed']), C.sha_link(c['sha']) + (' / M' if c['merge'] else ''), c['subject'], diff,
                         ', '.join(C.pr_link(n) for n in c['prs']) or 'Merge PR vào dev' if c['merge'] else ', '.join(C.pr_link(n) for n in c['prs']) or 'Commit trực tiếp'])
        r.add('table', ['Thời gian UTC+7', 'SHA / loại', 'Tiêu đề commit', 'Dòng thay đổi', 'PR'], rows, [.17, .14, .34, .18, .17])
    r.add('h', '4. Danh mục Pull Request')
    r.add('table', ['PR / người tạo', 'Nội dung', 'Nhánh', 'Merge (UTC+7)'],
          [[C.pr_link(p['pr']['number']) + ' / ' + C.member(p['pr']['user']), p['pr']['title'],
            p['pr']['head']['ref'] + ' → ' + p['pr']['base']['ref'], C.date(p['pr']['merged_at'])] for p in prs], [.19, .35, .27, .19])
    r.add('h', '5. Nội dung từng Pull Request')
    r.add('p', 'Mô tả và comment được giữ theo GitHub.')
    for p in prs:
        meta = p['pr']; r.add('h3', f'PR #{meta["number"]}. {meta["title"]}')
        r.add('p', f'**Người tạo:** {C.member(meta["user"])}. **Mở:** {C.date(meta["created_at"])}; **Merge:** {C.date(meta["merged_at"])} (UTC+7). [PR gốc]({meta["html_url"]}).')
        text = re.sub(r'<!--.*?-->', '', C.body(meta.get('body')), flags=re.S).strip()
        # Khuôn PDF gộp các dòng liền nhau: tách tiêu đề và từng gạch đầu dòng thành đoạn riêng.
        text = re.sub(r'^#+\s*(.+)$', r'**\1**', text, flags=re.M)
        text = re.sub(r'\n(?=\s*(?:[-*]|\d+\.|\*\*)\s?)', '\n\n', text)
        text = re.sub(r'\n{3,}', '\n\n', re.sub(r'(?m)^(\*\*.+\*\*)$', r'\1\n', text))
        r.add('quote', text) if text else r.add('p', 'Không có mô tả PR.')
        for c in p['conversation'] + p['inline']:
            r.add('p', f'**Comment của {C.member(c["user"])}**, {C.date(c["created_at"])}. [Nguồn]({c["html_url"]}).')
            r.add('quote', C.body(c['body']))
    r.add('h', '6. Cách tính')
    r.add('p', f'Commit được khử trùng theo SHA trong {T2_END[:7]}..{sha[:7]}. Dòng thay đổi của mỗi commit so với cha thứ nhất; merge commit không cộng vào tổng. PR #26 đưa Template 2 từ dev vào main nên không thuộc phạm vi này. Tác giả giữ theo Git, không đổi theo phân công.')
    return r


def charts_commit(commits):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    font_manager.fontManager.addfont('C:/Windows/Fonts/segoeui.ttf')
    plt.rcParams['font.family'] = font_manager.FontProperties(fname='C:/Windows/Fonts/segoeui.ttf').get_name()
    non = [sum(c['member'] == m and not c['merge'] for c in commits) for m in B.MEMBERS]
    mer = [sum(c['member'] == m and c['merge'] for c in commits) for m in B.MEMBERS]
    fig, ax = plt.subplots(figsize=(8.4, 3.5))
    ax.barh(B.MEMBERS, non, height=.55, color='#285c87', label='Không merge', zorder=3)
    ax.barh(B.MEMBERS, mer, left=non, height=.55, color='#c18b36', label='Merge commit', zorder=3)
    for i, (n, m) in enumerate(zip(non, mer)): ax.text(n + m + .4, i, str(n + m), va='center', fontweight='bold')
    style(ax, 'Số commit', max(n + m for n, m in zip(non, mer))); ax.legend(loc='lower right', frameon=False)
    fig.tight_layout(pad=1.5); fig.savefig(C.ASSETS / 'commit-theo-tac-gia.png', dpi=190); plt.close(fig)


def style(ax, label, top):
    from matplotlib.ticker import MaxNLocator
    ax.invert_yaxis(); ax.grid(axis='x', color='#e8eef4', zorder=0); ax.tick_params(axis='y', length=0, pad=10)
    ax.set_xlabel(label, labelpad=12); ax.set_xlim(0, top * 1.18)
    for side in ('top', 'right', 'left'): ax.spines[side].set_visible(False)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=6))


# Nhóm mục đích của từng dòng nhật ký, gán tay theo ID đầu tiên; dòng không liệt kê thuộc "Tổ chức và bàn giao".
AI_GROUPS = {
    'Cài đặt và sửa lỗi': 'Viết mã cho các module, sửa lỗi và thêm kiểm thử kèm theo.',
    'Kiểm thử và nghiệm thu': 'Chạy kiểm thử, dựng dữ liệu thử, chẩn đoán kết quả trên dịch vụ thật.',
    'Rà soát và đối chiếu': 'Review mã, đối chiếu tiến độ và hợp đồng giữa các phần.',
    'Môi trường và máy demo': 'Chuẩn bị máy, cơ sở dữ liệu, điện thoại và máy chủ demo.',
    'Git và tích hợp': 'Nhánh, commit, merge và giải quyết xung đột.',
    'Tổ chức và bàn giao': 'Phân công, giải thích phạm vi, soạn bàn giao và theo dõi phần còn thiếu.',
}
AI_ROWS = {
    'Cài đặt và sửa lỗi': '1202-002 1203-001 1203-002 1203-004 1203-005 1204-003 1204-009 1204-013 1204-021 1204-023 1204-024 1204-028 1204-035 1204-040 1206-001 1207-002 1210-017',
    'Kiểm thử và nghiệm thu': '1202-003 1203-006 1204-019 1204-020 1204-022 1204-025 1204-026 1206-002 1206-004 1208-002 1209-001 1209-004 1210-010',
    'Rà soát và đối chiếu': '1203-007 1204-011 1204-014 1204-032 1204-036 1204-037 1204-044 1204-045 1206-003 1207-001',
    'Môi trường và máy demo': '1203-009 1204-005 1204-018 1209-003 1210-002',
    'Git và tích hợp': '1202-001 1203-003 1204-002 1204-030 1204-031 1209-002 1210-001',
}


def ai_report():
    lookup = {f'T03-2026{k}': g for g, keys in AI_ROWS.items() for k in keys.split()}
    records = []
    for line in (REPO / 'docs/ai-usage/AI-Usage-T03.md').read_text(encoding='utf-8').splitlines():
        if not re.match(r'^\| T03-\d{8}-\d{3}', line): continue
        c = [v.strip() for v in re.split(r'(?<!\\)\|', line)[1:-1]]; assert len(c) == 5, line
        ids, times = c[0].split('<br>'), c[1].split('<br>'); assert len(ids) == len(times), line
        records.append(dict(ids=ids, timestamps=times, files=c[2], member=c[3], purpose=c[4], category=lookup.pop(ids[0], 'Tổ chức và bàn giao')))
    assert not lookup, lookup
    ids = [i for r in records for i in r['ids']]; assert len(ids) == len(set(ids)); n = len(ids)
    members, groups = Counter(), Counter()
    for r in records: members[r['member']] += len(r['ids']); groups[r['category']] += len(r['ids'])
    assert set(members) <= set(B.MEMBERS), members
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    for path, labels, values in (('ai-theo-thanh-vien.png', B.MEMBERS, [members[m] for m in B.MEMBERS]), ('ai-theo-muc-dich.png', list(AI_GROUPS), [groups[g] for g in AI_GROUPS])):
        fig, ax = plt.subplots(figsize=(8.4, 3.5)); ax.barh(labels, values, height=.56, color='#285c87', zorder=3)
        for i, v in enumerate(values): ax.text(v + max(values) * .02, i, str(v), va='center', fontweight='bold')
        style(ax, 'Số prompt có ID', max(values)); fig.tight_layout(pad=1.5); fig.savefig(C.ASSETS / path, dpi=190); plt.close(fig)
    r = B.Report('Hồ sơ sử dụng AI', 'Phạm vi hỗ trợ và nhật ký nguồn của Template 3', 'AI-USAGE-T03', [(str(n), 'prompt có ID'), (str(len(records)), 'dòng bản ghi'), (str(len(AI_GROUPS)), 'nhóm mục đích')])
    r.add('h', '1. Phạm vi và căn cứ')
    r.add('p', 'Hồ sơ tổng hợp việc sử dụng AI cho Template 3 của Nhóm 10: cài đặt bản trình diễn, kiểm thử và tích hợp. Nguồn là nhật ký docs/ai-usage/AI-Usage-T03.md trong repository; không tạo thêm bản ghi cho việc chuẩn bị hồ sơ này.')
    r.add('p', f'Có {n} ID prompt được lưu trong {len(records)} dòng bản ghi. Một dòng có thể chứa nhiều prompt liên tiếp cùng mục đích; các số liệu bên dưới đếm từng ID. Toàn bộ bản ghi nằm trong Phụ lục A.')
    r.add('h', '2. Phân bố theo người ghi nhận')
    part = {'Đông Quân': 'Album, tác nhân, ghép module, tích hợp và kiểm thử trên máy demo.', 'Xuân Cương': 'Tài khoản, nền Backend, Supabase và đăng nhập trên Android.', 'Thanh Huy': 'Tìm kiếm, dịch vụ PE-Core và khung ứng dụng Android.', 'Ngọc Phúc': 'Thư viện ảnh, worker xử lý ảnh và máy chủ demo.'}
    r.add('table', ['Thành viên', 'Số prompt', 'Phần việc chính'], [[m, str(members[m]), part[m]] for m in B.MEMBERS] + [['Tổng', str(n), 'Mỗi ID được tính một lần.']], [.25, .14, .61])
    r.add('figure', 'assets/ai-theo-thanh-vien.png', 'Hình 1. Số prompt theo thành viên.')
    r.add('p', 'Số prompt phản ánh cách mỗi người ghi nhật ký, không phải tỷ lệ đóng góp. Nhóm đã xác nhận mỗi thành viên đóng góp 25%.')
    r.add('h', '3. Phân bố theo mục đích hỗ trợ')
    r.add('table', ['Mục đích chính', 'Số prompt', 'Diễn giải'], [[g, str(groups[g]), d] for g, d in AI_GROUPS.items()] + [['Tổng', str(n), 'Mỗi prompt thuộc một nhóm.']], [.29, .14, .57])
    r.add('figure', 'assets/ai-theo-muc-dich.png', f'Hình 2. Phân loại {n} prompt theo mục đích chính.')
    r.add('p', 'Nhóm mục đích được gán khi lập hồ sơ, dựa trên mô tả của từng dòng; nhật ký không có sẵn nhãn này.')
    r.add('h', '4. Đối chiếu với sản phẩm')
    r.add('table', ['Phần việc', 'ID ví dụ', 'Sản phẩm'], [
        ['Tài khoản và nền Backend', 'T03-20261203-001; T03-20261206-002', 'PR #27, #34; services/backend/api/auth/.'],
        ['Thư viện ảnh và worker', 'T03-20261204-009; T03-20261204-044', 'PR #30, #32; services/worker/.'],
        ['Tìm kiếm và dịch vụ mô hình', 'T03-20261203-005; T03-20261208-002', 'PR #29, #33; services/model/.'],
        ['Album và tác nhân', 'T03-20261202-002; T03-20261210-017', 'PR #28, #35; services/backend/api/assistant/.'],
        ['Ghép hệ thống và báo cáo', 'T03-20261207-002; T03-20261210-010', 'PR #31; reports/Template3/.'],
    ], [.28, .36, .36])
    r.add('p', 'Một file hoặc PR xuất hiện trong bản ghi cho biết phạm vi AI đã hỗ trợ, không có nghĩa toàn bộ nội dung do AI tạo. Thành viên chịu trách nhiệm đọc, kiểm tra và chấp nhận kết quả.')
    r.add('h', '5. Giới hạn của bằng chứng')
    r.add('p', 'Nhật ký không ghi thống nhất công cụ hoặc mô hình cho từng prompt, cũng không có số token. Các trạng thái chờ và bản ghi bù trong phụ lục được giữ nguyên như nguồn.')
    r.add('h', 'Phụ lục A. Toàn bộ bản ghi sử dụng AI')
    for i, x in enumerate(records, 1):
        r.add('card', f'A{i:02}. {x["member"]}', ['**ID:** ' + '; '.join(x['ids']), '**Thời gian (UTC+7):** ' + '; '.join(x['timestamps']), '**Mục đích trong nguồn:** ' + x['purpose'], '**File liên quan:** ' + x['files'], '**Nhóm tổng hợp:** ' + x['category']])
    return r


def embed(text, folder):
    text = re.sub(r'<!--.*?-->\s*', '', text, flags=re.S)
    def one(m):
        if m[2].startswith(('http', 'data:')): return m[0]
        image = (folder / m[2]).resolve(); assert image.is_file(), image
        return f'![{m[1]}](data:{mimetypes.guess_type(image.name)[0]};base64,{base64.b64encode(image.read_bytes()).decode()})'
    return re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', one, text)


def main():
    args = ARGS
    sha, commits, prs = collect(args.snapshot)
    for model, name in ((commit_report(sha, commits, prs), 'Commit-History-T03'), (ai_report(), 'AI-Usage-T03')):
        B.pdf_report(model, OUT.parent, name + '.pdf'); (OUT.parent / (name + '.pdf')).replace(OUT / (name + '.pdf'))
        (OUT / (name + '.md')).write_text(embed(B.markdown(model), OUT.parent), encoding='utf-8', newline='\n')
    report = REPO / 'reports/Template3/Template3-KiemThu'
    (OUT / 'Template3-KiemThu.md').write_text(embed(report.with_suffix('.md').read_text(encoding='utf-8'), report.parent), encoding='utf-8', newline='\n')
    (OUT / 'Template3-KiemThu.pdf').write_bytes(report.with_suffix('.pdf').read_bytes())
    files = sorted(OUT.iterdir())
    assert [f.name for f in files] == sorted(s + e for s in ('AI-Usage-T03', 'Commit-History-T03', 'Template3-KiemThu') for e in ('.md', '.pdf'))
    target = OUT.parent / '10.zip'
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in files: z.write(f, f.name)
        if APK: z.write(APK, 'Group10-Demo.apk')
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for f in files: assert hashlib.sha256(z.read(f.name)).digest() == hashlib.sha256(f.read_bytes()).digest()
        if APK: assert hashlib.sha256(z.read('Group10-Demo.apk')).digest() == hashlib.sha256(APK.read_bytes()).digest()
    print('snapshot', sha[:7], 'commits', len(commits), 'merge', sum(c['merge'] for c in commits))
    for f in [*files, target]: print(f'{f.stat().st_size:>10}  {f.name}')
    if not APK: print('Chưa có --apk: 10.zip chưa chứa app demo.')


if __name__ == '__main__':
    main()
