from pathlib import Path
from datetime import datetime, timezone, timedelta
from collections import Counter
import json
import re
import textwrap
import subprocess
import math
from PIL import Image, ImageDraw, ImageFont
from build_submission import ROOT, QA, PACKAGE, BASE_REF, SNAPSHOT, REPO_URL, MEMBERS, Report, git

DATA=QA/'git-pr-evidence'
ASSETS=PACKAGE/'Commit-History/assets'
ASSETS.mkdir(parents=True,exist_ok=True)
FULL={
    'Đông Quân':('Ngô Nguyễn Đông Quân','24120505','DongQuanz'),
    'Xuân Cương':('Nguyễn Phạm Xuân Cương','24120499','meoden2k'),
    'Thanh Huy':('Nguyễn Lê Thanh Huy','24120501','thanhhuy0217'),
    'Ngọc Phúc':('Nguyễn Ngọc Phúc','24120214','nguyenngocphucmkkt-cyber'),
}
LOGIN={v[2].lower():k for k,v in FULL.items()}
COLORS={'Đông Quân':'#0877bb','Xuân Cương':'#ae6c12','Thanh Huy':'#7846bd','Ngọc Phúc':'#078b79','Ngoài phạm vi':'#9ba9b5'}

def member(user):return LOGIN.get(user.get('login','').lower(),user.get('login','Không xác định'))
def date(value):
    if not value:return 'Không có'
    return datetime.fromisoformat(value.replace('Z','+00:00')).astimezone(timezone(timedelta(hours=7))).strftime('%d/%m/%Y %H:%M:%S')
def num(n):return f'{n:,}'.replace(',','.')
def sha_link(sha):return f'[{sha[:7]}]({REPO_URL}/commit/{sha})'
def pr_link(n):return f'[#{n}]({REPO_URL}/pull/{n})'
def body(s):return re.sub(r'\n{3,}','\n\n',(s or '').replace('\r\n','\n').replace('\r','\n')).strip()

def load():
    commits=json.loads((DATA/'commits.json').read_text(encoding='utf-8'))
    prs=[json.loads((DATA/f'pr-{n}.json').read_text(encoding='utf-8')) for n in [22,23,24,25]]
    for c in commits:
        c['prs']=[p['pr']['number'] for p in prs if any(x['sha']==c['sha'] for x in p['commits'])]
    assert len(commits)==49 and len({c['sha'] for c in commits})==49
    return commits,prs

def diff_chart(commits):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    font_manager.fontManager.addfont('C:/Windows/Fonts/segoeui.ttf')
    plt.rcParams['font.family']=font_manager.FontProperties(fname='C:/Windows/Fonts/segoeui.ttf').get_name()
    fig,ax=plt.subplots(figsize=(8.4,3.7))
    additions=[sum(c['added'] for c in commits if c['member']==m and not c['merge']) for m in MEMBERS]
    deletions=[sum(c['deleted'] for c in commits if c['member']==m and not c['merge']) for m in MEMBERS]
    ax.barh(MEMBERS,additions,height=.58,color='#238668',label='Dòng thêm',zorder=3)
    ax.barh(MEMBERS,[-x for x in deletions],height=.58,color='#bd4f50',label='Dòng xóa',zorder=3)
    ax.axvline(0,color='#516a7f',linewidth=.8);ax.invert_yaxis();ax.grid(axis='x',color='#e6edf2',zorder=0)
    ax.set_xlim(-max(deletions)*1.65,max(additions)*1.25)
    for i,(a,d) in enumerate(zip(additions,deletions)):
        ax.text(a+200,i,'+'+num(a),va='center',fontsize=10,color='#173348')
        ax.text(-d-200,i,'-'+num(d),va='center',ha='right',fontsize=10,color='#173348')
    ax.set_xlabel('Dòng thay đổi trong các file thuộc phạm vi Template 2',labelpad=10)
    ax.legend(loc='lower right',frameon=False,fontsize=10)
    ax.tick_params(axis='y',length=0,pad=10)
    for side in ['top','right','left']:ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color('#cbd5e1');fig.tight_layout(pad=1.4)
    fig.savefig(ASSETS/'git-diff.png',dpi=210);plt.close(fig)

def metro(commits):
    lookup={c['sha']:c for c in commits}
    order=git('rev-list','--topo-order',f'{BASE_REF}..{SNAPSHOT}').splitlines()
    assert set(order)==set(lookup)
    outside=sorted({p for c in commits for p in c['parents'] if p not in lookup})
    nodes=[lookup[s] for s in order]+[dict(sha=s,short=s[:7],parents=[],member='Ngoài phạm vi',merge=False,subject='Commit thuộc hồ sơ đã chốt; không tính vào 49 commit Template 2.',prs=[]) for s in outside]
    index={c['sha']:i for i,c in enumerate(nodes)}
    active=[];rows=[];segments=[]
    for i,c in enumerate(nodes):
        if c['sha'] not in active:active.append(c['sha'])
        before=active.copy();col=before.index(c['sha']);after=before.copy();after.pop(col)
        for offset,parent in enumerate(c['parents']):
            assert index[parent]>i,(c['short'],parent)
            if parent not in after:after.insert(min(col+offset,len(after)),parent)
        for j,target in enumerate(before):
            if target!=c['sha']:
                segments.append(dict(row=i,col0=j,col1=after.index(target),color='#9fb1bf',width=3))
        for j,parent in enumerate(c['parents']):
            segments.append(dict(row=i,col0=col,col1=after.index(parent),color=COLORS[c['member']],width=5))
        rows.append(dict(row=i,col=col,before=before,after=after,sha=c['sha'],parents=c['parents']))
        active=after
    assert not active
    edge_count=sum(len(c['parents']) for c in commits)
    assert edge_count==57
    (DATA/'metro-layout.json').write_text(json.dumps({'commits':49,'boundary_nodes':outside,'parent_edges':edge_count,'rows':rows},ensure_ascii=False,indent=2),encoding='utf-8')
    font=lambda size,bold=False:ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if bold else 'segoeui.ttf'),size)
    W=1500;step=78;top=178;per_page=13
    panels=math.ceil(len(nodes)/per_page)
    max_lane=max(max(len(r['before']),len(r['after'])) for r in rows)
    graph_width=max(235,max_lane*34+50)
    label_x=graph_width+55
    paths=[]
    for panel,start in enumerate(range(0,len(nodes),per_page),1):
        end=min(start+per_page,len(nodes));height=top+(end-start)*step+88
        im=Image.new('RGB',(W,height),'white');d=ImageDraw.Draw(im)
        d.text((35,20),f'METRO COMMIT / {panel}-{panels}',font=font(32,True),fill='#173348')
        d.text((35,66),'Quan hệ cha-con theo thứ tự topo; nút vòng đôi là merge commit.',font=font(22),fill='#516474')
        x=35
        for m in MEMBERS:
            d.ellipse((x,113,x+16,129),fill=COLORS[m]);d.text((x+25,105),m,font=font(21),fill='#243c51');x+=300
        d.line((35,147,W-35,147),fill='#d9e4ec',width=2)
        def X(col):return 50+col*34
        def Y(row):return top+(row-start)*step
        clip_top=top-20;clip_bottom=top+(end-start-1)*step+35
        overlay=Image.new('RGB',im.size,'white');line=ImageDraw.Draw(overlay)
        for s in segments:
            if s['row']<start-1 or s['row']>=end:continue
            x0,x1=X(s['col0']),X(s['col1']);y0,y1=Y(s['row']),Y(s['row']+1)
            line.line([(x0,y0),(x0,y0+step*.35),(x1,y0+step*.7),(x1,y1)],fill=s['color'],width=s['width'],joint='curve')
        im.paste(overlay.crop((0,clip_top,graph_width,clip_bottom)),(0,clip_top));d=ImageDraw.Draw(im)
        for i in range(start,end):
            c=nodes[i];x,y=X(rows[i]['col']),Y(i);color=COLORS[c['member']]
            if c['merge']:
                d.ellipse((x-13,y-13,x+13,y+13),fill='white',outline=color,width=3)
                d.ellipse((x-7,y-7,x+7,y+7),fill=color)
            elif c['member']=='Ngoài phạm vi':d.ellipse((x-8,y-8,x+8,y+8),fill='white',outline=color,width=3)
            else:d.ellipse((x-8,y-8,x+8,y+8),fill=color)
            label=f'{c["short"]}  /  {c["member"]}'
            if c['merge']:label+='  /  MERGE'
            if c['prs']:label+='  /  '+', '.join('#'+str(p) for p in c['prs'])
            d.text((label_x,y-17),label,font=font(23,True),fill=color)
            subject=c['subject']
            while d.textlength(subject,font=font(21))>W-label_x-40:subject=subject[:-2]
            if subject!=c['subject']:subject=subject.rstrip(' .')+'…'
            d.text((label_x,y+17),subject,font=font(21),fill='#243c51')
        d.text((35,height-39),'SHA được dùng để tra cứu đầy đủ ở bảng lịch sử commit. Tuyến tiếp tục ở phần kế tiếp nếu bị ngắt trang.',font=font(19),fill='#687d8e')
        p=ASSETS/f'git-metro-{panel}.png';im.save(p);paths.append(p)
    return paths

def make_commit_report():
    commits,prs=load();diff_chart(commits);panels=metro(commits)
    conversation=sum(len(p['conversation']) for p in prs);inline=sum(len(p['inline']) for p in prs);review_count=sum(len(p['reviews']) for p in prs)
    assert (conversation,inline,review_count)==(12,2,2)
    report=Report('Lịch sử Git và thảo luận Pull Request','Template 2 / Commit, sơ đồ nhánh và nhận xét PR','GIT-PR-T02',[('49','commit riêng biệt'),('4','Pull Request'),('14','comment')])
    report.add('h','1. Tổng quan hoạt động')
    report.add('p','Trong phạm vi Template 2 có 49 commit riêng biệt, gồm 41 commit không merge và 8 merge commit. Có 4 PR đã merge vào dev: #22, #23, #24 và #25. Trao đổi trên GitHub gồm 14 comment (12 hội thoại, 2 nhận xét trên file) và 2 lượt review đã gửi. Hai lượt review mang trạng thái COMMENTED; không gộp số lượt review vào số comment.')
    report.add('p',f'Bản chốt nội dung là {sha_link(SNAPSHOT)}; phạm vi Git được xác định bằng tập commit {BASE_REF[:7]}..{SNAPSHOT[:7]}. Snapshot gồm bản thiết kế đã tích hợp và commit xác nhận bảng đánh giá thành viên. Có 48 commit đã thuộc dev; commit 5096b4f nằm ở nhánh docs/template2-member-assessment và chưa có PR trong tập dữ liệu này.')
    author_rows=[]
    for m in MEMBERS:
        own=[c for c in commits if c['member']==m];content=[c for c in own if not c['merge']]
        author_rows.append([FULL[m][0]+' / '+FULL[m][2],str(len(content)),str(sum(c['merge'] for c in own)),f'+{num(sum(c["added"] for c in content))} / -{num(sum(c["deleted"] for c in content))}'])
    report.add('table',['Thành viên / tài khoản','Không merge','Merge','Dòng thêm / xóa'],author_rows+[['Tổng','41','8','+20.647 / -5.643']],[.38,.16,.12,.34])
    report.add('figure','assets/commit-theo-tac-gia.png','Hình 1. Số commit theo tác giả Git; tách commit không merge và merge commit.')
    report.add('figure','assets/git-diff.png','Hình 2. Tổng dòng thêm và xóa của commit không merge trên các file thuộc phạm vi Template 2.')
    report.add('p','Diff là tổng các thao tác thay đổi trong từng commit, không phải số dòng còn lại trong bản báo cáo cuối. HTML, SVG và các tệp được sinh lại có thể làm số liệu lớn; file nhị phân được ghi riêng. Không dùng các con số này để tính tỷ lệ đóng góp. Nhóm đã xác nhận mỗi thành viên đóng góp 25%.')
    report.add('h3','Nhận xét từ bằng chứng thay đổi và review')
    report.add('p','Các trao đổi tập trung vào tính nhất quán giữa mô hình, kiến trúc, lớp và dữ liệu: phiên bản đề xuất, mã yêu cầu chống thực thi lặp, cấu hình triển khai và quyền ghi của worker. Nhận xét dưới đây được đối chiếu với commit và giữ tách biệt với nội dung nguyên văn ở mục 5.')
    report.add('table',['Bằng chứng','Nhận xét tổng hợp'],[
        [pr_link(22)+'; '+sha_link('f014d28')+'; '+sha_link('076c37a')+'; '+sha_link('4df6758'),'Review yêu cầu làm rõ triển khai và đồng bộ thời hạn phiên, mã email. Các commit kiến trúc bổ sung phương án demo và đồng bộ hợp đồng xác thực với thiết kế lớp.'],
        [pr_link(25)+'; '+sha_link('10bc286')+'; '+sha_link('c1f7918'),'Huy nêu trường hợp worker cũ trả kết quả sau khi job được nhận lại. Thiết kế đã bổ sung leaseToken và điều kiện kiểm tra trước heartbeat/complete/fail; phản hồi của Quân trên PR ghi nhận đã sửa.'],
        [pr_link(24)+'; '+sha_link('423e0c1')+'; '+sha_link('ea0e9d8')+'; '+sha_link('82374d9'),'Nhận xét yêu cầu dữ liệu phục hồi và xác thực được ánh xạ vào bảng, khóa và payload. Bản tích hợp giữ hướng tạo job mới cho vận hành và bổ sung snapshot tác động xóa.'],
        [pr_link(23)+'; '+sha_link('9088448')+'; '+sha_link('eb09e40'),'Phần giao diện có sơ đồ điều hướng và đặc tả 22 màn hình. API GitHub không có comment hoặc review đã gửi cho PR này; không tự bổ sung nhận xét ngoài nguồn vào lịch sử PR.'],
    ],[.35,.65])
    report.add('p','Đông Quân có nhiều commit liên quan đến công cụ, đối chiếu liên phần và tích hợp; điều này giải thích vì sao số commit không chỉ phản ánh phần lớp được phân công. Ba commit 8700b99, 16d02f0 và fad1484 chứa cùng patch của tools/render_report.py; giữ cả ba để phản ánh lịch sử nhánh nhưng không xem là ba giải pháp độc lập.')
    report.add('h','2. Sơ đồ nhánh kiểu metro')
    report.add('p','Metro thể hiện đầy đủ 49 commit cùng 57 quan hệ cha-con, chia thành bốn phần. Màu nút phân biệt tác giả; vòng đôi đánh dấu merge commit. Các tuyến đi theo đồ thị Git và thứ tự topo. Nút rỗng a5e7a58 là mốc ngoài phạm vi Template 2, không cộng vào số commit. Nhãn của các PR được gắn theo danh sách commit mà GitHub trả về.')
    for i,p in enumerate(panels,1):
        if i>1:report.add('page')
        report.add('figure',p.relative_to(PACKAGE/'Commit-History').as_posix(),f'Hình {i+2}. Metro commit, phần {i}/{len(panels)}. Nhãn chỉ ghi SHA, tác giả, loại commit và PR liên quan.')
    report.add('page')
    report.add('h','3. Lịch sử commit theo thành viên')
    report.add('p','Timestamp trong từng dòng là committer date của Git, đổi sang UTC+7. Tiêu đề giữ theo nguồn. M đánh dấu merge commit; diff của merge được trình bày để tra cứu nhưng không cộng vào tổng dòng thêm/xóa. B là số lượt thay đổi tệp nhị phân, không phải số dòng. Các commit được liệt kê theo thứ tự topo trong từng nhóm tác giả.')
    topo={sha:i for i,sha in enumerate(git('rev-list','--topo-order',f'{BASE_REF}..{SNAPSHOT}').splitlines())}
    for i,m in enumerate(MEMBERS,1):
        full,student,login=FULL[m]
        report.add('h3',f'3.{i}. {full}')
        report.add('p',f'**MSSV:** {student} / **Tài khoản:** [{login}](https://github.com/{login}).')
        rows=[]
        for c in sorted((c for c in commits if c['member']==m),key=lambda c:topo[c['sha']]):
            diff=f'+{num(c["added"])} / -{num(c["deleted"])}'
            if c['binary_changes']:diff+='; '+str(c['binary_changes'])+' B'
            association=', '.join(pr_link(n) for n in c['prs']) or 'Trực tiếp / chưa có PR'
            association+='; '+('Trong dev' if c['in_dev'] else 'Chưa vào dev')
            rows.append([date(c['committed']),sha_link(c['sha'])+(' / M' if c['merge'] else ''),c['subject'],diff,association])
        report.add('table',['Timestamp UTC+7','SHA / loại','Tiêu đề commit','Diff Template 2','PR / tích hợp'],rows,[.17,.14,.32,.16,.21])
    report.add('h','4. Danh mục Pull Request')
    pr_rows=[]
    for p in prs:
        meta=p['pr'];n=meta['number']
        pr_rows.append([pr_link(n)+' / '+member(meta['user']),meta['title'],meta['head']['ref']+' → '+meta['base']['ref'],f'Đã merge; {len(p["conversation"])} hội thoại; {len(p["inline"])} trên file; {len(p["reviews"])} review'])
    report.add('table',['PR / người tạo','Nội dung','Nhánh','Trạng thái / trao đổi'],pr_rows,[.19,.28,.28,.25])
    report.add('p','Không cộng diff của từng PR vào tổng vì các nhánh có thể nhập nội dung của nhau. Một SHA có thể được GitHub liệt kê trong nhiều PR nhưng chỉ được tính một lần trong tập 49 commit. PR đã merge không đồng nghĩa mọi luồng nhận xét đã được đánh dấu resolved.')
    report.add('h','5. Nội dung và trao đổi trong từng PR')
    report.add('p','Mô tả và nội dung comment được giữ nguyên lời từ GitHub, kể cả phần trích dẫn trong câu trả lời. Mỗi mục có người đăng, timestamp và liên kết gốc. Review không có lời nhắn vẫn được liệt kê bằng trạng thái; không xem là comment văn bản. Trạng thái luồng inline được đọc trực tiếp từ GitHub.')
    published_comment_ids=[]
    for p in prs:
        meta=p['pr'];n=meta['number'];report.add('h3',f'PR #{n}. {meta["title"]}')
        report.add('p',f'**Người tạo:** {member(meta["user"])} ({meta["user"]["login"]}). **Nhánh:** {meta["head"]["ref"]} → {meta["base"]["ref"]}.')
        report.add('p',f'**Mở:** {date(meta["created_at"])}; **Đóng:** {date(meta["closed_at"])}; **Merge:** {date(meta["merged_at"])} (UTC+7). **Kết quả:** Đã merge. [PR gốc]({meta["html_url"]}).')
        report.add('h3','Mô tả PR')
        if body(meta.get('body')):report.add('quote',body(meta['body']))
        else:report.add('p','Không có mô tả PR trong nguồn.')
        report.add('h3','Các lượt review')
        if p['reviews']:
            rows=[]
            for r in p['reviews']:
                rows.append([date(r['submitted_at']),member(r['user']),r['state'],('Có lời nhắn ở bên dưới' if body(r.get('body')) else 'Không có lời nhắn chung; xem nhận xét trên file')+f'. [Review gốc]({r["html_url"]})'])
            report.add('table',['Timestamp UTC+7','Người review','Trạng thái','Nội dung / nguồn'],rows,[.21,.18,.18,.43])
            for r in p['reviews']:
                if body(r.get('body')):report.add('quote',body(r['body']))
        else:report.add('p','Không có lượt review đã gửi được GitHub cung cấp cho PR này.')
        report.add('h3','Các comment')
        source=[('Hội thoại',c) for c in p['conversation']]+[('Trên file',c) for c in p['inline']]
        if not source:report.add('p','Không có comment hội thoại hoặc nhận xét trên file trong nguồn GitHub của PR này.')
        thread_map={comment['databaseId']:t for t in p['threads'] for comment in t['comments']['nodes']}
        for j,(kind,c) in enumerate(source,1):
            report.add('h3',f'{n}-C{j:02}. {member(c["user"])} / {kind}')
            report.add('p',f'**Tài khoản:** {c["user"]["login"]}; **Đăng:** {date(c["created_at"])} (UTC+7). [Comment gốc]({c["html_url"]}).')
            if c.get('updated_at') and c['updated_at']!=c['created_at']:
                report.add('p',f'**Bản sửa nội dung:** {date(c["updated_at"])} (UTC+7); giữ phiên bản hiện tại GitHub cung cấp.')
            if kind=='Trên file':
                t=thread_map.get(c['id']);assert t is not None,(n,c['id'])
                line=c.get('line') or c.get('original_line')
                report.add('p',f'**File:** {c["path"]}; **Dòng:** {line}; **Luồng:** '+('Resolved' if t['isResolved'] else 'Chưa đánh dấu resolved')+'; **Vị trí:** '+('đã cũ' if t['isOutdated'] else 'hiện hành')+'.')
                if c.get('in_reply_to_id'):report.add('p',f'**Trả lời comment ID:** {c["in_reply_to_id"]}.')
            report.add('quote',body(c['body']))
            published_comment_ids.append(c['id'])
    assert len(published_comment_ids)==len(set(published_comment_ids))==14
    report.add('h','6. Phạm vi, cách tính và nguồn')
    report.add('p',f'Tập commit được khử trùng theo SHA trong phép lấy chênh lệch {BASE_REF[:7]}..{SNAPSHOT[:7]}. Đồ thị metro dùng đúng các parent SHA của Git. Mốc a5e7a58 ở ngoài tập chỉ được vẽ để nối tuyến, không tính thêm thành commit Template 2.')
    report.add('p','Phạm vi diff gồm reports/Template2/, tools/, README.md, AGENTS.md, CONTRIBUTING.md, .gitignore, docs/DECISIONS.md, docs/PROJECT_CONTEXT.md, docs/ai-usage/AI-Usage-T02.md và chỉ mục AI. Không tính các báo cáo Template 0, Template 1 hoặc nhật ký AI của các Template khác. Diff của từng commit được so với cha thứ nhất.')
    report.add('p','Tổng +20.647 / -5.643 là tổng thay đổi văn bản của 41 commit không merge trong phạm vi file đã nêu. Loại 8 merge commit khỏi phép cộng; file nhị phân chỉ được ghi bằng B. Không cộng diff của các PR và không dùng số dòng làm tỷ lệ đóng góp.')
    report.add('p','Hai review đều có trạng thái COMMENTED, không có lời nhắn chung. Hai luồng inline của PR #22 chưa được đánh dấu resolved theo API; giữ đúng trạng thái này dù PR đã merge. PR #23 không có comment/review trong dữ liệu nguồn. Nội dung đã sửa chỉ có bản hiện tại; comment đã xóa hoặc chưa gửi không được GitHub cung cấp.')
    report.add('p','Author Git, người tạo PR, người review và người đăng comment là các vai trò riêng. Các sửa liên phần và merge có thay đổi nội dung vẫn giữ tác giả Git thật; không chuyển tên theo người được phân công phụ trách tài liệu.')
    report.add('table',['Nguồn','Liên kết'],[
        ['Repository',f'[NMCNPM-Group10]({REPO_URL})'],
        ['Snapshot nội dung',sha_link(SNAPSHOT)],
        ['PR Template 2',', '.join(pr_link(n) for n in [22,23,24,25])],
        ['GitHub REST API',f'[Danh mục Pull Request]({REPO_URL}/pulls?q=is%3Apr); liên kết commit, PR, review và comment được đặt ở từng mục.'],
    ],[.28,.72])
    (DATA/'report-coverage.json').write_text(json.dumps({'commits':49,'parent_edges':57,'prs':4,'conversation_comments':12,'inline_comments':2,'reviews':2,'included_comment_ids':published_comment_ids,'metro_panels':len(panels),'added_non_merge':20647,'deleted_non_merge':5643},ensure_ascii=False,indent=2),encoding='utf-8')
    return report
