const query = new URLSearchParams(location.search)
const guid = query.get('guid') || ''
const {$, element, button, labeledInput, covered, indexedEvents, renderChanges, renderCurrent,
  renderTranscript, reviewUrl, selectionIn, versionKey} = await import('./chat-view.js?' + new URLSearchParams({guid}))
const tokenKey = 'onepersonlabs-human-token'
const states = new Map()
const message = $('#message')
const historyScroll = $('#history-scroll')
const currentScroll = $('#current-scroll')
const selectionTools = $('#selection-tools')
const changesDialog = $('#changes')
let token = sessionStorage.getItem(tokenKey) || ''
let sessions = []
let selected = query.get('session')
let refreshInFlight = false
let editingSelection = null
let draggingPassage = false
let shownChanges = 0
let selectionTarget = null
let online = false
let wakeEnabled = false

const fragment = new URLSearchParams(location.hash.slice(1))
if (fragment.has('token')) {
  token = fragment.get('token')
  sessionStorage.setItem(tokenKey, token)
  history.replaceState(null, '', location.pathname + location.search)
}
if (query.has('item')) location.replace('/reviews?' + query)

function notify(message = '') {
  const notice = $('#notice')
  notice.textContent = message
  notice.hidden = !message
}
function connected(value) {
  online = value
  const indicator = $('#connection')
  indicator.dataset.online = String(value)
  indicator.textContent = value ? 'Connected' : 'Offline'
}
function guidUrl(path, params = {}) {
  return path + '?' + new URLSearchParams({...params, guid})
}
async function api(path, params, payload) {
  const response = await fetch(guidUrl(path, params), {
    method: payload ? 'POST' : 'GET',
    headers: {Authorization: 'Bearer ' + token, ...(payload && {'Content-Type': 'application/json'})},
    body: payload ? JSON.stringify(payload) : undefined,
  })
  const result = await response.json()
  if (response.ok) return result
  const error = new Error(result.error || 'Request failed (' + response.status + ')')
  error.status = response.status
  throw error
}
function requestId() {
  return Array.from(crypto.getRandomValues(new Uint8Array(16)), (part) => part.toString(16).padStart(2, '0')).join('')
}
function storageKey(session) {
  return 'onepersonlabs-chat:' + session
}
function draftState(id) {
  try {
    return JSON.parse(localStorage.getItem(storageKey(id)) || '{}')
  } catch {
    return {}
  }
}
function stateFor(id) {
  if (!states.has(id)) {
    const draft = draftState(id)
    states.set(id, {
      id, loaded: false, cursor: 0, current: [], caughtUp: 0, pending: null, wake: null,
      events: [], index: indexedEvents([]), historyLimit: 100, view: 'current', outgoing: draft.outgoing || [],
      rejected: draft.rejected || [], confirmed: draft.confirmed || [], available: false,
      composer: draft.composer || {body: '', target: null, started: null}, other: draft.other || {},
      notes: draft.notes || [], editing: draft.editing || null, trayOpen: false, sending: false,
      historyAnchor: null, currentAnchor: null, unreadPosition: null,
    })
  }
  return states.get(id)
}
function active() {
  return selected ? stateFor(selected) : null
}
function saveLocal(state) {
  try {
    const {composer, notes, other, editing, outgoing, rejected, confirmed} = state
    localStorage.setItem(storageKey(state.id), JSON.stringify({composer, notes, other, editing, outgoing, rejected, confirmed}))
  } catch {
    notify('Device storage is unavailable. Keep this page open to retain your drafts.')
  }
}

function anchor(scroller) {
  const top = scroller.getBoundingClientRect().top
  const first = Array.from(scroller.querySelectorAll('[data-entry]')).find((entry) => entry.getBoundingClientRect().bottom > top + 4)
  return {
    bottom: scroller.scrollHeight - scroller.scrollTop - scroller.clientHeight < 28,
    top: scroller.scrollTop,
    entry: first?.dataset.entry,
    offset: first ? first.getBoundingClientRect().top - top : 0,
    details: Array.from(scroller.querySelectorAll('[data-entry] details[open]'), (detail) =>
      [detail.closest('[data-entry]').dataset.entry, Array.from(detail.parentNode.children).indexOf(detail)]),
  }
}
function restoreAnchor(scroller, previous, forceBottom = false) {
  if (scroller.clientHeight === 0) return
  for (const [id, index] of previous?.details || []) {
    const detail = scroller.querySelector('[data-entry="' + CSS.escape(id) + '"]')?.children[index]
    if (detail?.tagName === 'DETAILS') detail.open = true
  }
  if (forceBottom || !previous || previous.bottom) {
    scroller.scrollTop = scroller.scrollHeight
    return
  }
  const restored = scroller.querySelector('[data-entry="' + CSS.escape(previous.entry || '') + '"]')
  scroller.scrollTop = restored
    ? scroller.scrollTop + restored.getBoundingClientRect().top - scroller.getBoundingClientRect().top - previous.offset
    : previous.top
}
function rememberScroll(state) {
  if (!state) return
  if (historyScroll.clientHeight) state.historyAnchor = anchor(historyScroll)
  if (currentScroll.clientHeight) state.currentAnchor = anchor(currentScroll)
}
function setView(view, preserve = true) {
  const state = active()
  if (!state) return
  if (preserve) rememberScroll(state)
  state.view = view
  $('#panes').dataset.view = view
  $('#show-current').setAttribute('aria-pressed', String(view === 'current'))
  $('#show-history').setAttribute('aria-pressed', String(view === 'history'))
  restoreAnchor(view === 'current' ? currentScroll : historyScroll, view === 'current' ? state.currentAnchor : state.historyAnchor)
}

function renderTabs() {
  const container = $('#sessions')
  const offset = container.scrollLeft
  const focused = document.activeElement?.dataset.session
  const next = sessions.map((session) => {
    const current = session.id === selected
    const count = session.count + (session.reviews?.length || 0)
    const state = states.get(session.id)
    const unapplied = current && !!state?.pending
    const changed = session.changed
    const tab = button('', () => selectSession(session.id))
    tab.dataset.session = session.id
    tab.setAttribute('aria-pressed', String(current))
    tab.title = session.title
    tab.setAttribute('aria-label', session.title + (count ? ', ' + count + ' current' : '') +
      (unapplied || changed ? ', new activity' : ''))
    tab.append(element('span', session.title, 'session-name'))
    if (count) tab.append(element('span', String(count), 'count'))
    if (unapplied || changed) tab.append(element('span', '', 'new-dot'))
    return tab
  })
  const signature = next.map((tab) => tab.dataset.session + tab.getAttribute('aria-pressed') + tab.getAttribute('aria-label')).join('\0')
  if (container.dataset.signature === signature) return
  container.dataset.signature = signature
  container.replaceChildren(...next)
  container.scrollLeft = offset
  if (focused) container.querySelector('[data-session="' + CSS.escape(focused) + '"]')?.focus({preventScroll: true})
}
function renderStatus(state) {
  const delivery = $('#delivery')
  if (!state.loaded) {
    delivery.textContent = online ? 'Loading conversation…' : 'Conversation unavailable'
    return
  }
  const messages = state.index.transcript.filter((event) => event.op === 'send' || event.op === 'answer')
  const count = messages.filter((event) => event.seq > state.index.deliveries.retrieved).length
  if (!count) {
    const addressed = messages.filter((event) => event.seq <= state.index.deliveries.address).length
    const retrieved = messages.length - addressed
    delivery.textContent = [retrieved && retrieved + ' retrieved', addressed && addressed + ' addressed'].filter(Boolean).join(' · ')
    return
  }
  const lead = count === 1 ? '1 message awaiting pickup' : count + ' messages awaiting pickup'
  const status = {
    not_requested: (state.wakeRoot ?? wakeEnabled) ? '' : 'Wake off',
    deferred: 'Waiting for next hook',
    attempting: 'Requesting pickup',
    accepted: state.wake?.warning ? 'Resume unconfirmed' : 'Pickup requested',
    failed: 'Pickup request failed',
    unknown: 'Pickup request unconfirmed',
  }[state.wake?.state || 'not_requested']
  delivery.textContent = status ? lead + ' · ' + status : lead
}

function renderConversation(state, switching = false) {
  if (state.id !== selected) return
  const session = sessions.find((entry) => entry.id === state.id)
  if (!session) return
  const previousHistory = switching ? state.historyAnchor : historyScroll.clientHeight ? anchor(historyScroll) : state.historyAnchor
  const previousCurrent = switching ? state.currentAnchor : currentScroll.clientHeight ? anchor(currentScroll) : state.currentAnchor
  const history = $('#history')
  const transcript = state.index.transcript
  const reading = previousHistory && !previousHistory.bottom
    ? transcript.findIndex((entry) => 'event:' + entry.seq === previousHistory.entry) : -1
  if (reading >= 0) state.historyLimit = Math.max(state.historyLimit, transcript.length - reading)
  const displayed = transcript.slice(-state.historyLimit)
  const historyNodes = renderTranscript(displayed, state.index, controls)
  if (displayed.length < transcript.length) historyNodes.unshift(button('Load earlier messages', () => {
    state.historyLimit += 100
    renderConversation(state)
  }, 'quiet'))
  if (!historyNodes.length) historyNodes.push(element('p', state.loaded ? 'Messages will appear here.' : 'Loading history…', 'empty-content'))
  history.replaceChildren(...historyNodes)
  restoreAnchor(historyScroll, previousHistory)
  const current = $('#current')
  const currentNodes = renderCurrent(state.current, session, state.index, guid, state.caughtUp, controls)
  if (!currentNodes.length) currentNodes.push(element('p', state.loaded ? 'You’re up to date.' : 'Loading current items…', 'empty-content'))
  current.replaceChildren(...currentNodes)
  restoreAnchor(currentScroll, previousCurrent)
  const count = state.current.length + (session.reviews?.length || 0)
  $('#current-count').textContent = count ? String(count) : ''
  $('#next-unread').disabled = !state.current.some((item) => unreadRanges(item).length)
  const changeCount = state.index.changes.filter((event) => event.seq > state.caughtUp).length
  $('#show-changes').textContent = changeCount ? "What's changed? (" + changeCount + ')' : "What's changed?"
  $('#reviews').href = reviewUrl(guid, session)
  renderStatus(state)
  updateDraftMarks(state)
  renderDraftTray(state)
  updateHistoryJump()
}
function updateHistoryJump() {
  const hasHistory = !!active()?.index.transcript.length
  $('#latest').hidden = !hasHistory || historyScroll.scrollHeight - historyScroll.clientHeight - historyScroll.scrollTop < 35
}

function shouldHold() {
  const focused = document.activeElement
  const selection = document.getSelection()
  const readingDraft = !selection?.isCollapsed && selection?.anchorNode?.parentElement?.closest('#draft-tray')
  return draggingPassage || !!selectionTarget || !!editingSelection || changesDialog.open ||
    !!focused?.closest('#current article, #history article, #draft-tray') || !!readingDraft
}
function updateHasConversation(data, state) {
  return data.events.length > 0 || JSON.stringify(data.current) !== JSON.stringify(state.current)
}
function apply(state, data, {force = false} = {}) {
  state.wake = data.wake
  state.wakeRoot = data.wake_root
  if (data.cursor < state.cursor) return
  const changed = !state.loaded || state.caughtUp !== data.caught_up || updateHasConversation(data, state)
  if (changed && state.id === selected && shouldHold() && state.loaded && !force) {
    state.pending = data
    $('#update').hidden = false
    renderStatus(state)
    return
  }
  state.pending = null
  if (state.id === selected) $('#update').hidden = true
  state.loaded = true
  if (state.id === selected) $('#message-form button').disabled = !state.available
  state.events.push(...data.events.filter((event) => event.seq > state.cursor))
  state.cursor = data.cursor
  const unseenConfirmations = state.confirmed.filter(({seq}) => seq > state.cursor)
  if (unseenConfirmations.length !== state.confirmed.length) {
    state.confirmed = unseenConfirmations
    saveLocal(state)
  }
  state.current = data.current
  state.caughtUp = data.caught_up
  if (changed) state.index = indexedEvents(state.events)
  if (state.id === selected) {
    if (changed) renderConversation(state)
    else renderStatus(state)
  }
}
function applyPending(force = false) {
  const state = active()
  if (!state?.pending || (!force && shouldHold())) return
  apply(state, state.pending, {force})
  renderTabs()
}
function clearSelectedPassage() {
  selectionTarget = null
  selectionTools.hidden = true
  selectionTools.replaceChildren()
  if (document.getSelection()?.anchorNode?.parentElement?.closest('.passage')) document.getSelection().removeAllRanges()
}
async function loadSession(id, force = false) {
  const state = stateFor(id)
  const data = await api('/api/chat', {session: id, after: state.cursor})
  apply(state, data, {force})
}
function selectSession(id, replaceLocation = true) {
  if (selected !== id) {
    rememberScroll(active())
    clearSelectedPassage()
  }
  selected = id
  if (replaceLocation) {
    query.set('session', id)
    history.replaceState(null, '', '/?' + query)
  }
  const state = active()
  state.available = true
  $('#message-form button').disabled = !state.loaded
  editingSelection = state.editing?.scope ?? null
  setView(state.view, false)
  renderConversation(state, true)
  renderComposer(state)
  renderTabs()
  applyPending()
  loadSession(id).then(renderTabs).catch(connectionError)
}
function connectionError(error) {
  if (error.status === 401) {
    $('#pairing').hidden = false
    $('#chat').hidden = true
    $('#empty').hidden = true
    $('#connection').textContent = 'Pairing needed'
    $('#connection').dataset.online = 'false'
    return
  }
  if (!error.status || error.status >= 500) connected(false)
  notify(error.message)
}
async function refresh() {
  if (refreshInFlight || !token) return
  refreshInFlight = true
  try {
    const snapshot = await api('/api/chat')
    const oldReviews = sessions.find((session) => session.id === selected)?.reviews || []
    sessions = snapshot.sessions
    wakeEnabled = snapshot.wake_root
    connected(true)
    if (snapshot.unavailable?.length) notify('Some workspaces are unavailable. Their conversations will return when they reconnect.')
    $('#pairing').hidden = true
    const selection = sessions.find((session) => session.id === selected)
    const unavailable = !!(selected && !selection && states.has(selected))
    if (active()) active().available = !!selection
    $('#empty').hidden = sessions.length > 0 || unavailable
    $('#chat').hidden = sessions.length === 0 && !unavailable
    $('#message-form button').disabled = unavailable || !active()?.loaded
    if (unavailable) notify('This session is unavailable. Your drafts are here. Select another session to switch.')
    else if (!selection && sessions.length) selectSession(sessions[0].id)
    else if (selection) {
      const state = active()
      if (!state.loaded) selectSession(selected, false)
      else {
        await loadSession(selected)
        if (JSON.stringify(oldReviews) !== JSON.stringify(selection.reviews || []) && !shouldHold()) renderConversation(state)
      }
    }
    renderTabs()
  } catch (error) {
    connectionError(error)
  } finally {
    refreshInFlight = false
  }
}


function renderPrimaryComposer(state) {
  if (state.id !== selected) return
  if (message.value !== state.composer.body) message.value = state.composer.body
  const target = $('#message-target')
  target.hidden = !state.composer.target
  if (state.composer.target) {
    target.replaceChildren(
      element('span', 'Replying to'),
      element('blockquote', state.composer.target.quote, 'quoted'),
      button('Remove reply target', () => {
        state.composer.target = null
        saveLocal(state)
        renderComposer(state)
        message.focus()
      }, 'quiet'),
    )
  }
}
function renderComposer(state) {
  if (state.id !== selected) return
  renderPrimaryComposer(state)
  const editor = $('#annotation')
  editor.hidden = !state.editing
  editor.replaceChildren()
  if (state.editing) {
    const edit = state.editing
    const text = labeledInput('textarea', 'Reply', edit.body)
    text.rows = 2
    text.placeholder = 'Reply to this passage…'
    text.addEventListener('input', () => {
      state.editing.body = text.value
      saveLocal(state)
    })
    const actions = element('div', '', 'annotation-actions')
    actions.append(
      button('Send reply', () => sendEditing(state), 'primary'),
      button('Keep writing', () => keepEditing(state)),
      button('Discard reply', () => discardEditing(state), 'quiet'),
    )
    editor.append(element('blockquote', edit.scope.quote, 'quoted'), text, actions)
  }
  renderDraftTray(state)
}
function renderDraftTray(state) {
  if (state.id !== selected) return
  const tray = $('#draft-tray')
  const previousAnswers = state.loaded ? previousAnswerDrafts(state) : []
  tray.hidden = !(state.notes.length || state.outgoing.length || state.rejected.length || previousAnswers.length)
  tray.replaceChildren()
  const heading = element('div', '', 'tray-heading')
  if (state.notes.length) {
    const count = state.notes.length + (state.notes.length === 1 ? ' draft reply' : ' draft replies')
    const toggle = button(count, () => {
      state.trayOpen = !state.trayOpen
      renderDraftTray(state)
      $('#draft-tray button').focus()
    }, 'quiet')
    toggle.setAttribute('aria-expanded', String(state.trayOpen))
    heading.append(toggle)
  }
  if (state.outgoing.length) {
    const outbox = element('details', '', 'outbox')
    const status = state.sending ? 'Sending' : 'Submission unconfirmed'
    outbox.append(element('summary', status + ' (' + state.outgoing.length + ')'))
    for (const {payload} of state.outgoing) outbox.append(outgoingContent(payload))
    heading.append(outbox)
    if (!state.sending) heading.append(button('Retry submission', () => processOutgoing(state)))
  }
  if (state.rejected.length) {
    const rejected = element('details', '', 'outbox')
    rejected.append(element('summary', 'Could not send (' + state.rejected.length + ')'))
    for (const request of state.rejected) {
      const item = outgoingContent(request.payload)
      item.append(button('Recover draft', () => recoverDraft(state, request)))
      rejected.append(item)
    }
    heading.append(rejected)
  }
  if (previousAnswers.length) heading.append(renderPreviousAnswers(state, previousAnswers))
  tray.append(heading)
  if (!state.trayOpen || !state.notes.length) return
  const list = element('div', '', 'tray-list')
  for (const note of state.notes) {
    const row = element('div', '', 'draft-row')
    const actions = element('div', '', 'annotation-actions')
    actions.append(
      button('Edit reply', () => editReply(state, note)),
      button('Send reply', () => sendNotes(state, [note]), 'quiet'),
      button('Remove reply', () => {
        state.notes = state.notes.filter((entry) => entry.key !== note.key)
        saveLocal(state)
        renderDraftTray(state)
        updateDraftMarks(state)
      }, 'quiet'),
    )
    row.append(element('blockquote', note.scope.quote, 'quoted'), element('p', note.body), actions)
    list.append(row)
  }
  const footer = element('div', '', 'annotation-actions draft-footer')
  const include = element('input')
  include.type = 'checkbox'
  const includeLabel = element('label')
  includeLabel.append(include, document.createTextNode('Include message'))
  footer.append(button('Send all', () => sendNotes(state, state.notes, include.checked), 'primary'), includeLabel)
  tray.append(list, footer)
}
function previousAnswerDrafts(state) {
  const activeQuestions = new Set(state.current.filter((item) => item.options.length)
    .map((item) => versionKey(item.id, item.revision)))
  return Object.entries(state.other).filter(([key, draft]) => draft.body && !activeQuestions.has(key))
}
function renderPreviousAnswers(state, drafts) {
  const details = element('details', '', 'outbox')
  details.open = state.previousAnswersOpen || false
  details.addEventListener('toggle', () => { state.previousAnswersOpen = details.open })
  const summary = element('summary', 'Previous answer drafts')
  summary.append(document.createTextNode(' '), element('span', String(drafts.length), 'count'))
  details.append(summary)
  for (const [key, draft] of drafts) {
    const current = state.current.find((item) => item.id === draft.question?.id && item.options.length)
    const row = element('div', '', 'outgoing-content')
    row.append(element('p', draft.question ?
      'Original question · version ' + draft.question.revision : 'Original question unavailable'))
    if (draft.question) {
      row.append(element('blockquote', draft.question.body, 'answer-origin'))
      const options = element('ol', '', 'revision-options')
      draft.question.options.forEach((option, index) =>
        options.append(element('li', option + (index === draft.question.recommended ? ' · Recommended' : ''))))
      row.append(options)
    }
    row.append(element('p', draft.body))
    if (current) row.append(button('Use for revised question', () => reuseAnswer(state, key, draft, current)))
    row.append(button('Discard answer draft', () => {
      delete state.other[key]
      saveLocal(state)
      renderDraftTray(state)
    }, 'quiet'))
    details.append(row)
  }
  return details
}
function reuseAnswer(state, key, draft, current) {
  const newKey = versionKey(current.id, current.revision)
  if (state.other[newKey]?.body) {
    notify('The revised question already has an answer draft. Clear that field before moving this one.')
    return
  }
  storeOtherDraft(state, current, draft.body)
  delete state.other[key]
  saveLocal(state)
  notify()
  setView('current')
  renderConversation(state)
  document.querySelector('[data-item-id="' + CSS.escape(current.id) + '"] .other-answer input')?.focus()
}
function outgoingContent(payload) {
  const group = element('div', '', 'outgoing-content')
  const label = {ack: 'Acknowledgment', answer: 'Answer', read: 'Mark read', unread: 'Mark unread', catchup: 'Mark caught up'}
  if (payload.body) group.append(element('p', payload.body))
  else if (label[payload.op]) group.append(element('p', label[payload.op]))
  for (const note of payload.notes || []) group.append(element('blockquote', note.quote, 'quoted'), element('p', note.body))
  return group
}
function recoverDraft(state, request) {
  if (request.clear.composer && (state.composer.body || state.composer.target)) {
    notify('Send or clear the current message before recovering this one.')
    return
  }
  if (request.clear.composer) state.composer = request.clear.composer
  state.notes.push(...request.clear.notes || [])
  if (request.clear.editing) state.notes.push(request.clear.editing)
  state.rejected = state.rejected.filter((rejected) => rejected.payload.request_id !== request.payload.request_id)
  state.trayOpen = state.notes.length > 0
  saveLocal(state)
  renderComposer(state)
  updateDraftMarks(state)
}
function equal(a, b) {
  return JSON.stringify(a) === JSON.stringify(b)
}
function sendNotes(state, notes, include = false) {
  const composer = include ? {...state.composer} : null
  const body = composer?.body.trim() || ''
  const citations = notes.map((note) => ({...note.scope, body: note.body.trim()}))
  if (composer?.target && body) citations.unshift({...composer.target, body})
  if (!body && !citations.length) return
  const started = Math.min(...citations.map((note) => note.started), composer?.started ?? state.cursor)
  const payload = {op: 'send', body: composer?.target ? '' : body, notes: citations, started}
  queueOutgoing(state, payload, {notes: notes.slice(), composer})
}
function sendMessage(state) {
  if (!state.composer.body.trim()) return
  sendNotes(state, [], true)
}
function sendEditing(state) {
  if (!state.editing?.body.trim()) return $('#annotation textarea')?.focus()
  const note = state.editing
  const payload = {op: 'send', body: '', notes: [{...note.scope, body: note.body.trim()}], started: note.scope.started}
  queueOutgoing(state, payload, {editing: note})
}

function reconcileOutgoing(state, request, success) {
  state.outgoing = state.outgoing.filter((entry) => entry.payload.request_id !== request.payload.request_id)
  if (!success) return
  const {clear} = request
  if (clear.other && state.other[clear.other.key]?.body === clear.other.body) delete state.other[clear.other.key]
}
function queueOutgoing(state, payload, clear = {}) {
  if (!state.available || !state.loaded) {
    notify('This conversation is unavailable. Your drafts are still here.')
    return
  }
  const envelope = {session: state.id, started: state.cursor, shown: state.cursor, ...payload}
  const same = state.outgoing.some((entry) => {
    const {request_id, predecessors, shown: priorShown, started: priorStart, ...prior} = entry.payload
    const {shown, started, ...next} = envelope
    return next.op !== 'send' && equal(prior, next)
  })
  if (!same) {
    const predecessors = [...state.confirmed.filter(({seq}) => seq > state.cursor).map(({id}) => id),
      ...state.outgoing.map(({payload}) => payload.request_id)]
    state.outgoing.push({payload: {...envelope, predecessors, request_id: requestId()}, clear})
    if (clear.composer) state.composer = {body: '', target: null, started: null}
    if (clear.notes) state.notes = state.notes.filter((note) => !clear.notes.some((sent) => sent.key === note.key))
    if (clear.editing) {
      state.editing = null
      state.notes = state.notes.filter((note) => note.key !== clear.editing.key)
      if (state.id === selected) editingSelection = null
    }
    saveLocal(state)
    if (state.id === selected) {
      if (clear.editing) {
        renderComposer(state)
        message.focus()
      } else if (clear.composer) renderPrimaryComposer(state)
      updateDraftMarks(state)
    }
  }
  const control = document.activeElement
  if (control?.closest('#current article, #history article') && control.matches('button, input')) control.blur()
  processOutgoing(state)
}
async function processOutgoing(state) {
  if (state.sending) return
  state.sending = true
  renderDraftTray(state)
  try {
    while (state.outgoing.length) {
      const request = state.outgoing[0]
      try {
        const result = await api('/api/chat', {}, request.payload)
        if (result.seq > state.cursor) state.confirmed.push({id: request.payload.request_id, seq: result.seq})
      } catch (error) {
        if ([400, 409, 413].includes(error.status)) {
          reconcileOutgoing(state, request, false)
          if (request.payload.op === 'send') state.rejected.push(request)
          saveLocal(state)
          if (state.id === selected) {
            if (error.status === 409) notify('This item changed before your action was submitted. Review the latest version. Drafts are kept.')
            else if (error.status === 413) notify('This submission was too large. Recover your draft and send it in smaller parts.')
            else notify(error.message)
          }
          if (error.status === 409) {
            if (state.id === selected) clearSelectedPassage()
            try {
              await loadSession(state.id, true)
            } catch (refreshError) {
              if (state.id === selected) connectionError(refreshError)
            }
          }
        } else {
          if (state.id === selected) {
            connectionError(error)
            notify('Submission could not be confirmed. Your text is retained. Use Retry submission to check again.')
          }
          break
        }
        continue
      }
      reconcileOutgoing(state, request, true)
      saveLocal(state)
      if (state.id === selected) notify()
      try {
        const resolved = ['ack', 'answer'].includes(request.payload.op)
        await loadSession(state.id, resolved && !selectionTarget && !editingSelection)
      } catch (error) {
        if (state.id === selected) {
          connectionError(error)
          notify('Submitted. The conversation could not refresh yet.')
        }
      }
    }
  } finally {
    state.sending = false
    if (state.id === selected) {
      renderPrimaryComposer(state)
      renderDraftTray(state)
      updateDraftMarks(state)
      applyPending()
    }
    renderTabs()
  }
}

function keepEditing(state) {
  const edit = state.editing
  if (!edit) return
  if (edit.body.trim()) {
    const noteIndex = state.notes.findIndex((note) => note.key === edit.key)
    if (noteIndex < 0) state.notes.push(edit)
    else state.notes[noteIndex] = edit
  }
  state.editing = null
  editingSelection = null
  saveLocal(state)
  renderComposer(state)
  updateDraftMarks(state)
  applyPending()
}
function discardEditing(state) {
  if (state.editing) state.notes = state.notes.filter(({key}) => key !== state.editing.key)
  state.editing = null
  editingSelection = null
  saveLocal(state)
  renderComposer(state)
  updateDraftMarks(state)
  applyPending()
}
function editReply(state, note) {
  keepEditing(state)
  state.notes = state.notes.filter(({key}) => key !== note.key)
  state.editing = {...note}
  editingSelection = note.scope
  saveLocal(state)
  renderComposer(state)
  updateDraftMarks(state)
  $('#annotation textarea').focus()
}
function beginSelectionReply(scope) {
  const state = active()
  clearSelectedPassage()
  editReply(state, {key: requestId(), scope: {...scope, started: scope.started ?? state.cursor}, body: ''})
}
function attach(item) {
  const state = active()
  state.composer.target = {id: item.id, revision: item.revision, start: null, end: null, quote: item.body, started: state.cursor}
  state.composer.started ??= state.cursor
  saveLocal(state)
  renderComposer(state)
  message.focus()
}
function selectedParagraph(node, start, end) {
  const from = start === undefined ? 0 : start
  const to = end === undefined ? node.textContent.length : end
  return {id: node.dataset.targetId, revision: Number(node.dataset.targetRevision), start: from, end: to,
    quote: node.textContent.slice(from, to), started: active().cursor}
}
function showSelection(target) {
  const state = active()
  selectionTarget = target
  const item = state.current.find(({id, revision}) => id === target.id && revision === target.revision)
  selectionTools.replaceChildren(
    element('blockquote', target.quote, 'quoted'),
    button('Reply to selection', () => beginSelectionReply(target)),
  )
  if (item) {
    const marked = covered(item.body, item.marks || [], target.start, target.end)
    selectionTools.append(button(marked ? 'Mark unread' : 'Mark read', () => {
      queueOutgoing(state, {...target, op: marked ? 'unread' : 'read'})
      clearSelectedPassage()
      applyPending()
    }))
  }
  selectionTools.append(button('Clear selection', () => {
    clearSelectedPassage()
    applyPending()
  }, 'quiet'))
  selectionTools.hidden = false
}
function pickPassage(node) {
  const segments = paragraphRanges(node.textContent)
  if (segments.length <= 1) {
    showSelection(selectedParagraph(node))
    selectionTools.querySelector('button').focus()
    return
  }
  const label = element('label', 'Choose a passage')
  const select = element('select')
  for (const [index, range] of segments.entries()) {
    const excerpt = node.textContent.slice(range.start, range.end).trim().replace(/\s+/g, ' ').slice(0, 65)
    const option = element('option', index + 1 + '. ' + excerpt)
    option.value = index
    select.append(option)
  }
  label.append(select)
  selectionTarget = selectedParagraph(node)
  selectionTools.replaceChildren(label, button('Choose', () => {
    const range = segments[Number(select.value)]
    showSelection(selectedParagraph(node, range.start, range.end))
    selectionTools.querySelector('button').focus()
  }), button('Clear selection', () => {
    clearSelectedPassage()
    applyPending()
  }, 'quiet'))
  selectionTools.hidden = false
  select.focus()
}

function paragraphRanges(body) {
  const ranges = []
  for (const match of body.matchAll(/[^\n]+(?:\n(?!\n)[^\n]+)*/g)) {
    if (match[0].trim()) ranges.push({start: match.index, end: match.index + match[0].length})
  }
  return ranges
}
function unreadRanges(item) {
  return paragraphRanges(item.body).filter(({start, end}) => !covered(item.body, item.marks || [], start, end))
}
function nextUnread(state) {
  const ranges = state.current.flatMap((item) =>
    unreadRanges(item).map(({start, end}) => ({id: item.id, revision: item.revision, start, end})))
  if (!ranges.length) return
  const index = ranges.findIndex((range) => equal(range, state.unreadPosition))
  const target = ranges[(index + 1) % ranges.length]
  state.unreadPosition = target
  setView('current')
  const node = document.querySelector('#current [data-target-id="' + CSS.escape(target.id) +
    '"][data-target-revision="' + target.revision + '"]')
  if (!node) return
  node.scrollIntoView({block: 'nearest'})
  node.focus({preventScroll: true})
  const range = textRange(node, target.start, target.end)
  if (!range) return
  const selection = document.getSelection()
  selection.removeAllRanges()
  selection.addRange(range)
  showSelection({...target, quote: range.toString(), started: state.cursor})
  if (range.getBoundingClientRect().top < currentScroll.getBoundingClientRect().top ||
      range.getBoundingClientRect().bottom > currentScroll.getBoundingClientRect().bottom) {
    currentScroll.scrollTop += range.getBoundingClientRect().top - currentScroll.getBoundingClientRect().top - 20
  }
}
function textRange(node, start, finish) {
  const walk = document.createTreeWalker(node, NodeFilter.SHOW_TEXT)
  const range = document.createRange()
  let offset = 0
  let foundStart = false
  while (walk.nextNode()) {
    const end = offset + walk.currentNode.length
    if (!foundStart && end > start) {
      range.setStart(walk.currentNode, start - offset)
      foundStart = true
    }
    if (foundStart && end >= finish) {
      range.setEnd(walk.currentNode, finish - offset)
      return range
    }
    offset = end
  }
  return null
}
function openChanges() {
  const state = active()
  shownChanges = state.cursor
  const recent = state.index.changes.filter((event) => event.seq > state.caughtUp && event.seq <= shownChanges)
  const earlier = state.index.changes.filter((event) => event.seq <= state.caughtUp)
  const content = $('#changes-content')
  content.replaceChildren(...renderChanges(recent, state.index))
  if (!recent.length) content.append(element('p', 'No changes since you last caught up.', 'empty-content'))
  if (earlier.length) {
    const archived = element('details', '', 'prior')
    archived.append(element('summary', 'Earlier changes'), ...renderChanges(earlier, state.index))
    content.append(archived)
  }
  $('#catch-up').disabled = shownChanges <= state.caughtUp
  changesDialog.showModal()
}
function targeted(mark) {
  if (!mark) return []
  const query = '[data-target-id="' + CSS.escape(mark.id) + '"][data-target-revision="' + mark.revision + '"]'
  return document.querySelectorAll(query)
}
function updateDraftMarks(state) {
  for (const node of document.querySelectorAll('.has-draft')) node.classList.remove('has-draft')
  const draftScopes = [...state.notes.map((note) => note.scope), state.editing?.scope, state.composer.target]
  const canHighlight = typeof Highlight === 'function' && CSS.highlights
  const ranges = []
  for (const mark of draftScopes) {
    for (const node of targeted(mark)) {
      const range = canHighlight && textRange(node, mark.start ?? 0, mark.end ?? node.textContent.length)
      if (range) ranges.push(range)
      else node.classList.add('has-draft')
    }
  }
  if (canHighlight) CSS.highlights.set('draft-replies', new Highlight(...ranges))
}
function storeOtherDraft(state, item, body) {
  const key = versionKey(item.id, item.revision)
  if (body) {
    const question = {id: item.id, revision: item.revision, body: item.body, options: item.options, recommended: item.recommended}
    state.other[key] = {body, question, started: state.other[key]?.started ?? state.cursor}
  } else delete state.other[key]
}
function otherDraft(item, body) {
  const state = active()
  if (body === undefined) return state.other[versionKey(item.id, item.revision)]?.body || ''
  storeOtherDraft(state, item, body)
  saveLocal(state)
}
const controls = {
  attach, pickPassage, otherDraft,
  ack: (item) => queueOutgoing(active(), {op: 'ack', id: item.id, revision: item.revision}),
  answer(item, response) {
    const state = active()
    const key = versionKey(item.id, item.revision)
    const draft = Object.hasOwn(response, 'body') ? state.other[key] : null
    queueOutgoing(state, {
      op: 'answer', id: item.id, revision: item.revision, ...response,
      started: draft?.started ?? state.cursor,
    }, {other: draft ? {key, body: draft.body} : null})
  },
}

$('#pair-form').addEventListener('submit', (event) => {
  event.preventDefault()
  token = $('#token').value.trim()
  sessionStorage.setItem(tokenKey, token)
  $('#token').value = ''
  refresh()
})
$('#message-form').addEventListener('submit', (event) => {
  event.preventDefault()
  if (active()) sendMessage(active())
})
message.addEventListener('input', () => {
  const state = active()
  if (!state) return
  state.composer.body = message.value
  state.composer.started = state.composer.body || state.composer.target ? state.composer.started ?? state.cursor : null
  saveLocal(state)
})
message.addEventListener('keydown', (event) => {
  if (event.key === 'Enter' && (event.ctrlKey || event.metaKey) && !event.isComposing) {
    event.preventDefault()
    sendMessage(active())
  }
})
document.addEventListener('selectionchange', () => {
  const state = active()
  if (!state) return
  const selectedText = document.getSelection()
  if (!selectedText?.rangeCount || selectedText.isCollapsed) {
    if (selectionTarget?.native && !document.activeElement?.closest('#selection-tools')) {
      selectionTarget = null
      selectionTools.hidden = true
      applyPending()
    }
    return
  }
  const range = selectedText.getRangeAt(0)
  const start = range.startContainer.nodeType === Node.ELEMENT_NODE ? range.startContainer : range.startContainer.parentElement
  const node = start.closest('.passage[data-target-id]')
  if (!node) return
  const selected = selectionIn(node, range)
  if (selected && !equal(selected, selectionTarget?.native ? {
    id: selectionTarget.id, revision: selectionTarget.revision, start: selectionTarget.start, end: selectionTarget.end,
    quote: selectionTarget.quote,
  } : null)) showSelection({...selected, native: true, started: state.cursor})
})
document.addEventListener('pointerdown', (event) => {
  if (event.target.closest('.passage[data-target-id]')) draggingPassage = true
  if (event.target.closest('#selection-tools button') && event.pointerType === 'mouse') event.preventDefault()
})
document.addEventListener('pointerup', () => {
  draggingPassage = false
  setTimeout(() => applyPending(), 0)
})
document.addEventListener('pointercancel', () => {
  draggingPassage = false
  setTimeout(() => applyPending(), 0)
})
document.addEventListener('focusout', () => setTimeout(() => applyPending(), 0))
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && selectionTarget && !changesDialog.open) {
    clearSelectedPassage()
    applyPending()
  }
})
$('#apply-update').addEventListener('click', () => {
  clearSelectedPassage()
  applyPending(true)
})
$('#show-current').addEventListener('click', () => setView('current'))
$('#show-history').addEventListener('click', () => setView('history'))
$('#latest').addEventListener('click', () => restoreAnchor(historyScroll, null, true))
historyScroll.addEventListener('scroll', updateHistoryJump, {passive: true})
$('#next-unread').addEventListener('click', () => nextUnread(active()))
$('#show-changes').addEventListener('click', openChanges)
$('#catch-up').addEventListener('click', () => {
  changesDialog.close()
  queueOutgoing(active(), {op: 'catchup', through: shownChanges})
})
changesDialog.addEventListener('close', () => applyPending())
document.addEventListener('visibilitychange', () => {
  if (!document.hidden) refresh()
})
window.addEventListener('online', refresh)
setInterval(() => {
  if (!document.hidden) refresh()
}, 1500)

if (token) refresh()
else {
  $('#pairing').hidden = false
  $('#connection').textContent = 'Pairing needed'
}
