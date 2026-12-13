Account IDs and Person Fingerprints
===================================

Use :func:`~smith_utils.person_id.create_user_identity` to generate a UUIDv4
when creating an account. Persist the UUID as the account ID. When the name
or address changes, use
:meth:`~smith_utils.person_id.UserAccountIdentity.with_updated_profile` to
recompute the fingerprint while keeping the same account ID.

Use :func:`~smith_utils.person_id.compute_person_fingerprint` to look up
potential duplicates without creating an account ID. Store and compare
``(key_version, digest)`` together. A match means the normalized names and
addresses match, so different people at the same address can still match
if they share a name.

The inputs are NFKC-normalized, trimmed, and collapsed to single ASCII
spaces. Letter case and name token order are preserved. For example,
``"山田 太郎"`` and ``"山田　太郎"`` match, while ``"太郎 山田"`` is a
different input. The ``order`` argument affects name parsing and leaves
the sequence of tokens in the fingerprint as written. Both inputs must
contain non-whitespace characters after normalization.

.. code-block:: python

   import os

   from smith_utils import compute_person_fingerprint, create_user_identity

   secret_key = bytes.fromhex(os.environ["PERSON_FINGERPRINT_KEY"])
   key_version = os.environ["PERSON_FINGERPRINT_KEY_VERSION"]

   account = create_user_identity(
       "山田 太郎", "東京都 千代田区",
       secret_key=secret_key, key_version=key_version,
   )
   candidate = compute_person_fingerprint(
       "山田　太郎", "東京都　千代田区",
       secret_key=secret_key, key_version=key_version,
   )
   assert candidate == account.fingerprint

   updated = account.with_updated_profile(
       "山田 太郎", "東京都 港区",
       secret_key=secret_key, key_version=key_version,
   )
   assert updated.user_id == account.user_id

Key storage and rotation
------------------------

Provision a dedicated key once with ``secrets.token_bytes(32)`` and assign
it a key version, such as ``"2026-12"``. Keep the key in server-side secret
storage, separate from the fingerprints. The example loads a hex-encoded
key from the application's secret configuration. Keep fingerprints
internal. They reveal equal inputs under the same key and a disclosed key
allows offline guesses to be checked.

When rotating the key, assign the replacement a new version and recompute
fingerprints from the source names and addresses. A stored digest alone
cannot be converted to a digest under another key. If lookups continue
during the backfill, query both versions until all rows have the new
fingerprint. Coordinate profile writes with the backfill so an older
profile cannot overwrite a newer fingerprint. Retire the old fingerprints
and key after the cutover. Account IDs are independent of key versions.

Migrating legacy person IDs
---------------------------

``generate_person_id()`` and its ``PersonID`` result type were removed. Use
:func:`~smith_utils.person_id.create_user_identity` for account IDs or
:func:`~smith_utils.person_id.compute_person_fingerprint` for duplicate
lookups. To obtain the parsed name fields, call
:func:`~smith_utils.text.parse_japanese_name` directly. Use
:func:`~smith_utils.text.normalize_text` with ``ignore_case=False`` for the
cleaned address.

Anyone who has a legacy SHA-256 digest can verify guesses about the name
and address without a key.

If your application stores legacy digests as IDs, generate a UUIDv4 for
each existing account and migrate its references using an old-to-new ID
mapping. Compute the keyed fingerprint from each account's current name
and address. For existing accounts with incomplete profiles, generate the
ID with ``uuid.uuid4()`` and add the fingerprint when both fields are
available. Remove legacy digests from active lookups and external outputs
after migrating callers.

.. automodule:: smith_utils.person_id
   :members: PersonFingerprint, UserAccountIdentity, compute_person_fingerprint, create_user_identity
