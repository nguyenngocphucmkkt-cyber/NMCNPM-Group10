"""Shared locks and invalidation for email registration and Google identity linking."""


def lock_email(conn, email):
    # Registration has no users row yet; all writers for the same email share this lock.
    conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (email,))


def lock_google_subject(conn, subject):
    # Google paths lock subject, then email, then users, then challenge/session rows.
    conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 1))", (subject,))


def invalidate_challenge(conn, challenge_id):
    conn.execute(
        "UPDATE email_verifications SET is_invalidated=TRUE,payload='{}',code_hash=NULL "
        "WHERE verification_id=%s",
        (challenge_id,),
    )
