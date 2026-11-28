"""Sơ đồ bổ sung tài khoản, thư viện và tổng quan cho Template2.

Các hình chỉ liệt kê thành viên chính; đặc tả đầy đủ nằm trong báo cáo §3.3.
"""
from textwrap import wrap
from diagram_kit import Box, Diagram, Edge, Note, Package


def horizontal(a, b, kind='nav'):
    y = max(a.y, b.y) + 65
    return Edge(a, b, kind, points=[(a.right, y), (b.x, y)])


def vertical(a, b, kind='dep'):
    x = a.cx
    return Edge(a, b, kind, points=[(x, a.bottom), (x, b.y)])


def finish(d, boxes, note):
    bottom = max(b.bottom for b in boxes)
    d.add(Note(60, bottom + 55, wrap(note, width=110)))
    d.height = max(d.height, bottom + 220)
    d.add(('legend', 60, d.height - 100, d.width - 120,
           ['nav', 'dep', 'real', 'entity', 'value', 'service', 'ghost']))
    return d


def tong_quan_day_du():
    d = Diagram('01', 'Tổng quan các nhóm lớp',
                'Năm nhóm nghiệp vụ; Android giữ trạng thái giao diện và chỉ gọi API có xác thực', height=1980)
    all_boxes = []

    def group(name, x, y, width, names, columns=2):
        rows = (len(names) + columns - 1) // columns
        package = d.add(Package(name, x, y, width, 100 + rows * 64))
        cell = (width - 40) / columns
        for i, label in enumerate(names):
            box = Box(label, 0, y + 78 + (i // columns) * 64,
                      compact=True, name_size=20, stereo='')
            box.x = x + 20 + (i % columns) * cell + (cell - box.w) / 2
            d.add(box)
            all_boxes.append(box)
        return package

    group('Dùng chung', 60, 210, 1380,
          ['RateLimiter', 'IdempotencyGuard', 'RequestRecord', 'PhotoUrlSigner', 'ExecutionResult', 'OperationItemResult',
           'LlmGateway', 'ModelServiceClient'], 4)
    account = group('Tài khoản', 60, 490, 650,
                    ['User', 'AuthService', 'AuthGateway', 'BackendAuthAdapter', 'UserService', 'AndroidSessionManager'])
    library = group('Thư viện và xử lý ảnh', 790, 490, 650,
                    ['Photo', 'PhotoService', 'Album', 'AlbumService', 'AlbumPhoto', 'UploadService',
                     'StorageQuotaService', 'ImageJob', 'ImageProcessingWorker', 'StorageGateway', 'ImageEncoder',
                     'ImageJobMaintenance'])
    search = group('Tìm kiếm', 60, 930, 650,
                   ['SearchController', 'SearchService', 'SearchCriteria', 'SearchMatcher', 'VectorMatcher', 'OcrMatcher',
                    'MetadataFilter', 'QueryTranslator', 'TextEncoder', 'ResultRanker', 'SearchRecord', 'SearchHistoryService'])
    agent = group('Tác nhân và hội thoại', 790, 1010, 650,
                  ['AgentController', 'AgentService', 'Conversation', 'Message', 'ConversationState', 'ConversationService',
                   'IntentParser', 'LlmIntentParser', 'ContextBuilder', 'ToolGateway', 'ProposalService', 'ActionProposal',
                   'CreateAlbumProposal', 'CreateEmptyAlbumProposal', 'RenameProposal', 'AlbumPhotosProposal', 'DeleteProposal', 'ParsedIntent'])
    d.add(Edge(agent, search, 'dep', points=[(agent.x, 1270), (search.right, 1270)]))
    d.add(Edge(agent, library, 'dep', points=[(1090, agent.y), (1090, library.bottom)]))
    return finish(d, all_boxes, 'Agent gọi service Tìm kiếm và Thư viện. Mọi truy cập phải truy được chủ sở hữu; không phải lớp con nào cũng có ownerId riêng.')


def tai_khoan():
    d = Diagram('08', 'Tài khoản và hồ sơ',
                'U001–U005; Backend quản lý xác thực, thư viện xác minh Google, hồ sơ ứng dụng chỉ có một chủ sở hữu', height=1520)
    auth = d.add(Box('AuthService', 60, 220, width=650, attrs=[
        '- authGateway: AuthGateway', '- userRepository', '- quotaService'], methods=[
        '+ register(input): VerificationChallenge', '+ verifyRegistration(id, code): AuthResult',
        '+ loginEmail(email, password): AuthResult', '+ loginGoogle(proof): AuthResult',
        '+ linkIdentity(linkChallengeId,\npassword): AuthResult',
        '+ requestPasswordReset(email)', '+ resetPassword(id, code, password): AuthResult',
        '+ changePassword(ownerId, sessionId,\ncurrent, password)',
        '+ setInitialPassword(ownerId, sessionId,\nid, code, password)',
        '+ refreshSession(refreshToken): AuthResult', '+ logout(session): void']))
    gateway = d.add(Box('AuthGateway', 790, 220, 'interface', width=650, methods=[
        '+ verifySession(token): AuthPrincipal', '+ beginChallenge(email, purpose,\nrequestId)',
        '+ verifyChallenge(id, code): VerifiedChallenge', '+ signInEmail(): AuthResult',
        '+ verifyGoogle(): AuthResult', '+ linkIdentity(): AuthResult',
        '+ setPassword(): AuthResult', '+ revokeSession(): AuthResult',
        '+ rotateRefreshToken(refreshToken):\nSessionTokens']))
    y = max(auth.bottom, gateway.bottom) + 120
    user_service = d.add(Box('UserService', 60, y, width=650, attrs=[
        '- userRepository', '- storageGateway', '- authService: AuthService'], methods=[
        '+ getProfile(ownerId): UserProfile', '+ updateDisplayName(ownerId, name): UserProfile',
        '+ updateAvatar(ownerId, file, requestId): UserProfile']))
    user = d.add(Box('User', 790, y, 'entity', width=650, attrs=[
        '- userId: UUID', '- email: String {unique}',
        '- displayName: String', '- avatarKey: String [0..1]', '- planId: UUID', '- usedBytes: long'], methods=[
        '+ updateProfile(displayName, avatarKey): void', '+ belongsTo(principalUserId): boolean']))
    d.add(horizontal(auth, gateway), horizontal(user_service, user),
          Edge(user_service, auth, 'dep', points=[(auth.cx, user_service.y), (auth.cx, auth.bottom)]))
    return finish(d, [auth, gateway, user_service, user],
                  'BackendAuthAdapter hiện thực AuthGateway; Google được xác minh bằng thư viện. AndroidSessionManager xóa phiên, cache cá nhân và ngắt SSE kể cả khi mất mạng.')


def thu_vien():
    d = Diagram('09', 'Thư viện và xử lý ảnh',
                'U006–U015; quota theo byte, tiến độ từng tệp, worker chỉ xử lý dữ liệu tìm kiếm', height=1900)
    upload = d.add(Box('UploadService', 60, 220, width=650, attrs=[
        '- storageGateway', '- photoRepository, jobRepository', '- quotaService, idempotencyGuard'], methods=[
        '+ validateFiles(ownerId, files): UploadPlan', '+ upload(ownerId, requestId, items): UploadResult',
        '+ retryFailed(ownerId, requestId, itemIds)', '+ getResult(ownerId, requestId): UploadResult']))
    quota = d.add(Box('StorageQuotaService', 790, 220, width=650, attrs=[
        '- quotaRepository', '- planRepository'], methods=[
        '+ getUsage(ownerId): StorageUsage', '+ reserve(ownerId, itemId, bytes): Reservation',
        '+ commitReservation(ownerId, itemId, photoId)', '+ releaseReservation(ownerId, itemId)',
        '+ releaseDeletedPhoto(ownerId, photoId)']))
    y = max(upload.bottom, quota.bottom) + 100
    photo = d.add(Box('PhotoService', 60, y, width=650, attrs=[
        '- photoRepository, albumRepository', '- jobRepository', '- storageGateway, quotaService', '- idempotencyGuard'], methods=[
        '+ list(ownerId, filter, page): PhotoPage', '+ getDetail(ownerId, photoId): PhotoDetail',
        '+ listMemories(ownerId, localDate, page)', '+ setFavorite(ownerId, photoId, value, requestId)',
        '+ rename(ownerId, photoId, name, requestId)', '+ delete(ownerId, photoIds, requestId): ExecutionResult',
        '+ resumeIncomplete(ownerId, requestId): ExecutionResult', '+ regenerateThumbnail(ownerId, photoId)']))
    worker = d.add(Box('ImageProcessingWorker', 790, y, width=650, attrs=[
        '- jobRepository, photoRepository', '- storageGateway', '- metadataReader, ocrEngine',
        '- imageEncoder: ImageEncoder'], methods=[
        '+ processNext(): JobResult', '+ recoverExpiredLeases(): int']))
    z = max(photo.bottom, worker.bottom) + 100
    image = d.add(Box('Photo', 60, z, 'entity', width=650, attrs=[
        '- photoId: UUID', '- ownerId: UUID', '- storageKey: String', '- sizeBytes: long',
        '- lifecycle: PhotoLifecycle', '- deletionRequestId: UUID [0..1]',
        '- metadataStatus, ocrStatus, embeddingStatus', '- ocrText, ocrNormalized, embedding',
        '- modelName, modelVersion'], methods=[
        '+ belongsTo(userId): boolean', '+ isSearchableBy(mode): boolean', '+ rename(newName): void']))
    job = d.add(Box('ImageJob', 790, z, 'entity', width=650, attrs=[
        '- jobId, photoId: UUID', '- jobType: ProcessingType', '- status: ProcessingStatus',
        '- attemptCount: int {≤ 3}', '- nextAttemptAt: DateTime [0..1]',
        '- leaseToken: UUID [0..1]', '- leaseUntil, heartbeatAt: DateTime [0..1]',
        '- errorCode, lastError: String [0..1]', '- retryable: boolean'], methods=[
        '+ claim(): UUID [0..1]', '+ heartbeat(leaseToken): boolean',
        '+ complete(leaseToken, result): boolean', '+ fail(leaseToken, error): boolean']))
    d.add(horizontal(upload, quota), vertical(photo, image), vertical(worker, job))
    d.add(Edge(upload, job, 'dep', points=[(upload.right, upload.bottom - 30), (750, upload.bottom - 30),
                                          (750, job.y - 40), (job.cx, job.y - 40), (job.cx, job.y)]))
    return finish(d, [upload, quota, photo, worker, image, job],
                  'Tối đa 3 lần chạy, gồm lần đầu; lỗi tạm chờ 5/15 giây. Thiếu VRAM không tự thử lại. ImageEncoder gọi ModelServiceClient; Worker không nạp PE-Core.')


def tich_hop_mo_hinh():
    d = Diagram('10', 'Gọi LLM và dịch vụ mô hình',
                'Các lớp client nằm trong Backend/Worker; Android chỉ gọi API nghiệp vụ', height=1500)
    translator = d.add(Box('QueryTranslator', 60, 220, width=400, attrs=[
        '- llmGateway: LlmGateway'], methods=['+ translate(text): String']))
    parser = d.add(Box('LlmIntentParser', 60, translator.bottom + 80, width=400, attrs=[
        '- llmGateway: LlmGateway'], methods=['+ parse(context): ParsedIntent']))
    gateway = d.add(Box('LlmGateway', 540, 220, width=480, attrs=[
        '- model, translationModel: String', '- timeout: Duration', '- apiKey: Secret'], methods=[
        '+ parseIntent(context): ParsedIntent', '+ translateDescription(text): String']))
    provider = d.add(Box('OpenAI API', 1120, 220, 'ghost', sub='HTTPS; cấu hình theo §3.1', width=320))
    d.add(horizontal(translator, gateway))
    d.add(Edge(parser, gateway, 'nav', points=[(parser.right, parser.y + 65), (500, parser.y + 65),
                                              (500, gateway.bottom - 35), (gateway.x, gateway.bottom - 35)]))
    d.add(Edge(gateway, provider, 'dep', points=[(gateway.right, provider.y + 50), (provider.x, provider.y + 50)]))

    y = max(parser.bottom, gateway.bottom) + 140
    text = d.add(Box('TextEncoder', 60, y, width=400, attrs=[
        '- modelClient: ModelServiceClient'], methods=['+ countTokens(text): int', '+ encode(text): Vector']))
    image = d.add(Box('ImageEncoder', 60, text.bottom + 80, width=400, attrs=[
        '- modelClient: ModelServiceClient'], methods=['+ encode(imageBytes): EncodingResult']))
    client = d.add(Box('ModelServiceClient', 540, y, width=480, attrs=[
        '- serviceUrl: String', '- timeout: Duration'], methods=[
        '+ countTextTokens(text): int', '+ encodeText(text): EncodingResult',
        '+ encodeImage(imageBytes): EncodingResult']))
    model = d.add(Box('Dịch vụ PE-Core', 1120, y, 'ghost', sub='HTTP loopback; một tiến trình', width=320))
    d.add(horizontal(text, client))
    d.add(Edge(image, client, 'nav', points=[(image.right, image.y + 65), (500, image.y + 65),
                                           (500, client.bottom - 35), (client.x, client.bottom - 35)]))
    d.add(Edge(client, model, 'dep', points=[(client.right, model.y + 50), (model.x, model.y + 50)]))
    return finish(d, [translator, parser, gateway, provider, text, image, client, model],
                  'Chỉ dịch vụ PE-Core nạp trọng số. LlmGateway chỉ gửi văn bản cần thiết; không nhận ảnh gốc hoặc thông tin xác thực người dùng. Lỗi thiếu VRAM không tự thử lại.')
