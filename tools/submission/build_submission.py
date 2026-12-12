from __future__ import annotations

from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime
from xml.etree import ElementTree as ET
import difflib
import hashlib
import html
import json
import re
import shutil
import subprocess
import unicodedata
import zipfile
from dataclasses import dataclass, field

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent / 'NMCNPM-Group10'
PACKAGE = BASE / 'Template2' / 'Group10'
QA = BASE / 'Template2' / 'qa'
REPO_URL = 'https://github.com/nguyenngocphucmkkt-cyber/NMCNPM-Group10'
BASE_REF = '51b0b428607d9fb506661a437b26d8702f0293bb'
SNAPSHOT = '5096b4fa0fc9c5dc2d1be72e4c5d218ce7116ddd'
TEMPLATE_PDF = BASE / 'Template2/render-project/reports/Template2/Template2-ThietKe.pdf'

def git(*args, binary=False):
    data = subprocess.check_output(['git', *args], cwd=ROOT)
    return data if binary else data.decode('utf-8')

def plain(text):
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'\1', text)
    return text.replace('`', '').replace('**', '').replace('<br>', '; ')

MEMBERS = ['Đông Quân', 'Xuân Cương', 'Thanh Huy', 'Ngọc Phúc']
UNKNOWN = 'Chưa xác định (git: Nguyen Ngoc Phuc)'

def ai_category(s):
    t = s.lower()
    if any(x in t for x in ['nhật ký', 'sử dụng ai của cá nhân']):
        return 'Hồ sơ sử dụng AI'
    if any(x in t for x in ['hỗ trợ commit', 'commit, push', 'tạo nhánh', 'đổi tên nhánh', 'worktree', 'lấy các nhánh']):
        return 'Git và tích hợp'
    if any(x in t for x in ['đối chiếu', 'review', 'mâu thuẫn', 'rà soát', 'rà bản', 'đồng bộ', 'hòa giải', 'nhận xét']):
        return 'Rà soát và đồng bộ'
    if any(x in t for x in ['vẽ', 'sơ đồ', 'bố trí', 'bố cục', 'cỡ chữ', 'màu', 'pdf', 'xuất riêng']):
        return 'Sơ đồ và trình bày'
    if any(x in t for x in ['thiết kế', 'đặc tả', 'mô hình', 'soạn', 'phác thảo', 'công nghệ']):
        return 'Thiết kế và đặc tả'
    return 'Tổ chức và tra cứu'

AI_ORDER = ['Thiết kế và đặc tả', 'Rà soát và đồng bộ', 'Sơ đồ và trình bày', 'Git và tích hợp', 'Hồ sơ sử dụng AI', 'Tổ chức và tra cứu']
COMMIT_ORDER = ['Thiết kế và đặc tả', 'Rà soát và đồng bộ', 'Công cụ và bản xuất', 'Nhật ký và hồ sơ', 'Tích hợp nhánh']
COMMIT_CATEGORIES = {
    '82c9165': 0, '2e9b6fe': 0, 'f15ad01': 2, '079b697': 2,
    'a2690cf': 0, '8b46e01': 0, '7b96b6e': 1, '34ef77c': 3,
    'db01c5e': 0, '9088448': 0, '421f2b1': 0, '8700b99': 2,
    '16d02f0': 2, 'fad1484': 2, '3a49905': 0, '8aba659': 0,
    'f745c83': 0, 'eb76469': 1, 'e51f224': 1, 'cfa919c': 1,
    'b5405b2': 2, 'd4dc9df': 2, 'f014d28': 0, 'b972aeb': 0,
    '36e2d46': 4, '423e0c1': 0, 'ea0e9d8': 0, '2fe23cf': 3,
    'bece2df': 0, '10bc286': 1, '91eba0b': 1, '76332f9': 1,
    '55df332': 1, '076c37a': 1, '4df6758': 1, 'c563adc': 2,
    'eb09e40': 1, '1c47e27': 4, '23d7f17': 4, '8e795da': 1,
    '16909cf': 1, '331d447': 4, '42b21b2': 1, 'c1f7918': 1,
    '14bc76a': 4, '82374d9': 4, '684e49b': 4, 'a45ec43': 4,
    '5096b4f': 3,
}

def author_member(name, email):
    if email in ['nndquan296@gmail.com', '99068907+DongQuanz@users.noreply.github.com']:
        return 'Đông Quân'
    if email == 'xcuong2006@gmail.com':
        return 'Xuân Cương'
    if email in ['thanhhuy0217@gmail.com', '188077574+thanhhuy0217@users.noreply.github.com']:
        return 'Thanh Huy'
    if email == 'nguyenngocphucmkkt@gmail.com':
        return 'Ngọc Phúc'
    raise ValueError((name, email))

def load_data():
    assert git('rev-parse', 'HEAD').strip() == SNAPSHOT
    source = ROOT / 'docs/ai-usage/AI-Usage-T02.md'
    text = source.read_text(encoding='utf-8')
    records = []
    for line in text.splitlines():
        if not re.match(r'^\| T02-\d{8}-\d{3}', line):
            continue
        c = [v.strip() for v in re.split(r'(?<!\\)\|', line)[1:-1]]
        assert len(c) == 5
        ids, timestamps = c[0].split('<br>'), c[1].split('<br>')
        assert len(ids) == len(timestamps)
        records.append(dict(ids=ids, timestamps=timestamps, files=c[2], member=c[3], purpose=c[4], category=ai_category(c[4])))
    ids = [i for r in records for i in r['ids']]
    assert len(ids) == len(set(ids)) == 67
    assert len(records) == 56
    commits = []
    for sha in git('rev-list', '--topo-order', '--reverse', f'{BASE_REF}..{SNAPSHOT}').splitlines():
        fields = git('show', '-s', '--format=%H%x00%P%x00%an%x00%ae%x00%aI%x00%cI%x00%s', sha).strip().split('\0')
        oid, parents, name, email, authored, committed, subject = fields
        parents = parents.split()
        files = git('diff', '--name-only', parents[0], oid).splitlines()
        commits.append(dict(sha=oid, short=oid[:7], parents=parents, author=name, email=email, member=author_member(name,email), authored=authored, committed=committed, subject=subject, merge=len(parents)>1, files=files, category=COMMIT_ORDER[COMMIT_CATEGORIES[oid[:7]]]))
    assert len(commits) == 49 and sum(c['merge'] for c in commits) == 8
    return records, commits

@dataclass
class Report:
    title: str
    subtitle: str
    code: str
    metrics: list
    blocks: list = field(default_factory=list)

    def add(self, kind, *data):
        self.blocks.append((kind, *data))

def link_commit(short):
    return f'[{short}]({REPO_URL}/commit/{short})'

def make_models(records, commits):
    total = len(commits)
    merges = sum(c['merge'] for c in commits)
    non_merge = total - merges
    ai_members = Counter(r['member'] for r in records for _ in r['ids'])
    ai_categories = Counter(r['category'] for r in records for _ in r['ids'])
    commit_categories = Counter(c['category'] for c in commits)
    ai = Report('Hồ sơ sử dụng AI', 'Phạm vi hỗ trợ, kết quả đối chiếu và nhật ký nguồn', 'AI-USAGE-T02', [('67', 'prompt có ID'), ('56', 'dòng bản ghi'), ('6', 'nhóm mục đích')])
    ai.add('h', '1. Phạm vi và căn cứ')
    ai.add('p', 'Hồ sơ tổng hợp việc sử dụng AI cho Template 2 của Nhóm 10: mô hình quan niệm, kiến trúc, thiết kế lớp, dữ liệu, giao diện và công việc hỗ trợ tích hợp báo cáo. Nguồn là nhật ký AI-Usage-T02.md đã hòa giải ID trong working tree; không tạo thêm bản ghi cho việc chuẩn bị hồ sơ này.')
    ai.add('p', 'Có 67 ID prompt được lưu trong 56 dòng bản ghi. Một dòng có thể chứa nhiều prompt liên tiếp cùng mục đích; các số liệu bên dưới đếm từng ID, không đếm mỗi dòng là một prompt. Bản nhật ký đầy đủ và bảng đối chiếu ID cũ - mới được đính kèm trong thư mục nguon/.')
    ai.add('p', 'Phần tổng hợp sử dụng phân nhóm theo thành viên và nội dung công việc. Thông tin gốc của từng bản ghi được giữ trong phụ lục để truy vết và đối chiếu với sản phẩm.')
    ai.add('h', '2. Phân bố theo người ghi nhận')
    ai.add('table', ['Thành viên trong nguồn', 'Số prompt', 'Căn cứ đọc số liệu'], [
        ['Đông Quân', str(ai_members['Đông Quân']), 'Thiết kế lớp, luồng xử lý, rà soát liên phần và công cụ báo cáo.'],
        ['Xuân Cương', str(ai_members['Xuân Cương']), 'ERD, đặc tả dữ liệu, trạng thái bền vững và ràng buộc lưu trữ.'],
        ['Thanh Huy', str(ai_members['Thanh Huy']), 'Giao diện, sơ đồ điều hướng, đặc tả màn hình và hồ sơ cá nhân.'],
        ['Ngọc Phúc', str(ai_members['Ngọc Phúc']), 'Mô hình quan niệm, kiến trúc và đồng bộ hợp đồng triển khai; gồm tên Git Nguyen Ngoc Phuc đã được xác nhận.'],
        ['Tổng', '67', 'Mỗi ID prompt được tính đúng một lần.'],
    ], [0.30, 0.14, 0.56])
    ai.add('figure', 'assets/ai-theo-thanh-vien.png', 'Hình 1. Số prompt theo bốn thành viên; Ngọc Phúc và tên Git Nguyen Ngoc Phuc được tính chung một nhóm.')
    ai.add('p', 'Thanh Huy có 36 prompt được ghi nhận, phần lớn gắn với việc làm rõ phạm vi, điều chỉnh sơ đồ và đặc tả giao diện. Đông Quân có 15 prompt, bao gồm thiết kế lớp và rà soát tính nhất quán. Các con số mô tả mức độ ghi nhận trong nhật ký; không phải tỷ lệ đóng góp, chất lượng đầu ra hoặc mức phụ thuộc AI.')
    ai.add('h', '3. Phân bố theo mục đích hỗ trợ')
    interpretations = {
        'Thiết kế và đặc tả': 'Soạn hoặc làm rõ cấu trúc, trách nhiệm và quy tắc thiết kế.',
        'Rà soát và đồng bộ': 'Đối chiếu yêu cầu, phát hiện mâu thuẫn và thống nhất nội dung liên phần.',
        'Sơ đồ và trình bày': 'Vẽ, bố trí, điều chỉnh hình và chuẩn bị bản xuất.',
        'Git và tích hợp': 'Hỗ trợ nhánh, commit, tích hợp và xử lý công việc Git.',
        'Hồ sơ sử dụng AI': 'Tổng hợp hoặc đối chiếu các bản ghi sử dụng AI đã có.',
        'Tổ chức và tra cứu': 'Tra cứu công cụ, bối cảnh và cách thực hiện phần việc.',
    }
    ai.add('table', ['Mục đích chính', 'Số prompt', 'Diễn giải'], [[cat, str(ai_categories[cat]), interpretations[cat]] for cat in AI_ORDER] + [['Tổng', '67', 'Các nhóm loại trừ nhau.']], [0.29, 0.14, 0.57])
    ai.add('figure', 'assets/ai-theo-muc-dich.png', 'Hình 2. Phân loại 67 prompt theo mục đích chính; mỗi prompt chỉ thuộc một nhóm.')
    ai.add('p', 'Hai nhóm rà soát, đồng bộ và sơ đồ, trình bày có tổng cộng 45 prompt. Nhật ký cho thấy AI được dùng để đối chiếu thiết kế và hỗ trợ biểu đạt tài liệu, ngoài việc tạo bản nháp. Kết luận này dựa trên mục đích được ghi nhận; nhật ký không chứa toàn bộ câu trả lời AI để đánh giá độc lập chất lượng từng đầu ra.')
    ai.add('p', 'Phương pháp phân loại: ưu tiên nội dung về hồ sơ AI, Git và tích hợp, rà soát và đồng bộ, sơ đồ và trình bày, rồi thiết kế và đặc tả; phần còn lại vào tổ chức và tra cứu. Nhóm được gán theo mô tả mục đích của từng dòng, sau đó nhân với số ID trên dòng đó. Đây là phân loại phục vụ tổng hợp, không phải nhãn có sẵn trong nhật ký.')
    ai.add('h', '4. Đối chiếu với sản phẩm bàn giao')
    ai.add('table', ['Phần việc', 'Ví dụ ID', 'Sản phẩm hoặc bằng chứng'], [
        ['Thiết kế lớp và xử lý lỗi', 'T02-20261123-004; T02-20261127-002; T02-20261128-003', 'Template2 mục 3.2-3.3; PR #25; sơ đồ lớp và tuần tự.'],
        ['Mô hình quan niệm và kiến trúc', 'T02-20261123-009; T02-20261123-010; T02-20261127-009', 'Template2 mục 2 và 3.1; PR #22; cấu hình và hợp đồng triển khai.'],
        ['Thiết kế dữ liệu', 'T02-20261124-001; T02-20261125-001; T02-20261127-005', 'Template2 mục 4; PR #24; ERD, schema và trạng thái phục hồi.'],
        ['Thiết kế giao diện', 'T02-20261126-011; T02-20261126-018; T02-20261126-028', 'Template2 mục 5; PR #23; sơ đồ màn hình và 22 đặc tả giao diện.'],
    ], [0.25, 0.31, 0.44])
    ai.add('p', 'ID trong bảng đối chiếu là ID của bản nhật ký đã đánh số lại. Sự xuất hiện của một file hoặc PR trong bản ghi cho thấy phạm vi hỗ trợ được khai báo; không chứng minh mọi dòng của sản phẩm đều do AI tạo ra. Trách nhiệm đọc, kiểm tra và chấp nhận kết quả thuộc về thành viên và người duyệt của nhóm.')
    ai.add('h', '5. Giới hạn của bằng chứng')
    ai.add('p', 'Nguồn không ghi nhất quán công cụ hoặc model cho từng prompt, cũng không có số token hay tỷ lệ văn bản do AI sinh. Hồ sơ không ước lượng các đại lượng này. Tên Git Nguyen Ngoc Phuc được quy đổi về Ngọc Phúc theo xác nhận của người dùng, tạo thành một nhóm có 8 prompt. Các trạng thái chờ review và các bản ghi bù trong phụ lục được giữ nguyên mô tả nguồn.')
    ai.add('p', 'Bản tổng hợp là khai báo sử dụng AI dựa trên dữ liệu hiện có, không thay thế xác nhận của thành viên. Nhóm đã xác nhận tỷ lệ đóng góp 25% cho mỗi người và chữ ký bằng họ tên không dấu trong Template. Đây là thông tin do nhóm cung cấp, không suy ra từ biểu đồ hoặc số prompt.')
    ai.add('h', 'Phụ lục A. Toàn bộ bản ghi sử dụng AI')
    ai.add('p', 'Phụ lục giữ đủ 56 dòng nguồn với 67 ID, bao gồm các nhóm prompt đã gộp. Từng bản ghi trình bày ID, timestamp, thành viên, mục đích và file liên quan. Nhãn phân loại được thêm để giải thích cách tính phần tổng hợp.')
    for index, r in enumerate(records, 1):
        ai.add('card', f'A{index:02}. {r["member"]}', [
            '**ID:** ' + '; '.join(r['ids']),
            '**Timestamp (UTC+7):** ' + '; '.join(r['timestamps']),
            '**Mục đích trong nguồn:** ' + r['purpose'],
            '**File liên quan:** ' + r['files'],
            '**Nhóm tổng hợp:** ' + r['category'],
        ])

    cm = Report('Báo cáo lịch sử commit', 'Đóng góp theo phần việc, thay đổi thiết kế và bằng chứng Git', 'COMMIT-HISTORY-T02', [(str(total), 'commit trong phạm vi'), (str(non_merge), 'commit không merge'), (str(merges), 'merge commit')])
    cm.add('h', '1. Phạm vi và phương pháp')
    cm.add('p', f'Phạm vi là các commit có trong snapshot {SNAPSHOT[:7]} nhưng chưa có trong bản Template 1 đã chốt {BASE_REF[:7]}. Tập commit được lấy bằng git rev-list {BASE_REF[:7]}..{SNAPSHOT[:7]}, gồm bản thiết kế đã tích hợp vào dev và commit xác nhận bảng đánh giá thành viên. Bản AI đã sắp lại ID trong working tree là thay đổi chưa commit; không được tính thêm vào lịch sử Git.')
    cm.add('p', f'Có {total} commit, gồm {non_merge} commit không merge và {merges} merge commit. Phân tích tách hai nhóm để tránh xem thao tác nhập nhánh là một lần tạo lại toàn bộ nội dung. Tác giả được lấy từ trường author của Git, sau đó hợp nhất các tên hiển thị đã đối chiếu với thành viên; không thay tác giả gốc trong dữ liệu bằng chứng.')
    cm.add('p', 'Báo cáo phân tích theo tác giả, loại thay đổi, phần thiết kế và quan hệ tích hợp. Metadata gốc của từng commit được giữ trong phụ lục và dữ liệu bằng chứng để đối chiếu.')
    cm.add('h', '2. Thống kê theo tác giả Git')
    cm.add('table', ['Tác giả đã quy đổi', 'Không merge', 'Merge', 'Tổng'], [[m, str(sum(c['member']==m and not c['merge'] for c in commits)), str(sum(c['member']==m and c['merge'] for c in commits)), str(sum(c['member']==m for c in commits))] for m in MEMBERS] + [['Tổng', str(non_merge), str(merges), str(total)]], [0.43, 0.20, 0.16, 0.21])
    cm.add('figure', 'assets/commit-theo-tac-gia.png', 'Hình 1. Số commit theo tác giả Git, tách commit không merge và merge commit.')
    cm.add('table', ['Thành viên', 'Tên hiển thị trong Git', 'Cách đối chiếu'], [
        ['Đông Quân', 'DongQuanZ; Ngo-Nguyen Dong-Quan', 'Cấu hình Git và tài khoản DongQuanz trong repository.'],
        ['Xuân Cương', 'xcuong', 'PR #24 thuộc meoden2k; author của các commit dữ liệu.'],
        ['Thanh Huy', 'Nguyễn Lê Thanh Huy', 'Tài khoản thanhhuy0217; hợp nhất hai email author đã có.'],
        ['Ngọc Phúc', 'Nguyen Ngoc Phuc', 'PR #22 và tài khoản nguyenngocphucmkkt-cyber.'],
    ], [0.22, 0.36, 0.42])
    cm.add('p', 'Đông Quân có 24 commit không merge và 5 merge commit, gồm thiết kế lớp, công cụ dựng, rà soát liên phần, hồ sơ đánh giá và tích hợp. Xuân Cương có 7 commit không merge gắn với dữ liệu. Thanh Huy có 5 commit không merge và 2 merge commit cho giao diện, trạng thái màn hình và tích hợp. Ngọc Phúc có 5 commit không merge và 1 merge commit cho mô hình, kiến trúc và hợp đồng triển khai.')
    cm.add('p', 'Số commit không phải tỷ lệ đóng góp. Một commit có thể thay đổi nhiều phần; hình, HTML và PDF sinh lại làm tăng số file mà không tương ứng với lượng công việc thiết kế mới. Báo cáo không dùng số dòng thay đổi hoặc dung lượng file sinh ra để xếp hạng thành viên.')
    cm.add('h', '3. Phân loại thay đổi')
    cm.add('table', ['Loại thay đổi', 'Số commit', 'Ý nghĩa'], [
        ['Thiết kế và đặc tả', str(commit_categories['Thiết kế và đặc tả']), 'Tạo hoặc mở rộng mô hình, sơ đồ và nội dung đặc tả.'],
        ['Rà soát và đồng bộ', str(commit_categories['Rà soát và đồng bộ']), 'Chỉnh quy tắc, điều kiện và hợp đồng liên phần theo review.'],
        ['Công cụ và bản xuất', str(commit_categories['Công cụ và bản xuất']), 'Bộ dựng sơ đồ, font, tài nguyên SVG và bản báo cáo.'],
        ['Nhật ký và hồ sơ', str(commit_categories['Nhật ký và hồ sơ']), 'Hồ sơ AI và bảng đánh giá thành viên.'],
        ['Tích hợp nhánh', '8', 'Merge commit; giữ quan hệ cha trong lịch sử Git.'],
    ], [0.29, 0.14, 0.57])
    cm.add('figure', 'assets/commit-theo-loai.png', 'Hình 2. Phân loại commit theo mục đích chính. Mỗi commit được tính ở một nhóm.')
    cm.add('p', 'Hai nhóm thiết kế, đặc tả và rà soát, đồng bộ có 30 commit. Chuỗi thay đổi bao phủ cả bốn phần được phân công: mô hình và kiến trúc, lớp, dữ liệu, giao diện. Các commit về công cụ và bản xuất bổ sung khả năng tái tạo tài liệu; chúng được tách khỏi nhóm thiết kế để đọc đúng bản chất thay đổi.')
    cm.add('p', 'Mỗi commit được gán một mục đích chính sau khi đối chiếu tiêu đề, đường dẫn thay đổi và loại commit. Merge commit luôn vào nhóm tích hợp; các commit còn lại được phân theo nội dung chính. Bảng phân loại đầy đủ nằm trong evidence/commits.json để kiểm tra từng trường hợp.')
    cm.add('h', '4. Bằng chứng theo phần việc')
    cm.add('table', ['Phần thiết kế', 'PR và tác giả chính', 'Commit tiêu biểu'], [
        ['Mô hình quan niệm và kiến trúc', '[PR #22]('+REPO_URL+'/pull/22); Ngọc Phúc', link_commit('db01c5e')+'; '+link_commit('f014d28')+'; '+link_commit('4df6758')],
        ['Sơ đồ lớp và đặc tả lớp', '[PR #25]('+REPO_URL+'/pull/25); Đông Quân', link_commit('8b46e01')+'; '+link_commit('f745c83')+'; '+link_commit('c1f7918')],
        ['Sơ đồ và đặc tả dữ liệu', '[PR #24]('+REPO_URL+'/pull/24); Xuân Cương', link_commit('421f2b1')+'; '+link_commit('ea0e9d8')+'; '+link_commit('42b21b2')],
        ['Sơ đồ màn hình và đặc tả giao diện', '[PR #23]('+REPO_URL+'/pull/23); Thanh Huy', link_commit('9088448')+'; '+link_commit('bece2df')+'; '+link_commit('eb09e40')],
    ], [0.29, 0.37, 0.34])
    cm.add('p', 'Bảng thể hiện phần phụ trách chính theo tài liệu phân công và PR; các sửa liên phần vẫn giữ tác giả Git thực tế. Ví dụ, các commit e51f224, eb76469 và cfa919c mang author Đông Quân dù chỉnh phần dữ liệu, kiến trúc và giao diện. Không chuyển các commit này sang tên người phụ trách phần tương ứng.')
    cm.add('h', '5. Các điểm cần đọc đúng trong lịch sử')
    cm.add('p', 'Ba commit 8700b99, 16d02f0 và fad1484 cùng mang bản sửa tài nguyên SVG trong tools/render_report.py. Kiểm tra git patch-id --stable cho riêng file này trả cùng mã 367008816de3a52abf4b3ae7c16a19d2706f43c1. Vì vậy, giữ cả ba commit để phản ánh lịch sử nhánh, nhưng không diễn giải thành ba giải pháp kỹ thuật độc lập.')
    cm.add('p', 'Merge commit 82374d9 vừa tích hợp dev vào nhánh dữ liệu vừa hoàn thiện phần dữ liệu theo thiết kế lớp. Dù có sửa nội dung khi giải quyết conflict, commit vẫn thuộc nhóm tích hợp theo quy tắc phân loại. Chi tiết và tác giả được giữ trong phụ lục, không bỏ khỏi bằng chứng.')
    cm.add('p', 'Lịch sử Git chứng minh các thay đổi đã được ghi nhận và quan hệ tích hợp, không chứng minh riêng mức độ sử dụng AI hoặc công sức cá nhân. Nhóm đã xác nhận mỗi người đóng góp 25% và dùng chữ ký là họ tên không dấu; các giá trị này không được tính từ số commit.')
    cm.add('h', f'Phụ lục A. Toàn bộ {total} commit')
    cm.add('p', 'Các commit được nhóm theo mục đích chính, sau đó theo tác giả và mã commit để hỗ trợ tra cứu nội dung. Mỗi hồ sơ giữ mã, tác giả gốc, timestamp, commit cha và các đường dẫn tiêu biểu. Danh sách file đầy đủ nằm trong evidence/commits.json; với merge commit, đường dẫn được đối chiếu với cha thứ nhất và không được coi là toàn bộ phần việc mới của tác giả merge.')
    ordered = sorted(commits, key=lambda c:(COMMIT_ORDER.index(c['category']), MEMBERS.index(c['member']), c['sha']))
    for index, c in enumerate(ordered, 1):
        authored = datetime.fromisoformat(c['authored']).astimezone(__import__('datetime').timezone(__import__('datetime').timedelta(hours=7))).strftime('%d/%m/%Y %H:%M:%S')
        committed = datetime.fromisoformat(c['committed']).astimezone(__import__('datetime').timezone(__import__('datetime').timedelta(hours=7))).strftime('%d/%m/%Y %H:%M:%S')
        cm.add('card', f'C{index:02}. {c["short"]} - {c["subject"]}', [
            '**Commit:** '+link_commit(c['sha']),
            f'**Tác giả Git:** {c["author"]}; **Thành viên đối chiếu:** {c["member"]}.',
            f'**Author timestamp (UTC+7):** {authored}; **Committer timestamp (UTC+7):** {committed}.',
            '**Loại:** '+c['category']+'; **Commit cha:** '+', '.join(p[:7] for p in c['parents'])+'.',
            '**File tiêu biểu:** '+'; '.join(c['files'][:4])+(f'; và {len(c["files"])-4} file khác.' if len(c['files'])>4 else '.'),
        ])
    return ai, cm

def charts(records, commits, ai_only=False):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    font = font_manager.FontProperties(fname='C:/Windows/Fonts/segoeui.ttf')
    font_manager.fontManager.addfont('C:/Windows/Fonts/segoeui.ttf')
    plt.rcParams.update({'font.family':font.get_name(), 'font.size':11, 'axes.spines.top':False, 'axes.spines.right':False, 'axes.spines.left':False, 'axes.edgecolor':'#cbd5e1', 'axes.labelcolor':'#334155', 'xtick.color':'#64748b','ytick.color':'#172b4d', 'savefig.facecolor':'white'})
    for sub in ['AI-Usage','Commit-History']:
        (PACKAGE/sub/'assets').mkdir(parents=True,exist_ok=True)
    def bar(labels, values, path, xlabel):
        fig,ax=plt.subplots(figsize=(8.4,3.5))
        ax.barh(labels,values,height=.56,color='#285c87',zorder=3)
        ax.invert_yaxis();ax.grid(axis='x',color='#e8eef4',zorder=0)
        ax.tick_params(axis='y',length=0,pad=10);ax.set_xlabel(xlabel,labelpad=12)
        ax.set_xlim(0,max(values)*1.18)
        from matplotlib.ticker import MaxNLocator
        ax.xaxis.set_major_locator(MaxNLocator(integer=True,nbins=6))
        for i,v in enumerate(values):ax.text(v+max(values)*.025,i,str(v),va='center',fontweight='bold',color='#19334a')
        fig.tight_layout(pad=1.5);fig.savefig(path,dpi=190);plt.close(fig)
    am=Counter(r['member'] for r in records for _ in r['ids'])
    labels=MEMBERS
    bar(labels,[am[m] for m in MEMBERS],PACKAGE/'AI-Usage/assets/ai-theo-thanh-vien.png','Số prompt có ID')
    ac=Counter(r['category'] for r in records for _ in r['ids'])
    bar(AI_ORDER,[ac[c] for c in AI_ORDER],PACKAGE/'AI-Usage/assets/ai-theo-muc-dich.png','Số prompt có ID')
    if ai_only:return
    cc=Counter(c['category'] for c in commits)
    bar(COMMIT_ORDER,[cc[c] for c in COMMIT_ORDER],PACKAGE/'Commit-History/assets/commit-theo-loai.png','Số commit')
    fig,ax=plt.subplots(figsize=(8.4,3.5))
    non=[sum(c['member']==m and not c['merge'] for c in commits) for m in MEMBERS]
    merge=[sum(c['member']==m and c['merge'] for c in commits) for m in MEMBERS]
    ax.barh(MEMBERS,non,height=.55,color='#285c87',label='Không merge',zorder=3)
    ax.barh(MEMBERS,merge,left=non,height=.55,color='#c18b36',label='Merge commit',zorder=3)
    ax.invert_yaxis();ax.grid(axis='x',color='#e8eef4',zorder=0);ax.tick_params(axis='y',length=0,pad=10)
    ax.set_xlabel('Số commit',labelpad=12);ax.set_xlim(0,33);ax.legend(loc='lower right',frameon=False)
    for i,(n,m) in enumerate(zip(non,merge)):
        ax.text(n/2,i,str(n),ha='center',va='center',color='white',fontweight='bold')
        if m:ax.text(n+m/2,i,str(m),ha='center',va='center',color='white',fontweight='bold')
        ax.text(n+m+.5,i,str(n+m),va='center',fontweight='bold',color='#19334a')
    from matplotlib.ticker import MaxNLocator
    ax.xaxis.set_major_locator(MaxNLocator(integer=True,nbins=6))
    fig.tight_layout(pad=1.5);fig.savefig(PACKAGE/'Commit-History/assets/commit-theo-tac-gia.png',dpi=190);plt.close(fig)

def markdown(report):
    lines=[f'# {report.title}', '', '**Nhóm:** 10 · **Template:** 2', '', report.subtitle, '', '| Chỉ số | Giá trị |', '|---|---|']
    lines += [f'| {label} | {value} |' for value,label in report.metrics]
    lines += ['']
    for block in report.blocks:
        kind,*d=block
        if kind=='h':lines += ['## '+d[0],'']
        elif kind=='h3':lines += ['### '+d[0],'']
        elif kind=='p':lines += [d[0],'']
        elif kind=='quote':
            lines += ['> '+line if line else '>' for line in d[0].splitlines()]
            lines += ['']
        elif kind=='page':pass
        elif kind=='figure':lines += [f'![{d[1]}]({d[0]})','']
        elif kind=='table':
            headers,rows,_=d
            lines += ['| '+' | '.join(headers)+' |','|'+'|'.join('---' for _ in headers)+'|']
            lines += ['| '+' | '.join(str(x).replace('|',r'\|') for x in row)+' |' for row in rows]
            lines += ['']
        elif kind=='card':
            lines += ['### '+d[0],'']
            lines += [p.replace('<br>','; ')+'\n' for p in d[1]]
    return '\n'.join(lines)

def pdf_report(report, folder, filename):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, LongTable, TableStyle, Image, KeepTogether, PageBreak
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    for name,file in [('Segoe','segoeui.ttf'),('Segoe-Bold','segoeuib.ttf'),('Segoe-Italic','segoeuii.ttf'),('Segoe-BoldItalic','segoeuiz.ttf')]:
        if name not in pdfmetrics.getRegisteredFontNames():pdfmetrics.registerFont(TTFont(name,'C:/Windows/Fonts/'+file))
    pdfmetrics.registerFontFamily('Segoe',normal='Segoe',bold='Segoe-Bold',italic='Segoe-Italic',boldItalic='Segoe-BoldItalic')
    ink=colors.HexColor('#152c42');blue=colors.HexColor('#285c87');muted=colors.HexColor('#516474')
    styles={
        'body':ParagraphStyle('Body',fontName='Segoe',fontSize=10,leading=15,spaceAfter=9,textColor=ink),
        'heading':ParagraphStyle('Heading',fontName='Segoe-Bold',fontSize=15,leading=20,spaceBefore=18,spaceAfter=10,textColor=blue,keepWithNext=True),
        'card':ParagraphStyle('Card',fontName='Segoe-Bold',fontSize=10.2,leading=14,spaceBefore=10,spaceAfter=6,textColor=blue,keepWithNext=True),
        'small':ParagraphStyle('Small',fontName='Segoe',fontSize=8.5,leading=12,spaceAfter=5,textColor=muted,splitLongWords=True),
        'cell':ParagraphStyle('Cell',fontName='Segoe',fontSize=8.5,leading=12,textColor=ink,splitLongWords=True),
        'th':ParagraphStyle('TH',fontName='Segoe-Bold',fontSize=8.6,leading=12,textColor=colors.white),
        'title':ParagraphStyle('Title',fontName='Segoe-Bold',fontSize=29,leading=36,textColor=ink,spaceAfter=17),
        'kicker':ParagraphStyle('Kicker',fontName='Segoe-Bold',fontSize=11,leading=17,textColor=blue,spaceAfter=20),
        'metric':ParagraphStyle('Metric',fontName='Segoe-Bold',fontSize=27,leading=34,textColor=blue),
    }
    def rich(s):
        s=html.escape(str(s).replace('<br>','; '))
        s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',lambda m:f'<link href="{m[2]}" color="#285c87">{m[1]}</link>',s)
        s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
        return s.replace('`','')
    def para(s,kind='body'):return Paragraph(rich(s),styles[kind])
    W=A4[0]-88
    story=[Spacer(1,58),para('NHÓM 10 / TEMPLATE 2','kicker'),para(report.title,'title'),para(report.subtitle),Spacer(1,26)]
    tiles=[[para(value,'metric') for value,label in report.metrics],[para(label,'small') for value,label in report.metrics]]
    tile=Table(tiles,colWidths=[W/3]*3)
    tile.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#edf3f7')),('BOX',(0,0),(-1,-1),.6,colors.HexColor('#d9e4ec')),('LEFTPADDING',(0,0),(-1,-1),15),('TOPPADDING',(0,0),(-1,0),16),('BOTTOMPADDING',(0,1),(-1,1),16),('VALIGN',(0,0),(-1,-1),'TOP')]))
    story += [tile,Spacer(1,31),para('Hệ thống lưu trữ hình ảnh tích hợp tác nhân thông minh phục vụ truy vấn dữ liệu','small'),PageBreak()]
    for block in report.blocks:
        kind,*d=block
        if kind=='h':
            story.append(para(d[0],'heading'))
        elif kind=='h3':story.append(para(d[0],'card'))
        elif kind=='p':story.append(para(d[0]))
        elif kind=='quote':
            for chunk in re.split(r'\n\s*\n',d[0]):
                if chunk.strip():
                    story.append(para(' '.join(chunk.splitlines()),'small'))
            story.append(Spacer(1,7))
        elif kind=='page':story.append(PageBreak())
        elif kind=='figure':
            from PIL import Image as PILImage
            path=folder/d[0]
            with PILImage.open(path) as im:width,height=im.size
            story.append(KeepTogether([Spacer(1,7),Image(str(path),width=W,height=W*height/width),para(d[1],'small'),Spacer(1,9)]))
        elif kind=='table':
            headers,rows,widths=d
            data=[[para(x,'th') for x in headers]]+[[para(x,'cell') for x in row] for row in rows]
            table=LongTable(data,colWidths=[W*v for v in widths],repeatRows=1,hAlign='LEFT')
            table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),blue),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f3f6f9')]),('LINEBELOW',(0,0),(-1,0),.6,blue),('LINEBELOW',(0,1),(-1,-1),.35,colors.HexColor('#d6e0e8')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]))
            group=[table,Spacer(1,10)]
            if story and isinstance(story[-1],Paragraph) and story[-1].getPlainText().startswith('MSSV:'):
                group.insert(0,story.pop())
                if story and isinstance(story[-1],Paragraph) and story[-1].style.name=='Card':
                    group.insert(0,story.pop())
            if story and isinstance(story[-1],Paragraph) and story[-1].style.name=='Heading':
                group.insert(0,story.pop())
            if len(rows)<=8:story.append(KeepTogether(group))
            else:story.extend(group)
        elif kind=='card':
            story.append(KeepTogether([para(d[0],'card')]+[para(s,'small') for s in d[1]]+[Spacer(1,7)]))
    def frame(c,doc):
        c.saveState()
        if doc.page>1:
            c.setStrokeColor(colors.HexColor('#d4dfe8'));c.line(44,806,A4[0]-44,806)
            c.setFont('Segoe',8);c.setFillColor(muted);c.drawString(44,816,report.title+' / Nhóm 10')
        c.setFont('Segoe',8);c.setFillColor(muted);c.drawString(44,25,report.code);c.drawRightString(A4[0]-44,25,str(doc.page));c.restoreState()
    doc=SimpleDocTemplate(str(folder/filename),pagesize=A4,rightMargin=44,leftMargin=44,topMargin=53,bottomMargin=45,title=report.title,author='Nhóm 10',pageCompression=1)
    doc.build(story,onFirstPage=frame,onLaterPages=frame)

def package_sources(records,commits):
    PACKAGE.mkdir(parents=True,exist_ok=True);QA.mkdir(parents=True,exist_ok=True)
    target=PACKAGE/'Template2';target.mkdir(exist_ok=True)
    for suffix in ['.md','.pdf']:
        source = TEMPLATE_PDF if suffix=='.pdf' else ROOT/f'reports/Template2/Template2-ThietKe{suffix}'
        shutil.copy2(source,target/f'Template2-ThietKe{suffix}')
    shutil.copytree(ROOT/'reports/Template2/images',target/'images',dirs_exist_ok=True)
    # Copy the prototype PNGs actually referenced by the Markdown, keeping relative paths portable.
    source=(ROOT/'reports/Template2/Template2-ThietKe.md').read_text(encoding='utf-8')
    image_refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',re.sub(r'<!--.*?-->','',source,flags=re.S))
    for ref in image_refs:
        src=(ROOT/'reports/Template2'/ref).resolve()
        dst=(target/ref).resolve()
        assert dst.is_relative_to(PACKAGE.resolve())
        assert src.is_file(),src
        dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
    for suffix in ['.md','.pdf']:
        source = TEMPLATE_PDF if suffix=='.pdf' else ROOT/f'reports/Template2/Template2-ThietKe{suffix}'
        assert hashlib.sha256((target/f'Template2-ThietKe{suffix}').read_bytes()).digest()==hashlib.sha256(source.read_bytes()).digest()
    (PACKAGE/'AI-Usage/nguon').mkdir(parents=True,exist_ok=True)
    log_text=(ROOT/'docs/ai-usage/AI-Usage-T02.md').read_text(encoding='utf-8')
    # Keep the source records intact; rebase the one repository-internal help link for portability.
    log_text=log_text.replace('../../AGENTS.md',f'{REPO_URL}/blob/{SNAPSHOT}/AGENTS.md')
    (PACKAGE/'AI-Usage/nguon/AI-Usage-T02.md').write_text(log_text,encoding='utf-8')
    for sub,data,name in [('AI-Usage',records,'prompts.json'),('Commit-History',commits,'commits.json')]:
        evidence=PACKAGE/sub/'evidence';evidence.mkdir(parents=True,exist_ok=True)
        (evidence/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')

def write_inventory():
    content=f'''# Hồ sơ Template 2 - Nhóm 10

Đề tài: Hệ thống lưu trữ hình ảnh tích hợp tác nhân thông minh phục vụ truy vấn dữ liệu.

## Tài liệu chính

| Nội dung | Markdown | PDF |
|---|---|---|
| Báo cáo thiết kế | [Template2-ThietKe.md](Template2/Template2-ThietKe.md) | [Template2-ThietKe.pdf](Template2/Template2-ThietKe.pdf) |
| Hồ sơ sử dụng AI | [AI-Usage-T02.md](AI-Usage/AI-Usage-T02.md) | [AI-Usage-T02.pdf](AI-Usage/AI-Usage-T02.pdf) |
| Lịch sử commit | [Commit-History-T02.md](Commit-History/Commit-History-T02.md) | [Commit-History-T02.pdf](Commit-History/Commit-History-T02.pdf) |

## Bằng chứng và tài nguyên

- `AI-Usage/nguon/AI-Usage-T02.md`: bản nhật ký nguồn, giữ bảng đối chiếu ID.
- `AI-Usage/evidence/prompts.json`: dữ liệu từng dòng và nhãn phân loại của báo cáo AI.
- `Commit-History/evidence/commits.json`: 49 commit, author gốc, commit cha và toàn bộ đường dẫn thay đổi.
- `Template2/images/` và `Template1/images/prototype/`: hình đi kèm, giữ đường dẫn tương đối để mở bản Markdown sau khi giải nén.
- `AI-Usage/assets/` và `Commit-History/assets/`: hình thống kê theo thành viên, mục đích và loại thay đổi.

## Phạm vi nguồn

Báo cáo thiết kế lấy từ snapshot `{SNAPSHOT}`; PDF được dựng riêng cho gói nộp, không đưa bản xuất mới lên Git. Phạm vi commit là `{BASE_REF[:7]}..{SNAPSHOT[:7]}`. Nhật ký nguồn là bản working tree đã sắp ID, chưa commit. Các tài liệu tổng hợp được dựng cùng dữ liệu cho Markdown và PDF.

Mở các PDF để đọc độc lập. Để xem Markdown có hình, giải nén toàn bộ gói và giữ cấu trúc thư mục.
'''
    (PACKAGE/'README.md').write_text(content,encoding='utf-8')
    note='''# Các mục chờ nhóm duyệt trước khi nộp

- Đã xác nhận bảng đánh giá: mỗi người 25%; chữ ký lần lượt là Ngo Nguyen Dong Quan, Nguyen Pham Xuan Cuong, Nguyen Le Thanh Huy và Nguyen Ngoc Phuc.
- Đã xác nhận Nguyen Ngoc Phuc và Ngọc Phúc là cùng thành viên; hồ sơ AI gộp thành một nhóm có 8 prompt.
- Bản nhật ký đã hòa giải ID chưa được commit. Báo cáo commit chỉ tính các commit thật trong snapshot đã chốt, không tạo commit giả cho bước đóng gói.
- Cần nhóm kiểm tra, ký duyệt nội dung và xác nhận yêu cầu nộp của lớp trước khi gửi gói. Gói này chưa được nộp lên hệ thống môn học.

Không thêm bản ghi AI. Chỉ bảng đánh giá trong Markdown được commit và push ở nhánh docs/template2-member-assessment; các PDF chỉ nằm trong hồ sơ nộp. Chưa cập nhật nhánh main hoặc nộp bài.
'''
    (BASE/'Template2/CAN-DUYET.md').write_text(note,encoding='utf-8')
    manifest=[]
    for p in sorted(PACKAGE.rglob('*')):
        if p.is_file():manifest.append({'path':p.relative_to(PACKAGE).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    (BASE/'Template2/manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    zip_path=BASE/'Template2/Group10.zip'
    with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for p in sorted(PACKAGE.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(PACKAGE.parent))
    print('Package:',zip_path,'bytes:',zip_path.stat().st_size,'files:',len(manifest))

def build():
    records,commits=load_data()
    before=hashlib.sha256((ROOT/'docs/ai-usage/AI-Usage-T02.md').read_bytes()).hexdigest()
    package_sources(records,commits)
    charts(records,commits)
    models=make_models(records,commits)
    for model,sub,name in zip(models,['AI-Usage','Commit-History'],['AI-Usage-T02','Commit-History-T02']):
        folder=PACKAGE/sub
        (folder/(name+'.md')).write_text(markdown(model),encoding='utf-8')
        pdf_report(model,folder,name+'.pdf')
        (QA/(name+'-model.json')).write_text(json.dumps(model.__dict__,ensure_ascii=False,indent=2),encoding='utf-8')
        print('Built:',name)
    assert before==hashlib.sha256((ROOT/'docs/ai-usage/AI-Usage-T02.md').read_bytes()).hexdigest()
    write_inventory()

if __name__ == '__main__':
    build()
