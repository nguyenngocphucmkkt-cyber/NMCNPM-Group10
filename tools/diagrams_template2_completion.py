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
          ['RateLimiter', 'IdempotencyGuard', 'RequestRecord', 'PhotoUrlSigner', 'ExecutionResult', 'OperationItemResult'], 3)
    account = group('Tài khoản', 60, 490, 650,
                    ['User', 'AuthService', 'AuthGateway', 'BackendAuthAdapter', 'UserService', 'AndroidSessionManager'])
    library = group('Thư viện và xử lý ảnh', 790, 490, 650,
                    ['Photo', 'PhotoService', 'Album', 'AlbumService', 'AlbumPhoto', 'UploadService',
                     'StorageQuotaService', 'ImageJob', 'ImageProcessingWorker', 'StorageGateway'])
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
        '+ linkIdentity(ownerId, proof,\nreauthProof): AuthResult',
        '+ requestPasswordReset(email)', '+ resetPassword(id, code, password): AuthResult',
        '+ changePassword(ownerId, proof, password)', '+ logout(session): void']))
    gateway = d.add(Box('AuthGateway', 790, 220, 'interface', width=650, methods=[
        '+ verifySession(token): AuthPrincipal', '+ beginChallenge(email, purpose)',
        '+ verifyChallenge(id, code): VerifiedChallenge', '+ signInEmail(): AuthResult',
        '+ verifyGoogle(): AuthResult', '+ linkIdentity(): AuthResult',
        '+ setPassword(): AuthResult', '+ revokeSession(): AuthResult']))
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
        '- photoRepository, albumRepository', '- storageGateway, quotaService', '- idempotencyGuard'], methods=[
        '+ list(ownerId, filter, page): PhotoPage', '+ getDetail(ownerId, photoId): PhotoDetail',
        '+ listMemories(ownerId, localDate, page)', '+ setFavorite(ownerId, photoId, value, requestId)',
        '+ rename(ownerId, photoId, name, requestId)', '+ delete(ownerId, photoIds, requestId): ExecutionResult']))
    worker = d.add(Box('ImageProcessingWorker', 790, y, width=650, attrs=[
        '- jobRepository, photoRepository', '- storageGateway', '- metadataReader, ocrEngine, imageEncoder'], methods=[
        '+ processNext(): JobResult', '+ retryFailed(photoId, jobType): void', '+ recoverExpiredLeases(): int']))
    z = max(photo.bottom, worker.bottom) + 100
    image = d.add(Box('Photo', 60, z, 'entity', width=650, attrs=[
        '- photoId: UUID', '- ownerId: UUID', '- storageKey: String', '- storageState: StorageState',
        '- metadataStatus, ocrStatus, embeddingStatus', '- ocrText, ocrNormalized, embedding',
        '- modelName, modelVersion'], methods=[
        '+ belongsTo(userId): boolean', '+ isSearchableBy(mode): boolean', '+ rename(newName): void']))
    job = d.add(Box('ImageJob', 790, z, 'entity', width=650, attrs=[
        '- jobId, photoId: UUID', '- jobType: ProcessingType', '- status: ProcessingStatus',
        '- attemptCount: int', '- leaseToken: UUID [0..1]', '- leaseUntil: DateTime [0..1]',
        '- lastError: String [0..1]'], methods=[
        '+ claim(): UUID [0..1]', '+ heartbeat(leaseToken): boolean',
        '+ complete(leaseToken, result): boolean', '+ fail(leaseToken, reason): boolean']))
    d.add(horizontal(upload, quota), vertical(photo, image), vertical(worker, job))
    d.add(Edge(upload, job, 'dep', points=[(upload.right, upload.bottom - 30), (750, upload.bottom - 30),
                                          (750, job.y - 40), (job.cx, job.y - 40), (job.cx, job.y)]))
    return finish(d, [upload, quota, photo, worker, image, job],
                  'Ảnh đã lưu xem được ngay. Chỉ tìm kiếm khi cả metadata, OCR và embedding thành công; thiếu EXIF/OCR có thể là kết quả hợp lệ.')
