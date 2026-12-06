# Security boundary

## This is not encryption

`code-mix-Sindarin` performs deterministic language substitution. It provides **no confidentiality, integrity, authentication, access control, or forward secrecy**.

- There is no secret key.
- The dictionary and algorithm are public.
- Supported phrases can be reversed by dictionary lookup.
- Unknown English words remain in the output.
- Tagged output deliberately preserves the original English so it can be decoded exactly.

Use it only for casual code mixing, Tolkien study, games, and light-hearted obfuscation among friends.

## Never submit sensitive material

Do not use this tool for passwords, authentication tokens, private messages, financial details, health information, personally identifying information, or secrets of any kind. If confidentiality matters, use a reviewed security tool with a real threat model and proper key management.

## Privacy and network behavior

Translation and lookup run locally after installation. The CLI makes no network requests during translation. Source URLs in the dataset are citations for human verification; they are not fetched by the application.

## Data integrity

`sindarin audit` validates entry IDs, HTTPS sources, attestation fields, contiguous canonical passages, and alias uniqueness. The test suite also checks that named Neo-Sindarin and non-Sindarin favorites have not leaked into the canon-only dataset.
