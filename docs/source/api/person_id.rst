Person ID Generation
====================

Use :func:`~smith_utils.person_id.generate_person_id` to normalize a person's
name and address and generate a stable SHA-256 identifier.

Name order is explicit. The default ``order="family-first"`` parses
``"山田 太郎"`` as family name ``"山田"`` and given name ``"太郎"``. Use
``order="given-first"`` for ``"Donald Trump"`` so that ``"Trump"`` is the
family name and ``"Donald"`` is the given name. A single component is always
treated as a family name.

.. code-block:: python

   from smith_utils import generate_person_id

   person = generate_person_id(
       "Donald Trump",
       "New York　10001",
       order="given-first",
   )
   person.family_name       # "Trump"
   person.given_name        # "Donald"
   person.clean_address     # "New York 10001"
   person.person_id         # SHA-256 hexadecimal digest

Both input strings are NFKC-normalized, trimmed, and collapsed to single
ASCII spaces. Case is preserved. The digest uses a versioned structured
representation of the cleaned name and address.

.. automodule:: smith_utils.person_id
   :members: PersonID, generate_person_id
