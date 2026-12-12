# WebDAV Shared Core v1 Contract

The target and revision JSON remain v1; the native runtime uses ABI v2. This document also defines exclusive write-lock protection.

## 1. Scope and Compatibility

This contract covers a compatibility baseline for the existing implementation, concrete migration decisions, a versioned ABI, parser selection, protocol traces, and build and performance thresholds. Target/revision handling, XML semantic validation, and the full protocol state machine are part of the implementation contract.

The new core must satisfy both the unified target policy and the retained-binding policy; matching output on both sides is not sufficient.

## 2. Target and Identity Model

### 2.1 New Configuration canonical-v1

- HTTPS only; the scheme is case-insensitive; the domain is converted to ASCII lowercase; port 443 is omitted; non-default ports must be 1–65535.
- Input domains must be ASCII (valid punycode is allowed); do not reimplement UTS #46/IDNA in Zig. Native UI may suggest ASCII addresses but must not replace an existing configuration without user confirmation.
- IPv6 uses a valid bracketed address; zone IDs, userinfo, query, fragment, empty hosts, and backslashes in paths are rejected.
- Endpoint paths are decoded once; reject encoded slash, encoded backslash, encoded percent, repeated slashes, dot segments, control characters, and invalid UTF-8. Check before any URI API that may collapse paths.
- `directory` is a literal directory starting with `/` and is not percent-decoded; it is concatenated with the endpoint path. Segments keep RFC 3986 unreserved bytes as-is, and other UTF-8 bytes use uppercase percent escapes. Exactly one trailing `/`.
- Do not perform Unicode NFC/NFD normalization; composed and decomposed forms may map to different remote paths.
- `username` is non-empty, at most 256 UTF-8 bytes, with no colon or control characters; endpoint is at most 2048 bytes and directory at most 4096 bytes. A new profile UUID must be non-zero.
- The remote binding is the lowercase SHA-256 hex of sorted-key JSON `{namespace,url,username}`; JSON preserves UTF-8 and escapes slashes, backslashes, quotes, and control characters; field and escape rules are fixed by real samples in both languages.
- `namespace` is only development/production; provider is fixed as `io.mamahuhu.ion.sync.webdav`; the first version supports password authentication only.

Target behavior uses `ion-core/tests/webdav/target-policy-v1.json` as its vectors: valid new configurations use strict per-segment escaping. New configurations with raw IDN, port 0, or a zero UUID are rejected. ASCII punycode, Unicode paths, and usernames remain supported.

### 2.2 Test Build Association Reconfirmation

The first release uses `canonical-v1`. If a stored binding in a Windows beta changes because the target address is normalized, the original binding pauses. Keep a local encrypted backup, re-check the address in sync settings, and preview joining. The join flow checks only the specified target and stops if it cannot read the existing vault. A server may distinguish literal reserved characters from percent-encoded paths; confirm the directory before continuing to write.

### 2.3 Local Binding and Keychain

On macOS, `account = extension-v1: + SHA256(JSONEncoder.sortedKeys(configuration))`; the Keychain account uses the same digest, and the service is the original app bundle ID plus `.sync-extensions.credentials-v1`. JSON keys use profileID/provider/endpoint/username/directory/namespace/authentication, which differ from the wire protocol's snake_case names.

Windows uses the target binding returned by Zig for its account. DPAPI credentials remain bound to the saved full configuration. The local account formats on the two platforms are independent.

### 2.4 revision

Use the strict JSON `{etag,target,version:1}` no larger than 64 KiB; reject duplicate or extra fields; `version` must be the integer 1, and booleans, floats, and strings are rejected; `target` must equal the current binding. Windows stores only the ETag at the platform layer; the adapter packages and unpacks it. Do not treat the ETag as a generic write token without a target binding.

## 3. C ABI v2

Header: `ion-core/include/ion_webdav.h`. All interfaces are exported independently with the `ion_dav_` prefix and do not change the legacy ion_product ABI. Seven functions are exported, including `ion_dav_target_info`, which reads the canonical address and binding from a verified operation.

Request methods include `LOCK` (7) and `UNLOCK` (8); all other numbers and structure layouts are unchanged. Runtime and host must upgrade together; ABI v1 and v2 reject each other. Target, revision, and ciphertext formats are unchanged.

- options: struct_size/version, probe/fetch/save, target JSON, optional ciphertext/revision, a unique non-zero 32-byte cryptographically secure random nonce per operation, and monotonic time.
- action: request/done/error; request method, sequence number, deadline, and response limit; URL/header JSON/body/revision/error_code are all offsets and lengths within caller storage, and no Zig-allocated pointers are returned.
- response: request_id, monotonic time, HTTP status or structured transport error, a header array preserving visible duplicate entries, and body.
- A `next` length query or an insufficient buffer does not advance state and does not consume randomness; the same request may be retrieved repeatedly before supply. An expired time may transition to terminal; the host uses the action kind of the final successful call.
- `create` copies data that must be retained; `supply` consumes or copies the response before returning and does not hold host-borrowed pointers. Any offset+length overflow, over-limit length, invalid enum, non-zero reserved field, or version mismatch is rejected.
- One operation is called serially; the API is not thread-safe. The host epoch prevents late results from crossing operations, and the core request sequence number prevents duplicate or out-of-order supply. Access after destroy is forbidden; NULL destroy is allowed.
- Credentials do not enter the ABI. The host injects Basic authentication only for a verified origin, must reject redirects, and must not accept automatic retry writes beyond core requests.

The target JSON accepts only the following structure and no extra fields.

```json
{"version":1,"policy":"canonical-v1","profile_id":"12345678-1234-4234-9234-123456789ABC","provider":"io.mamahuhu.ion.sync.webdav","endpoint":"https://dav.example.test/dav/","directory":"/Backups/","username":"user","namespace":"production","authentication":"password"}
```

The first version of the core does not schedule automatic retries and does not return a wait action; `Retry-After` is passed to the host as error metadata for scheduling, and the next operation verifies the remote first. Omitting the wait action reduces clock and cancellation complexity.

## 4. HTTP, State Machine, Cleanup, and Write Lock Rules

1. Validate the base collection first, then handle IonVault and the namespace subdirectory. Do not auto-create user directories.
2. fetch: a nonexistent object returns absent without creating directories; a successful GET requires non-empty ciphertext, a valid ETag, and identity encoding.
3. save: a missing expected revision means create-only; there is no unconditional save. Re-prove the required conditional capabilities on every operation; do not cache probe results across operations.
4. Replacement probing must prove: If-Match on a nonexistent object is rejected and the object still does not exist; a wrong or expired ETag is rejected and bytes and version are unchanged; a correct replacement changes the ETag.
5. create additionally proves that If-None-Match:* does not overwrite an existing object. Only an explicit unsafe_create enters a separate MOVE probe; unknown status, permissions, TLS, unsafe_replace, or unsafe_conditions do not trigger a downgrade.
6. MOVE must prove that Overwrite:F creation succeeds, an existing target is rejected, the source object is retained, and replacement is protected; actual creation moves only temporary ciphertext objects owned by the operation.
7. After a successful write, GET and compare the exact same ciphertext; if the response returns an ETag, it must also match the GET. After failure, retain the pending and possibly-committed flags; never automatically resend unconditionally.
8. Reject duplicate values for critical headers when the native API exposes them; merged ETag/Content-Encoding/Retry-After use strict syntax. Original duplicate headers hidden by platform APIs cannot be claimed as detected; record the limitation and verify merged behavior over real networks.
9. Content-Encoding accepts a missing value or a single case-insensitive identity; reject others. Retry-After accepts only integer seconds 1–86400; invalid values do not authorize a retry.
10. Cleanup handles only random temporary objects owned by the operation, using a DELETE with the current If-Match after GET; never DELETE the vault or directories. Cleanup failure does not change the primary result.

Cancellation and failure are separate: an ordinary failure may use up to 5 seconds of the remaining transaction time for cleanup; user cancellation, locking, or background interruption terminates the operation immediately, and no background cleanup starts with credentials. Random temporary objects may remain, and the redacted residual state is recorded; do not scan and bulk-delete directories later. Cancellation does not start separate background cleanup tasks.

Fixed deadlines: per-request hard deadline 30 seconds and total transaction 300 seconds; connections and native requests may time out earlier. The cleanup deadline is the earlier of the total transaction deadline and failure time + 5 seconds. Monotonic time must not go backward and must not overflow; the host timer is responsible for actually cancelling the network, and the core itself does not sleep.

The write flow adds exclusive locking:

- Probe and save acquire an exclusive write lock with `Depth: infinity` and `Timeout: Infinite` on an existing Ion namespace collection before modifying files. The response must provide both a valid `Lock-Token` and a matching lock description. A second LOCK without the token must return 423; a temporary-file PUT without the token but with the correct ETag must be rejected, followed by a read-back confirming that bytes and ETag are unchanged. Failure must not enter the vault write.
- Writes use a tagged `If` lock token pointing at that collection while retaining the existing If-Match, create conditions, and read-back confirmation. Fetch does not acquire a write lock. This policy requires all Ion writers to upgrade; requests from old clients already on the server are not guaranteed.
- On normal completion or confirmed non-commit, attempt UNLOCK with an independent cleanup budget of up to 5 seconds. If the result is unclear before confirming the vault write, retain the lock; cancellation, process exit, or lost LOCK/UNLOCK responses may also leave a lock. In that case, read-back and reconciliation are allowed, but the next write must not take over forcibly. An administrator must confirm the original request ended and verify the remote revision and ciphertext before clearing a residual lock.
- The terminal flag `ION_DAV_FLAG_LOCK_MAY_REMAIN` (16) indicates that the operation may leave a lock; this is evaluated separately from incomplete temporary-file cleanup and uncertain vault writes. A 423 on lock acquisition returns `write_locked`, which is not the same as the ETag conflict `remote_changed`. The host recognizes a declared length with an incomplete response as a transport failure. Administrators diagnose and unlock according to [Residual Lock Recovery](webdav-lock-recovery.md); clients never take over automatically.

Unified errors: authentication, permission, quota, rate_limited, service_unavailable, tls, offline, timeout, cancelled, invalid, unsupported, target_changed, remote_changed, write_locked, unsafe_create, unsafe_replace, unsafe_conditions. Business errors are returned via action; ABI parameter, version, and memory errors are returned by the function. Exception response text must not go directly into errors or logs.

Protocol traces are in `operation-traces-v1.json` and contain complete synthetic scenarios covering structure and invariants such as conditional write and delete.

## 5. XML Parsing Solution

Ion statically links libxml2 2.15.4 and calls SAX2 through the C ABI from Zig. Do not write a custom XML lexer, and do not let Swift or .NET each parse DAV semantics. The dependency version may be updated, but the digest must be recorded and the corpus re-run.

- Official archive: `https://download.gnome.org/sources/libxml2/2.15/libxml2-2.15.4.tar.xz`
- SHA-256: `98087fd181d9070724f3fbc65c7377db03038eb92bd882374daff44940138821`.
- Uses its MIT-style license; the distribution retains the Copyright and additional source-file notices. [Copyright file](https://raw.githubusercontent.com/GNOME/libxml2/v2.15.4/Copyright)
- Set NO_XXE and NONET, and install a per-context resource loader that rejects loading; internal and external subset callbacks stop immediately. Disable DTD/entity expansion, XInclude, catalog, dynamic modules, HTML, network, and compression support; do not use a global loader. [Official parsing API](https://gnome.pages.gitlab.gnome.org/libxml2/html/parser_8h.html)
- Do not enable NOENT, DTDLOAD, HUGE, or recover; accept UTF-8 only. Maximum document 64 KiB, depth 12, and 64 attributes per element; cumulative text and nodes are also limited by budget.
- Normal comments and valid CDATA are allowed; they cannot change business-structure decisions. Accept only a DAV multistatus root, one direct response, one explicit href, and a collection under a successful propstat. Reject wrong namespaces, duplicate hrefs, cross-origin or cross-path references, query/fragment, and unexpected tree structures.

The repository's existing `pkg/libxml2` is pinned to 2.11.5; do not upgrade the terminal dependency as part of the sync core. The product core has a separate libxml2 2.15.4 build entry. Apple uses an independent dynamic IonDAV.framework distributed as an XCFramework: it statically links the trimmed libxml2, hides dependency symbols by default, exports only the ion_dav API, and uses the Mach-O two-level namespace to avoid merging with the terminal's existing libxml2 in the same link unit. Windows hides dependency exports inside the product DLL; Android uses a separate .so with a version script that limits exports and binds internal dependencies. Exported symbols and link ownership must be checked before release; do not bypass isolation with a flat namespace or an unisolated dual-version setup. Production code must not reference probe source code.

The collection semantics in `collections-v1.json` are part of the parser contract; parser smoke tests do not substitute for full DAV validation.

## 6. Build, Adaptation, and Support Matrix

| Platform | Delivery | Validation scope | Release gate |
| --- | --- | --- | --- |
| macOS ARM64/x64 | Independent dynamic IonDAV.framework/XCFramework with thin Swift bindings | C/C++ ABI types cross-compile for each target; Swift algorithm parity | Real linking, symbol isolation, Intel run, native networking |
| iOS device ARM64 | Signed dynamic framework slice from the same source | ABI header compilation | Signed build, device lifecycle and memory |
| iOS Simulator ARM64/x64 | Separate dynamic simulator slices | C/C++ ABI headers compile for both simulator targets | Xcode simulator linking and run; do not mix device slices |
| Windows ARM64/x64 | Independent `ion_dav` symbols in the ion-product-core DLL | C/C++ ABI headers compile for both architectures; C# algorithm parity | Actual Windows load, P/Invoke, DPAPI, and HttpClient |
| Android ARM64 | Separate JNI product library | C/C++ ABI headers compile for the Android target | NDK/JNI, page size, system networking, device |

Use Zig 0.17.x (matching the terminal core; validated with 0.17.1) and keep the legacy policy/sync ABI. Do not produce a releasable but feature-incomplete DLL. Static header compilation does not link and does not prove the library exists. Implement all declared functions and ABI black-box tests before integrating hosts.

## 7. Memory, Performance, and Security Budgets

- Ciphertext is limited to 32 MiB; general responses and headers to 64 KiB each; metadata to 256 KiB; at most one active vault operation. JSON rejects duplicate keys and limits depth to 16 and nodes to 4096.
- The core operation peak target is no more than 80 MiB; single-vault incremental RSS, including host and FFI copies, is no more than 192 MiB in the 32 MiB ciphertext scenario. Exceeding this requires analysis and adjustment of the interface or copy strategy; do not simply increase the budget.
- The XML parsing work budget is no more than 4 MiB; over-limit bodies are cancelled while the platform receives them, not allocated without bound and then rejected.
- HTTP execution and core computation must not block the UI main thread. Compare old and new implementations at least 20 times on the same machine and environment; block and analyze if the median latency regression exceeds 20% and 10 ms. Request counts must not increase without explanation.
- ReleaseSafe, allocation-failure, repeated-cancellation, and handle-release behavior must be verified. Verify on real services and devices before mobile release; do not substitute development-machine numbers for mobile budgets.

## 8. Implementation Notes

- The ABI includes the independent flag `ION_DAV_FLAG_CLEANUP_INCOMPLETE = 8`, and the layout is unchanged. A cleanup timeout or rejection does not turn a confirmed successful operation into a failure; if more writes are needed and the total deadline expires, the operation times out. Cancellation does not start extra cleanup IO.
- Allocation failure returns 4; an existing operation enters the `out_of_memory` terminal state; a late response after timeout returns SEQUENCE (5) and cannot resume the operation. A length query does not send a request, but clock advancement can trigger a timeout.
- canonical-v1 unifies the compressed IPv6 representation and rejects short IPv4, integer or hex hosts, IPv4 with leading zeros, and repeated dots, preventing native URL parsing from producing a different origin. Historical targets that fail security checks must pause migration rather than silently redirect.
- MOVE success abandons ownership of the source path; the optional source GET/404 in the trace is not sent, avoiding accidental cleanup if the source path is reused. Other conditional headers, ciphertext, and results are still replayed and asserted.
- The 80 MiB budget covers Zig's own allocations; XML C allocations and native host incremental RSS are not included and must be measured separately. Deterministic XML mutation and boundary checks are limited regression, not continuous fuzzing or a complete security proof.
