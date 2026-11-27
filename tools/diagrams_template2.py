"""Nội dung các sơ đồ lớp của Template2 (mục 3.2). Dựng lại bằng: python tools/build_diagrams.py

Tên lớp, thuộc tính và phương thức phải khớp với đặc tả ở mục 3.3 của báo cáo.
Toạ độ đặt thủ công để đường nối ngắn, vuông góc và không cắt nhau; dùng cảnh báo của build để kiểm tra.
"""
from diagram_kit import Box, Diagram, Edge, Note, Package, Seg, Sequence, Tree, MUTED

GAP = 28


def legend(d, items):
    d.add(('legend', 60, d.height - 108, d.width - 120, items))


def mini(name, kind='service', **kw):
    """Hộp chỉ có tên, dùng cho sơ đồ tổng quan."""
    stereo = kw.pop('stereo', None if kind in ('interface', 'enum') else '')
    return Box(name, 0, 0, kind, stereo=stereo, compact=True, **kw)


def row(d, boxes, cy, x0=None, span=None, gap=GAP):
    """Xếp các hộp thành một hàng, căn giữa theo trục cy; căn giữa trong span nếu có."""
    total = sum(b.w for b in boxes) + gap * (len(boxes) - 1)
    x = x0 if span is None else span[0] + (span[1] - span[0] - total) / 2
    for b in boxes:
        b.x, b.y = x, cy - b.h / 2
        x += b.w + gap
        d.add(b)
    return boxes


def hline(a, b, kind='nav', y=None, **kw):
    """Đường ngang giữa hai hộp cạnh nhau (a bên trái hoặc bên phải b)."""
    y = y if y is not None else (max(a.y, b.y) + min(a.bottom, b.bottom)) / 2
    if a.right <= b.x:
        return Edge(a, b, kind, points=[(a.right, y), (b.x, y)], **kw)
    return Edge(a, b, kind, points=[(a.x, y), (b.right, y)], **kw)


def vline(a, b, kind='nav', x=None, **kw):
    """Đường dọc giữa hai hộp trên/dưới nhau."""
    x = x if x is not None else (max(a.x, b.x) + min(a.right, b.right)) / 2
    if a.bottom <= b.y:
        return Edge(a, b, kind, points=[(x, a.bottom), (x, b.y)], **kw)
    return Edge(a, b, kind, points=[(x, a.y), (x, b.bottom)], **kw)


def lab(text, x, y, anchor='start'):
    return dict(label=text, label_at=(x, y, anchor))


# ----------------------------------------------------------------------------- 01. Tổng quan

def tong_quan():
    d = Diagram('01', 'Tổng quan các nhóm lớp',
                'Năm nhóm theo chức năng; mũi tên đứt giữa các khung là phụ thuộc giữa các nhóm', height=1800)
    small = dict(name_size=22)

    # Dùng chung và Tài khoản
    shared = d.add(Package('Dùng chung', 60, 210, 1040, 124, tag='dùng bởi mọi nhóm'))
    account = d.add(Package('Tài khoản', 1140, 210, 300, 124))
    rl, ig, rr, us = row(d, [mini('RateLimiter', **small), mini('IdempotencyGuard', **small),
                             mini('RequestRecord', 'entity', **small), mini('PhotoUrlSigner', **small)],
                         cy=290, span=(60, 1100), gap=40)
    d.add(hline(ig, rr))
    user = row(d, [mini('User', 'entity', **small)], cy=290, span=(1140, 1440))[0]

    # Tác nhân
    agent = d.add(Package('Tác nhân', 60, 384, 1380, 610))
    L, R = 90, 1410
    ac, asv, cb, tg, ps = row(d, [mini('AgentController', **small), mini('AgentService', **small),
                                  mini('ContextBuilder', **small), mini('ToolGateway', **small),
                                  mini('ProposalService', **small)], cy=470, x0=L, gap=52)
    d.add(hline(ac, asv))
    ip, llm, pi, cs_svc = row(d, [mini('IntentParser', 'interface', **small), mini('LlmIntentParser', **small),
                                  mini('ParsedIntent', 'value', **small), mini('ConversationService', **small)],
                              cy=586, x0=L, gap=52)
    d.add(hline(llm, ip, 'real'))
    msg, conv, state = row(d, [mini('Message', 'entity', **small), mini('Conversation', 'entity', **small),
                               mini('ConversationState', 'value', **small)], cy=700, x0=L, gap=80)
    d.add(hline(conv, msg, 'comp'), hline(conv, state, 'comp'))
    subs = row(d, [mini('CreateAlbumProposal', **small), mini('RenameProposal', **small),
                   mini('AlbumPhotosProposal', **small), mini('DeleteProposal', **small)], cy=930, span=(L, R), gap=36)
    ap = row(d, [mini('ActionProposal', abstract=True, **small)], cy=808, span=(L, R))[0]
    d.add(Tree(ap, subs, bus_y=870))
    d.add(Edge(ps, ap, 'dep', points=[(ps.cx, ps.bottom), (ps.cx, ap.cy), (ap.right, ap.cy)],
               **lab('tạo, xác nhận', ps.cx + 12, ap.cy - 12)))

    # Tìm kiếm
    search = d.add(Package('Tìm kiếm', 60, 1064, 840, 556))
    sc, ss, crit = row(d, [mini('SearchController', **small), mini('SearchService', **small),
                           mini('SearchCriteria', 'value', **small)], cy=1146, x0=L, gap=56)
    d.add(hline(sc, ss), hline(ss, crit, 'dep'))
    row(d, [mini('QueryTranslator', **small), mini('TextEncoder', **small), mini('ResultRanker', **small)],
        cy=1246, x0=L, gap=40)
    hs, rec, res = row(d, [mini('SearchHistoryService', **small), mini('SearchRecord', 'entity', **small),
                           mini('SearchResult', 'value', **small)], cy=1346, x0=L, gap=56)
    d.add(hline(hs, rec))
    vm, om, mf = row(d, [mini('VectorMatcher', **small), mini('OcrMatcher', **small), mini('MetadataFilter', **small)],
                     cy=1560, span=(60, 900), gap=40)
    sm = row(d, [mini('SearchMatcher', abstract=True, **small)], cy=1446, span=(60, 900))[0]
    d.add(Tree(sm, [vm, om, mf], bus_y=1505))

    # Thư viện
    library = d.add(Package('Thư viện', 1020, 1064, 420, 556))
    asv2 = row(d, [mini('AlbumService', **small)], cy=1146, span=(1020, 1300))[0]
    album = row(d, [mini('Album', 'entity', **small)], cy=1290, span=(1020, 1300))[0]
    photo = row(d, [mini('Photo', 'entity', **small)], cy=1530, span=(1020, 1300))[0]
    ap_link = row(d, [mini('AlbumPhoto', 'entity', **small)], cy=1410, x0=1250)[0]
    d.add(vline(asv2, album, 'dep'))
    d.add(vline(album, photo, 'assoc', ma='0..*', ma_at=(album.cx + 10, album.bottom + 24, 'start'),
                mb='0..*', mb_at=(album.cx + 10, photo.y - 10, 'start')))
    d.add(Edge(ap_link, album, 'link', points=[(ap_link.x, 1410), (album.cx, 1410)]))

    # Phụ thuộc giữa các nhóm
    d.add(Edge(agent, search, 'dep', points=[(400, agent.bottom), (400, search.y)],
               **lab('gọi SearchService, dùng SearchCriteria', 414, agent.bottom + 44)))
    d.add(Edge(agent, library, 'dep', points=[(1230, agent.bottom), (1230, library.y)],
               **lab('gọi AlbumService', 1216, agent.bottom + 44, 'end')))
    d.add(Edge(search, library, 'dep', points=[(search.right, 1460), (library.x, 1460)],
               **lab('Photo', (search.right + library.x) / 2, 1448, 'middle')))
    d.add(Note(60, 1640, ['Mọi lớp thực thể có ownerId tham chiếu User; mọi truy vấn và thay đổi đều giới hạn '
                          'trong tài khoản hiện tại.']))
    legend(d, ['gen', 'real', 'comp', 'nav', 'dep', 'link', 'assoc', 'entity', 'value', 'service'])
    return d


# ----------------------------------------------------------------------------- 02. Tìm kiếm ảnh

def tim_kiem():
    d = Diagram('02', 'Nhóm tìm kiếm ảnh',
                'SearchService điều phối các luồng tìm; chỉ lượt tìm trực tiếp được lưu thành SearchRecord',
                height=1600)
    A, B, C = 60, 560, 1150

    crit = d.add(Box('SearchCriteria', A, 220, 'value', width=430, attrs=[
        '- contentText: String [0..1]', '- ocrKeyword: String [0..1]', '- timeType: TimeType = UPLOADED',
        '- dateFrom: Date [0..1]', '- dateTo: Date [0..1]', '- provinceCode: String [0..1]'], methods=[
        '+ validate(): ValidationResult', '+ isFilterOnly(): boolean', '+ mergeWith(changes): SearchCriteria',
        '+ describe(): String']))
    svc = d.add(Box('SearchService', B, 220, width=530, attrs=[
        '- maxQueryTokens: int = 32', '- maxResults: int = 100'], methods=[
        '+ search(ownerId, criteria, origin): SearchResult', '- prepareQueryVector(contentText): Vector',
        '- selectMatchers(criteria): List<SearchMatcher>']))

    qt = d.add(Box('QueryTranslator', C, 220, width=290, methods=['+ translate(text): String']))
    te = d.add(Box('TextEncoder', C, qt.bottom + 30, width=290, methods=[
        '+ countTokens(text): int', '+ encode(text): Vector']))
    rr = d.add(Box('ResultRanker', C, te.bottom + 30, width=290, attrs=['- k: int = 60'], methods=[
        '+ rank(lists, criteria):\nSearchResult']))
    res = d.add(Box('SearchResult', C - 40, rr.bottom + 90, 'value', width=330, attrs=[
        '- status: SearchStatus', '- items: List<ScoredPhoto>', '- pendingPhotoCount: int',
        '- failedSources: List<String>']))

    hist = d.add(Box('SearchHistoryService', B, svc.bottom + 130, width=420, attrs=['- maxRecords: int = 10'], methods=[
        '+ save(ownerId, criteria, result):\nSearchRecord', '+ list(ownerId): List<SearchRecord>',
        '+ delete(ownerId, searchIds): void']))
    rec = d.add(Box('SearchRecord', A, crit.bottom + 100, 'entity', width=430, attrs=[
        '- searchId: UUID', '- ownerId: UUID', '- status: SearchStatus', '- photoIds: List<UUID> {ordered}',
        '- createdAt: DateTime'], methods=['+ toRetryCriteria(): SearchCriteria']))
    user = d.add(Box('User', A, rec.bottom + 100, 'ghost', sub='nhóm Tài khoản', width=190))
    photo = d.add(Box('Photo', A + 240, rec.bottom + 100, 'ghost', sub='nhóm Thư viện', width=190))
    time_type = d.add(Box('TimeType', A, user.bottom + 60, 'enum', values=['CAPTURED', 'UPLOADED'], width=190))
    status = d.add(Box('SearchStatus', A + 240, user.bottom + 60, 'enum',
                       values=['COMPLETE', 'PARTIAL', 'EMPTY', 'FAILED'], width=190))

    mat = d.add(Box('SearchMatcher', 620, hist.bottom + 110, abstract=True, width=430, methods=[
        '+ match(ownerId, criteria,\nqueryVector): List<ScoredPhoto> {abstract}']))
    vec = Box('VectorMatcher', 0, 0, attrs=['- minVectorScore: double = 0.20'], methods=['+ match(…)'])
    ocr = Box('OcrMatcher', 0, 0, methods=['+ match(…)'], width=210)
    meta = Box('MetadataFilter', 0, 0, methods=['+ match(…)'], width=230)
    row(d, [vec, ocr, meta], cy=mat.bottom + 120 + vec.h / 2, x0=545, gap=44)
    for b in (ocr, meta):
        b.y = vec.y
    d.add(Tree(mat, [vec, ocr, meta], bus_y=mat.bottom + 60))

    # SearchService → các lớp hỗ trợ: một đường ra, tách nhánh trên trục x = bus.
    bus, y0 = (svc.right + C) / 2, qt.y + 28
    d.add(Edge(svc, qt, 'nav', points=[(svc.right, y0), (qt.x, y0)]))
    for helper in (te, rr):
        d.add(Edge(svc, helper, 'nav', points=[(svc.right, y0), (bus, y0), (bus, helper.y + 28), (helper.x, helper.y + 28)]))
    d.add(vline(rr, res, 'dep', x=rr.cx, **lab('tạo', rr.cx + 12, rr.bottom + 52)))

    d.add(hline(svc, crit, 'dep', y=svc.y + 28, **lab('dùng', (svc.x + crit.right) / 2, svc.y + 16, 'middle')))
    d.add(vline(svc, hist, x=hist.cx, **lab('chỉ khi tìm trực tiếp', hist.cx + 12, svc.bottom + 72)))
    y_hr = rec.y + 40
    d.add(hline(hist, rec, y=y_hr, **lab('lưu', (hist.x + rec.right) / 2, y_hr - 12, 'middle'),
                mb='0..*', mb_at=(rec.right + 8, y_hr + 26, 'start')))
    d.add(vline(rec, crit, 'comp', x=rec.cx, mb='1', mb_at=(rec.cx + 12, crit.bottom + 26, 'start')))
    d.add(vline(user, rec, 'assoc', x=user.cx, ma='1', ma_at=(user.cx + 10, user.y - 10, 'start'),
                mb='0..10', mb_at=(user.cx + 10, rec.bottom + 26, 'start')))
    d.add(vline(rec, photo, x=photo.cx, mb='0..*', mb_at=(photo.cx + 10, photo.y - 10, 'start')))

    x_m, y_turn = svc.right - 40, mat.y - 48
    d.add(Edge(svc, mat, 'nav', points=[(x_m, svc.bottom), (x_m, y_turn), (mat.cx, y_turn), (mat.cx, mat.y)],
               **lab('matchers', x_m - 12, y_turn - 12, 'end'),
               mb='1..*', mb_at=(mat.cx + 10, mat.y - 10, 'start')))
    legend(d, ['gen', 'nav', 'dep', 'comp', 'assoc', 'entity', 'value', 'service', 'ghost'])
    return d


# ----------------------------------------------------------------------------- 03. Tác nhân và hội thoại

def tac_nhan():
    d = Diagram('03', 'Nhóm tác nhân và hội thoại',
                'AgentService điều phối một lượt; mô hình ngôn ngữ chỉ trả ý định, trạng thái do mã nguồn cập nhật',
                height=1840)
    L, M, R = 60, 520, 1110

    cb = d.add(Box('ContextBuilder', L, 220, width=410, attrs=[
        '- maxContextTokens: int = 4000', '- maxRecentMessages: int = 10'], methods=[
        '+ build(state, text, recentMessages):\nAgentContext']))
    agent = d.add(Box('AgentService', M, 220, width=535, attrs=['- conversationRepository'], methods=[
        '+ handleMessage(ownerId, conversationId,\ntext, requestId): AgentReply',
        '- resolveReferences(intent, conversation):\nParsedIntent',
        '- dispatch(state, ownerId, requestId): AgentReply']))
    tg = d.add(Box('ToolGateway', R, 220, width=330, attrs=['- allowedTools: Set<String>'], methods=[
        '+ invoke(tool, ownerId, args):\nToolResult']))
    sg = d.add(Box('SearchService', R, tg.bottom + 70, 'ghost', sub='nhóm Tìm kiếm', width=220))
    ag = d.add(Box('AlbumService', 1440 - 220, sg.bottom + 30, 'ghost', sub='nhóm Thư viện', width=220))

    ip = d.add(Box('IntentParser', L, 540, 'interface', width=350, methods=['+ parse(context): ParsedIntent']))
    llm = d.add(Box('LlmIntentParser', L, ip.bottom + 80, sub='mô hình chọn ở mục 3.1', width=270))
    pi = d.add(Box('ParsedIntent', L, llm.bottom + 90, 'value', width=390, attrs=[
        '- taskType: TaskType', '- criteriaChanges: CriteriaChanges', '- references: List<Reference>',
        '- missingInfo: List<MissingField>', '- outOfScope: boolean']))

    prop = d.add(Box('ProposalService', M, agent.bottom + 80, 'ghost', sub='chi tiết ở sơ đồ 04', width=280))
    conv = d.add(Box('Conversation', M, prop.bottom + 90, 'entity', width=500, attrs=[
        '- conversationId: UUID', '- ownerId: UUID', '- title: String [0..1]',
        '- latestPhotoIds: List<UUID> {ordered}', '- createdAt: DateTime', '- updatedAt: DateTime'], methods=[
        '+ belongsTo(userId): boolean', '+ appendTurn(userMessage, reply, newState,\nphotoIds, requestId): void',
        '+ loadMessages(page): List<Message>']))
    msg = d.add(Box('Message', R, conv.y, 'entity', width=300, attrs=[
        '- messageId: UUID', '- conversationId: UUID', '- role: MessageRole', '- kind: MessageKind',
        '- content: String', '- requestId: UUID', '- proposalId: UUID [0..1]', '- createdAt: DateTime'],
        methods=['+ toContextLine(): String']))
    state = d.add(Box('ConversationState', M + 20, conv.bottom + 100, 'value', width=440, attrs=[
        '- currentTask: TaskType = NONE', '- selectedPhotoIds: List<UUID>', '- selectedAlbumId: UUID [0..1]',
        '- focusPhotoIds: List<UUID> {ordered}', '- missingInfo: List<MissingField>',
        '- pendingProposalId: UUID [0..1]', '- clarificationCount: int {0..2}'], methods=[
        '+ empty(): ConversationState {static}', '+ applyIntent(intent): ConversationState',
        '+ needsClarification(): boolean', '+ clarificationQuestion(): String', '+ toContext(): String']))
    crit = d.add(Box('SearchCriteria', R, state.y + 120, 'ghost', sub='nhóm Tìm kiếm', width=240))
    conv_svc = d.add(Box('ConversationService', L, pi.bottom + 120, width=390, methods=[
        '+ list(ownerId): List<Conversation>', '+ open(ownerId,\nconversationId): Conversation',
        '+ delete(ownerId,\nconversationIds): void']))

    # AgentService và các cộng tác
    d.add(hline(agent, cb, y=agent.y + 28))
    d.add(hline(agent, tg, y=agent.y + 28))
    y_ip = agent.bottom - 30
    d.add(Edge(agent, ip, 'nav', points=[(agent.x, y_ip), (ip.cx, y_ip), (ip.cx, ip.y)]))
    d.add(vline(agent, prop, x=prop.cx, **lab('tác vụ thay đổi dữ liệu', prop.cx + 12, agent.bottom + 46)))
    d.add(vline(agent, conv, 'dep', x=990, **lab('nạp, lưu', 1002, agent.bottom + 100)))
    d.add(vline(llm, ip, 'real', x=llm.cx))
    d.add(vline(ip, pi, 'dep', x=ip.x + 320, **lab('tạo', ip.x + 332, ip.bottom + 52)))
    d.add(vline(tg, sg, 'dep', x=sg.cx, **lab('gọi', sg.cx + 12, tg.bottom + 44)))
    d.add(vline(tg, ag, 'dep', x=1400))

    # Dữ liệu hội thoại
    y_cm = msg.y + 120
    d.add(hline(conv, msg, 'comp', y=y_cm, mb='1..*', mb_at=(msg.x - 10, y_cm - 12, 'end')))
    d.add(vline(conv, state, 'comp', x=state.x + 200, mb='1', mb_at=(state.x + 212, state.y - 10, 'start')))
    d.add(hline(state, crit, y=crit.cy, **lab('criteria', state.right + 14, crit.cy - 12),
                mb='0..1', mb_at=(crit.x - 10, crit.cy + 26, 'end')))
    x_c, y_c = (pi.right + M) / 2, conv.bottom - 40
    d.add(Edge(conv_svc, conv, 'dep', points=[(conv_svc.right, conv_svc.y + 40), (x_c, conv_svc.y + 40), (x_c, y_c),
                                              (conv.x, y_c)], **lab('xem, mở, xóa', x_c + 10, conv.bottom + 40)))
    legend(d, ['real', 'nav', 'dep', 'comp', 'entity', 'value', 'service', 'ghost'])
    return d


# ----------------------------------------------------------------------------- 04. Album và xác nhận

def album():
    d = Diagram('04', 'Nhóm album và xác nhận thao tác',
                'Thay đổi qua tác nhân đi qua đề xuất có phiên bản; album và ảnh được ghi trong một giao dịch',
                height=1930)
    L, M, R = 60, 558, 1061          # ba cột, khe 48

    ps = d.add(Box('ProposalService', L, 220, width=450, attrs=['- proposalRepository'], methods=[
        '+ createAlbumProposal(conversation, name,\nphotoIds): CreateAlbumProposal',
        '+ editProposal(proposalId, changes):\nActionProposal',
        '+ confirm(ownerId, proposalId, version,\nrequestId): ExecutionResult',
        '+ cancel(proposalId): void', '+ getResult(requestId): ExecutionResult']))
    ig = d.add(Box('IdempotencyGuard', M + 100, 240, width=240, compact=True, stereo=''))
    rr = d.add(Box('RequestRecord', R, 220, 'entity', width=379, attrs=[
        '- requestId: UUID', '- ownerId: UUID', '- operation: OperationType', '- status: RequestStatus',
        '- resultRef: String [0..1]', '- completedItems: List<UUID>', '- skippedItems: List<UUID>',
        '- createdAt: DateTime', '- updatedAt: DateTime'], methods=[
        '+ markSucceeded(resultRef): void', '+ markPartial(done, skipped): void', '+ markFailed(reason): void']))
    asv = d.add(Box('AlbumService', M, ig.bottom + 90, width=455, attrs=[
        '- albumRepository', '- photoRepository'], methods=[
        '+ validateName(ownerId,\nname): NameCheck', '+ filterAvailablePhotos(ownerId,\nphotoIds): PhotoCheck',
        '+ createAlbum(ownerId, name,\nrequestId): Album',
        '+ createAlbumWithPhotos(ownerId, name,\nphotoIds, requestId): ExecutionResult',
        '+ addPhotos(ownerId, albumId, photoIds,\nrequestId): ExecutionResult']))

    conv = d.add(Box('Conversation', L, ps.bottom + 70, 'ghost', sub='nhóm Tác nhân', width=230))
    ap = d.add(Box('ActionProposal', L, conv.bottom + 80, abstract=True, width=440, attrs=[
        '# proposalId: UUID', '# conversationId: UUID', '# ownerId: UUID', '# version: int',
        '# status: ProposalStatus', '# createdAt: DateTime', '# expiresAt: DateTime'], methods=[
        '+ describeChanges(): String {abstract}', '+ isConfirmable(version, now): boolean', '+ cancel(): void',
        '+ supersede(): void']))
    cap = d.add(Box('CreateAlbumProposal', L, ap.bottom + 90, width=450, attrs=[
        '- albumName: String', '- photoIds: List<UUID> {ordered, ≤ 100}', '- basedOnPartialSearch: boolean'],
        methods=['+ rename(newName): void', '+ addPhotos(photoIds): void', '+ removePhotos(photoIds): void',
                 '+ isEmpty(): boolean', '+ describeChanges(): String']))

    album_box = d.add(Box('Album', M, asv.bottom + 110, 'entity', width=390, attrs=[
        '- albumId: UUID', '- ownerId: UUID', '- name: String', '- normalizedName: String {unique}',
        '- createdAt: DateTime', '- updatedAt: DateTime'], methods=[
        '+ belongsTo(userId): boolean', '+ addPhotos(photoIds): AddResult', '+ removePhotos(photoIds): void',
        '+ rename(newName): void']))
    photo = d.add(Box('Photo', 1440 - 418, max(rr.bottom, asv.bottom) + 60, 'entity', width=418, attrs=[
        '- photoId: UUID', '- ownerId: UUID', '- name: String', '- fileSize: long', '- storageKey: String {unique}',
        '- uploadedAt: DateTime', '- takenAt: DateTime [0..1]', '- location: GeoPoint [0..1]',
        '- metadataStatus: ProcessingStatus', '- embeddingStatus: ProcessingStatus',
        '- ocrStatus: ProcessingStatus', '- isFavorite: boolean = false'], methods=[
        '+ belongsTo(userId): boolean', '+ isSearchableBy(mode): boolean', '+ rename(newName): void']))
    x_link = album_box.right + 18     # lệch về phía Album để không đè nhãn bản số phía Photo
    link = d.add(Box('AlbumPhoto', x_link - 125, max(album_box.bottom, photo.bottom) + 90, 'entity', width=250,
                     attrs=['- albumId: UUID', '- photoId: UUID', '- addedAt: DateTime']))
    status = d.add(Box('ProposalStatus', 1440 - 220, link.y, 'enum', width=220, values=[
        'PENDING', 'CANCELLED', 'SUPERSEDED', 'EXECUTING', 'EXECUTED', 'PARTIAL', 'FAILED']))

    # Quan hệ
    d.add(hline(ps, ig, y=ig.cy, **lab('mã yêu cầu', (ps.right + ig.x) / 2, ig.cy - 12, 'middle')))
    d.add(hline(ig, rr, y=ig.cy, **lab('đọc, ghi', (ig.right + rr.x) / 2, ig.cy - 12, 'middle')))
    d.add(vline(asv, ig, x=ig.cx))
    d.add(hline(ps, asv, y=asv.y + 120))
    d.add(vline(ps, ap, 'dep', x=ps.x + 340, **lab('tạo, sửa, xác nhận', ps.x + 328, ps.bottom + 46, 'end')))
    d.add(vline(conv, ap, 'assoc', x=conv.cx, ma='1', ma_at=(conv.cx + 10, conv.bottom + 24, 'start'),
                mb='0..*', mb_at=(conv.cx + 10, ap.y - 10, 'start')))
    d.add(vline(cap, ap, 'gen', x=ap.cx))
    d.add(vline(asv, album_box, 'dep', x=album_box.cx, **lab('tạo, cập nhật', album_box.cx + 12, asv.bottom + 60)))
    y_ap = album_box.y + 200
    d.add(Edge(album_box, photo, 'assoc', points=[(album_box.right, y_ap), (photo.x, y_ap)],
               ma='0..*', ma_at=(album_box.right + 6, y_ap - 12, 'start'),
               mb='0..*', mb_at=(photo.x - 6, y_ap + 26, 'end')))
    d.add(Edge(link, album_box, 'link', points=[(x_link, link.y), (x_link, y_ap)]))
    d.add(Note(L, cap.bottom + 40, [
        'RenameProposal, AlbumPhotosProposal và',
        'DeleteProposal (U022–U024) cũng kế thừa',
        'ActionProposal; xem sơ đồ 01.']))
    legend(d, ['gen', 'nav', 'dep', 'assoc', 'link', 'entity', 'value', 'service', 'ghost'])
    return d


# ----------------------------------------------------------------------------- 05–07. Sơ đồ tuần tự
# Số trong vòng tròn là số bước ở mục 3.2.5, 3.2.6, 3.2.7 của báo cáo.

SEQ_LEGEND = ['call', 'ret', 'act', 'step', 'entity', 'value', 'ghost']


def tuan_tu_tim_anh():
    d = Diagram('05', 'Tuần tự: tìm ảnh',
                'Tìm trực tiếp (U016); khi gọi từ tác nhân, SearchService chạy cùng các bước 3–5 với origin = AGENT')
    s = Sequence(d, [('app', 'Ứng dụng Android', 'ghost'), ('ctl', 'SearchController', 'service'),
                     ('rl', 'RateLimiter', 'service'), ('ig', 'IdempotencyGuard', 'service'),
                     ('svc', 'SearchService', 'service'), ('qt', 'QueryTranslator', 'service'),
                     ('te', 'TextEncoder', 'service'), ('mat', 'SearchMatcher', 'service'),
                     ('rr', 'ResultRanker', 'service'), ('hist', 'SearchHistoryService', 'service')])
    s.msg('app', 'ctl', 'search(criteria, requestId)'); s.act('ctl')
    s.msg('ctl', 'rl', 'check(ownerId)', step=1)
    s.msg('rl', 'ctl', 'cho phép', 'ret')
    f = s.frame('break', 'vượt giới hạn', ['app', 'ctl'], pad=60)
    s.msg('ctl', 'app', 'HTTP 429, thời gian chờ', 'ret'); s.close(f)
    s.msg('ctl', 'ig', 'begin(requestId)')
    s.msg('ig', 'ctl', 'mã mới', 'ret')
    f = s.frame('break', 'mã đã có kết quả', ['app', 'ctl'], pad=60)
    s.msg('ctl', 'app', 'trạng thái hoặc kết quả đã có', 'ret'); s.close(f)
    s.msg('ctl', 'ctl', 'criteria.validate()', step=2)
    s.msg('ctl', 'svc', 'search(ownerId, criteria, DIRECT)'); s.act('svc')
    f = s.frame('opt', 'có mô tả nội dung', ['svc', 'te'])
    s.msg('svc', 'qt', 'translate(contentText)', step=3)
    s.msg('qt', 'svc', 'mô tả tiếng Anh', 'ret')
    s.msg('svc', 'te', 'countTokens(text)')
    s.msg('te', 'svc', '≤ 32 token', 'ret')
    s.msg('svc', 'te', 'encode(text)')
    s.msg('te', 'svc', 'vector 1.024 chiều', 'ret'); s.close(f)
    f = s.frame('loop', 'mỗi luồng cần chạy', ['svc', 'mat'])
    s.msg('svc', 'mat', 'match(ownerId, criteria, vector)', step=4)
    s.msg('mat', 'svc', 'điểm theo photoId', 'ret'); s.close(f)
    s.msg('svc', 'rr', 'rank(lists, criteria)', step=5)
    s.msg('rr', 'svc', 'SearchResult', 'ret')
    f = s.frame('opt', 'origin = DIRECT', ['svc', 'hist'], pad=96)
    s.msg('svc', 'hist', 'save(ownerId, criteria, result)', step=6)
    s.msg('hist', 'svc', 'SearchRecord', 'ret'); s.close(f)
    s.msg('svc', 'ctl', 'SearchResult', 'ret'); s.end('svc')
    s.msg('ctl', 'ctl', 'PhotoUrlSigner.sign(…) cho ảnh thu nhỏ', step=7)
    s.msg('ctl', 'ig', 'complete(requestId, result)')
    s.msg('ctl', 'app', 'kết quả, URL ảnh, trạng thái', 'ret'); s.end('ctl')
    s.finish()
    legend(d, SEQ_LEGEND)
    return d


def tuan_tu_hoi_thoai():
    d = Diagram('06', 'Tuần tự: xử lý hội thoại và hỏi lại',
                'Một lượt của U017, U019; mô hình ngôn ngữ chỉ trả ý định, ConversationState do mã nguồn cập nhật')
    s = Sequence(d, [('app', 'Ứng dụng Android', 'ghost'), ('ctl', 'AgentController', 'service'),
                     ('ag', 'AgentService', 'service'), ('conv', 'Conversation', 'entity'),
                     ('cb', 'ContextBuilder', 'service'), ('ip', 'IntentParser', 'interface'),
                     ('st', 'ConversationState', 'value'), ('tg', 'ToolGateway', 'service'),
                     ('ss', 'SearchService', 'ghost')])
    s.msg('app', 'ctl', 'sendMessage(conversationId, text, requestId)'); s.act('ctl')
    s.msg('ctl', 'ctl', 'RateLimiter, IdempotencyGuard', step=1)
    s.msg('ctl', 'ag', 'handleMessage(ownerId, conversationId, text, requestId)'); s.act('ag')
    s.msg('ag', 'conv', 'nạp và belongsTo(ownerId)', step=2)
    s.msg('conv', 'ag', 'Conversation, state', 'ret')
    f = s.frame('break', 'không tải được trạng thái', ['ctl', 'ag'], pad=70)
    s.msg('ag', 'ctl', 'báo lỗi, giữ câu mới', 'ret'); s.close(f)
    s.msg('ag', 'cb', 'build(state, text, recentMessages)', step=3)
    s.msg('cb', 'ag', 'AgentContext ≤ 4.000 token', 'ret')
    s.msg('ag', 'ip', 'parse(context)', step=4)
    s.msg('ip', 'ag', 'ParsedIntent', 'ret')
    s.msg('ag', 'ag', 'resolveReferences(intent, conversation)')
    s.msg('ag', 'st', 'applyIntent(intent)', step=5)
    s.msg('st', 'ag', 'trạng thái mới', 'ret')
    f = s.frame('alt', 'thiếu thông tin hoặc tham chiếu chưa rõ', ['ag', 'ss'], pad=100)
    s.msg('ag', 'st', 'clarificationQuestion()', step=6)
    s.msg('st', 'ag', 'câu hỏi lại, giữ điều kiện đã có', 'ret')
    s.branch(f, 'ngoài phạm vi hỗ trợ')
    s.msg('ag', 'ag', 'soạn thông báo giới hạn', step=7)
    s.branch(f, 'đủ thông tin, tác vụ chỉ đọc')
    s.msg('ag', 'tg', 'invoke(search, ownerId, args)')
    s.msg('tg', 'ss', 'search(ownerId, criteria, AGENT)')
    s.msg('ss', 'tg', 'SearchResult (Hình 3.7)', 'ret')
    s.msg('tg', 'ag', 'ToolResult', 'ret')
    s.branch(f, 'tác vụ thay đổi dữ liệu')
    s.msg('ag', 'ag', 'lập đề xuất qua ProposalService (Hình 3.9)')
    s.close(f)
    s.msg('ag', 'conv', 'appendTurn(userMessage, reply, newState, photoIds, requestId)', step=8)
    s.msg('ag', 'ctl', 'AgentReply', 'ret'); s.end('ag')
    s.msg('ctl', 'app', 'câu hỏi lại, kết quả, đề xuất hoặc thông báo', 'ret'); s.end('ctl')
    s.finish()
    legend(d, SEQ_LEGEND)
    return d


def tuan_tu_tao_album():
    d = Diagram('07', 'Tuần tự: tạo album sau xác nhận',
                'U018; xác nhận gắn với mã đề xuất và phiên bản, album và ảnh được ghi trong một giao dịch')
    s = Sequence(d, [('app', 'Ứng dụng Android', 'ghost'), ('ctl', 'AgentController', 'service'),
                     ('ag', 'AgentService', 'service'), ('ps', 'ProposalService', 'service'),
                     ('cap', 'CreateAlbumProposal', 'service'), ('ig', 'IdempotencyGuard', 'service'),
                     ('as', 'AlbumService', 'service'), ('conv', 'Conversation', 'entity')], row=40)
    s.ref('Xử lý hội thoại và tìm ảnh: Hình 3.7, 3.8', ['app', 'conv'], pad=40)
    f = s.frame('opt', 'kết quả tìm chưa đầy đủ', ['app', 'ag'], pad=60)
    s.msg('ag', 'app', 'nêu phạm vi đã tìm, hỏi có tiếp tục', 'ret', step=1)
    s.msg('app', 'ag', 'đồng ý tiếp tục'); s.close(f)
    s.act('ag')
    s.msg('ag', 'ps', 'createAlbumProposal(conversation, name, photoIds)', step=2); s.act('ps')
    s.msg('ps', 'cap', 'tạo, version = 1, đề xuất cũ hết hiệu lực')
    s.msg('ps', 'ag', 'CreateAlbumProposal', 'ret'); s.end('ps')
    s.msg('ag', 'app', 'tên album dự kiến, danh sách ảnh', 'ret'); s.end('ag')
    f = s.frame('loop', 'người dùng sửa đề xuất', ['app', 'cap'], pad=60)
    s.msg('app', 'ctl', 'sửa tên, thêm hoặc bỏ ảnh', step=3)
    s.msg('ctl', 'ps', 'editProposal(proposalId, changes)')
    s.msg('ps', 'cap', 'rename() / addPhotos() / removePhotos()')
    s.msg('cap', 'ps', 'version + 1, đặt lại thời hạn', 'ret')
    s.msg('ps', 'ctl', 'đề xuất mới', 'ret')
    s.msg('ctl', 'app', 'hiển thị phiên bản mới', 'ret'); s.close(f)
    s.msg('app', 'ctl', 'confirm(proposalId, version, requestId)', step=4); s.act('ctl')
    s.msg('ctl', 'ps', 'confirm(ownerId, proposalId, version, requestId)'); s.act('ps')
    s.msg('ps', 'ig', 'begin(requestId)')
    f = s.frame('break', 'mã đã có kết quả', ['ctl', 'ig'], pad=70)
    s.msg('ps', 'ctl', 'kết quả cũ, không tạo album thứ hai', 'ret', step=7); s.close(f)
    s.msg('ps', 'cap', 'isConfirmable(version, now)')
    s.msg('ps', 'as', 'validateName(ownerId, name)', step=5)
    s.msg('ps', 'as', 'filterAvailablePhotos(ownerId, photoIds)')
    s.msg('as', 'ps', 'tên hợp lệ, ảnh còn khả dụng', 'ret')
    f = s.frame('break', 'nội dung phải thay đổi', ['ctl', 'cap'], pad=70)
    s.msg('ps', 'cap', 'cập nhật đề xuất, version + 1')
    s.msg('ps', 'ctl', 'cần xác nhận lại', 'ret'); s.close(f)
    s.msg('ps', 'as', 'createAlbumWithPhotos(ownerId, name, photoIds, requestId)', step=6); s.act('as')
    s.msg('as', 'as', 'một giao dịch: tạo album, thêm ảnh')
    s.msg('as', 'ig', 'complete(requestId, result)')
    s.msg('as', 'ps', 'ExecutionResult (thành công hoặc một phần)', 'ret'); s.end('as')
    s.msg('ps', 'ctl', 'ExecutionResult', 'ret'); s.end('ps')
    s.msg('ctl', 'conv', 'appendTurn(…, requestId): lưu kết quả', step=8)
    s.msg('ctl', 'app', 'số ảnh đã thêm, mở album', 'ret'); s.end('ctl')
    s.finish()
    legend(d, SEQ_LEGEND)
    return d


DIAGRAMS = {
    '03-so-do-lop-tong-quan': tong_quan,
    '03-so-do-lop-tim-kiem': tim_kiem,
    '03-so-do-lop-hoi-thoai': tac_nhan,
    '03-so-do-lop-album-xac-nhan': album,
    '03-tuan-tu-tim-anh': tuan_tu_tim_anh,
    '03-tuan-tu-hoi-thoai': tuan_tu_hoi_thoai,
    '03-tuan-tu-tao-album': tuan_tu_tao_album,
}


from diagrams_template2_completion import tai_khoan
DIAGRAMS["03-so-do-lop-tai-khoan"] = tai_khoan
from diagrams_template2_completion import thu_vien
DIAGRAMS["03-so-do-lop-thu-vien"] = thu_vien
