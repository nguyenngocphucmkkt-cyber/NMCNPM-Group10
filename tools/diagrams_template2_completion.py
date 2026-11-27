"""Sơ đồ bổ sung tài khoản của Template2."""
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
