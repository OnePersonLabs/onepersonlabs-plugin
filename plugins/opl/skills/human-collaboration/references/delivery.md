## Delivery and phone access

The session hooks report outstanding messages and submissions to their owning root. They
are inactive without a project inbox, do not initialize one, do not invoke a
model, and never block Stop. `PostToolUse` deduplicates notices; startup/resume,
new user turns and Stop re-surface unresolved work. Notifications are not claims.

Enrollment persists. Invoke `$opl:human-collaboration` again to enroll a different
root or restart a stopped service. The service stays running when the agent turn
ends. Add `--wake-root` to `connect` only when queue notifications are requested.
On Windows, `connect` opens a visible terminal owned by the server process.
The terminal shows startup, incoming requests, response status, and shutdown.
It also prints the full pairing URL, including the GUID and bearer token.
Logs omit URL queries, authentication headers, and request bodies. Close the
terminal window or press Ctrl+C to stop the server.
Use `pause-for-refresh` and `resume-after-refresh` only for the refresh lifecycle in [$opl:human-collaboration](../SKILL.md#local-plugin-refresh);
ordinary recovery does not stop or start the service.
`serve` still runs a foreground service for an individual workspace;
`serve --catalog <runtime-directory>` serves registered workspaces. The default is `127.0.0.1:8766`.
After the service responds, deliver its complete clickable pairing URL to the
requesting user in chat, following [$opl:human-collaboration](../SKILL.md#deliver-the-pairing-link).
Its bearer token belongs in that link; keep the
link out of repository files, shared documents, and activity logs.
`--host lan --allow-lan` selects an active physical Windows adapter,
preferring one with a gateway and then the lowest interface metric. On POSIX it
uses the default route's private IPv4 address. Discovery failure is an explicit
error; choose a literal bind address instead. Phone reachability depends on the
network and firewall; successful host readiness does not prove it. For a
specific LAN/VPN address, use that literal IP and `--allow-lan`. Do not change firewalls, expose public HTTP, install a
service, or change global Codex configuration merely to make this work.
HTTP is not encrypted; use a trusted local network or private VPN. This is a
single-user local service, not an Internet-facing multi-user application.

Each server start creates a new GUID, a random identifier in the pairing URL's
`guid` query parameter. Every request must include that GUID, including page,
asset, and API requests. Without the current GUID, the server sends no response
and holds the connection until the client disconnects or the server stops.
The browser and readiness helper carry it automatically. API requests also
require the bearer token. After a restart, open the new pairing link; an old
link cannot load the page. A held connection uses a request thread and socket
until it closes. Keep this service on the authorized trusted network.

The browser opens the conversation view with a tab per available enrolled
session. Each session has its own History, Current, and composer. The browser
refreshes while visible and when it regains focus. Reading a conversation does
not invoke an agent. Reviews opens structured contributions and page feedback.
The service resolves workspace and session IDs for conversation requests, and
workspace IDs for structured review items.

`connect --wake-root` and `serve --wake-root` enable wake notifications for
eligible conversation messages and structured submissions. Structured
`submit --notify` can also request a notification for that submission.
The queue notice contains identifiers and a path. It signals work to retrieve.
The collaboration service records the queue result separately from the root's
retrieval and disposition. Acknowledgments and passage read marks do not
request a wake.

The root's recorded host determines delivery. For Codex the service uses
`codex queue --resume`. A successful queue request can still report a resume
warning. Use retrieval status to check pickup. Claude Code input remains available for the next supported
hook, because Claude Code has no external wake command. An existing session
with unknown host waits for its next hook or explicit enrollment to identify
it. Input remains saved if wake is disabled or fails.

Inspect `conversation` and confirm that an unread group still needs a wake
before using `wake-chat --retry` after a failed or uncertain request. For
structured submissions, inspect the receipt before `notify --retry`.
A timeout can follow a successful queue submission. Use hook recovery
and explicit retries instead of polling for an agent reply.

For an established web-question workflow that must resume an idle director, use
`connect --wake-root`. A live shared listener with wake disabled rejects this
request. Preserve its registered roots, pending submissions and bind settings;
do not stop it merely to satisfy one caller. Report that automatic pickup is
unavailable until an authorized listener restart enables wake notifications.
After such a restart, use the new pairing URL. Do not use the refresh-only
pause/resume commands as an unrelated service reconfiguration mechanism.

An owner change requires the inbox's enrollment and explicit `bind` procedure.
Changing a workflow's owner alone does not retarget existing inbox
contributions. Reconcile partly applied submissions before transferring ownership.
