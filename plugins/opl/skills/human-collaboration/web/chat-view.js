export const $ = (selector) => document.querySelector(selector)
export function element(tag, text, className) {
  const node = document.createElement(tag)
  if (text) node.textContent = text
  if (className) node.className = className
  return node
}
export function button(label, activate, className) {
  const control = element('button', label, className)
  control.type = 'button'
  control.addEventListener('click', activate)
  return control
}
export function labeledInput(tag, label, value = '') {
  const input = element(tag)
  input.setAttribute('aria-label', label)
  input.value = value
  return input
}
const shortDate = new Intl.DateTimeFormat(undefined, {hour: 'numeric', minute: '2-digit'})
const longDate = new Intl.DateTimeFormat(undefined, {dateStyle: 'medium', timeStyle: 'short'})
function time(value) {
  const date = new Date(value)
  const node = element('time', shortDate.format(date))
  node.dateTime = date.toISOString()
  node.title = longDate.format(date)
  return node
}
export function reviewUrl(guid, session, review) {
  const query = new URLSearchParams({guid, session: session.id})
  if (review) {
    query.set('workspace', session.workspace_id || session.id.split('/')[0])
    query.set('item', review.id)
    query.set('revision', review.revision)
  }
  return '/reviews?' + query
}

export function versionKey(id, revision) {
  return JSON.stringify([id, revision])
}
export function isActivity(event) {
  return ['say', 'send', 'publish', 'revise', 'withdraw', 'ack', 'answer'].includes(event.op)
}
export function isChange(event) {
  return ['say', 'publish', 'revise', 'withdraw', 'answer'].includes(event.op)
}
export function historyEvent(event) {
  return ['say', 'send', 'ack', 'answer'].includes(event.op)
}
export function indexedEvents(events) {
  const versions = new Map()
  const replies = new Map()
  const deliveries = {retrieved: 0, address: 0}
  const activity = []
  const changes = []
  const transcript = []
  for (const event of events) {
    if (event.op === 'publish' || event.op === 'revise') {
      versions.set(versionKey(event.id, event.revision), event)
      versions.set(event.id, event)
    }
    if (event.op in deliveries) deliveries[event.op] = Math.max(deliveries[event.op], event.through)
    if (event.op === 'send') {
      for (const note of event.notes || []) {
        if (!replies.has(note.id)) replies.set(note.id, [])
        replies.get(note.id).push(note)
      }
    }
    if (isActivity(event)) activity.push(event)
    if (isChange(event)) changes.push(event)
    if (historyEvent(event)) transcript.push(event)
  }
  return {versions, replies, deliveries, activity, changes, transcript}
}

export function covered(body, marks, start, end) {
  const ranges = marks.filter((mark) => mark.end > start && mark.start < end).sort((a, b) => a.start - b.start)
  let cursor = start
  for (const mark of ranges) {
    if (mark.start > cursor && body.slice(cursor, mark.start).trim()) return false
    cursor = Math.max(cursor, mark.end)
    if (cursor >= end) return true
  }
  return !body.slice(cursor, end).trim()
}

function wordsWithChanges(body, previous) {
  if (previous === undefined || previous === body) return []
  const result = []
  // Retain unchanged lines and a common prefix/suffix within a changed line.
  const previousLines = previous.split('\n')
  let offset = 0
  for (const [index, line] of body.split('\n').entries()) {
    const before = previousLines[index]
    if (before !== line && !previousLines.includes(line)) {
      let start = 0
      let end = line.length
      if (before !== undefined) {
        while (start < end && line[start] === before[start]) start++
        let priorEnd = before.length
        while (end > start && priorEnd > start && line[end - 1] === before[priorEnd - 1]) {
          end--
          priorEnd--
        }
      }
      if (end > start) result.push({start: offset + start, end: offset + end})
    }
    offset += line.length + 1
  }
  return result
}

export function passage(body, target, {marks = [], changed = [], onTarget} = {}) {
  const node = element('p', '', 'passage')
  if (target) {
    node.dataset.targetId = target.id
    node.dataset.targetRevision = target.revision
    if (onTarget) {
      node.tabIndex = 0
      node.title = 'Select text to reply or press Shift+F10 to choose a passage'
      node.addEventListener('keydown', (event) => {
        if (event.key === 'ContextMenu' || (event.shiftKey && event.key === 'F10')) {
          event.preventDefault()
          onTarget(node)
        }
      })
    }
  }
  const breaks = new Set([0, body.length])
  for (const {start, end} of [...marks, ...changed]) {
    breaks.add(start)
    breaks.add(end)
  }
  const boundaries = [...breaks].sort((a, b) => a - b)
  for (let index = 1; index < boundaries.length; index++) {
    const start = boundaries[index - 1]
    const end = boundaries[index]
    const value = body.slice(start, end)
    const mark = marks.find((entry) => entry.start <= start && entry.end >= end)
    const differs = changed.some((entry) => entry.start < end && entry.end > start)
    if (mark || differs) {
      const classes = [mark && 'engaged', differs && !mark && 'new-content'].filter(Boolean).join(' ')
      const span = element('span', value, classes)
      if (mark) span.title = mark.kind === 'reply' ? 'Replied to' : 'Marked read'
      else span.title = 'Changed passage'
      node.append(span)
    } else node.append(document.createTextNode(value))
  }
  return node
}

function prior(version, onTarget, body) {
  const detail = element('details', '', 'prior')
  detail.append(element('summary', 'Previous version'), passage(version.body, version, {onTarget}))
  if (version.options?.length) detail.append(choiceSummary(version))
  if (body && body !== version.body) {
    detail.append(element('span', 'Current wording', 'state'), passage(body, null, {changed: wordsWithChanges(body, version.body)}))
  }
  return detail
}
function choiceSummary(version) {
  const list = element('ol', '', 'revision-options')
  version.options.forEach((label, index) => {
    list.append(element('li', label + (index === version.recommended ? ' · Recommended' : '')))
  })
  return list
}
function repliesBlock(notes) {
  const block = element('details', '', 'replies')
  block.append(element('summary', notes.length === 1 ? '1 reply' : notes.length + ' replies'))
  for (const note of notes) {
    block.append(element('blockquote', note.quote), element('p', note.body))
  }
  return block
}
function labelAndTime(label, at, status) {
  const header = element('div', '', 'entry-meta')
  header.append(element('strong', label))
  if (at) header.append(time(at))
  if (status) header.append(element('span', status, 'state'))
  return header
}
function tipReply(item, actions) {
  return button('Reply to item', () => actions.attach(item), 'quiet')
}
function deliveryStatus(event, index) {
  if (event.seq <= index.deliveries.address) return 'Addressed'
  if (event.seq <= index.deliveries.retrieved) return 'Retrieved by agent'
  return 'Received by service'
}

export function renderTranscript(events, index, actions) {
  const items = []
  for (const event of events) {
    const human = event.op === 'send'
    const article = element('article', '', human ? 'message human' : 'message')
    article.dataset.entry = 'event:' + event.seq
    if (event.op === 'say') {
      const target = {id: 'message:' + event.seq, revision: 1, body: event.body}
      article.append(labelAndTime('Agent', event.at), passage(event.body, target, {onTarget: actions.pickPassage}))
      article.append(tipReply(target, actions))
      const notes = index.replies.get(target.id)
      if (notes?.length) article.append(repliesBlock(notes))
    }
    if (event.op === 'send') {
      article.append(labelAndTime('You', event.at, deliveryStatus(event, index)))
      if (event.body) article.append(passage(event.body))
      const notes = event.notes || []
      if (notes.length) article.append(repliesBlock(notes))
    }
    if (event.op === 'ack' || event.op === 'answer') {
      const item = event.item || index.versions.get(versionKey(event.id, event.revision))
      if (!item) continue
      const status = event.op === 'ack' ? 'You acknowledged this' : 'You answered'
      article.append(labelAndTime('Agent', event.at, status), passage(item.body, item, {onTarget: actions.pickPassage}))
      if (event.op === 'answer') {
        const answer = element('div', '', 'reply-answer')
        answer.append(labelAndTime('You', null, deliveryStatus(event, index)),
          passage(event.answer || event.body || item.options[event.choice]))
        article.append(answer)
      }
      article.append(tipReply(item, actions))
      const notes = index.replies.get(item.id)
      if (notes?.length) article.append(repliesBlock(notes))
    }
    items.push(article)
  }
  return items
}

function question(item, actions) {
  const controls = element('div', '', 'options')
  item.options.forEach((choice, index) => {
    const control = button(index + 1 + '. ' + choice, () => actions.answer(item, {choice: index}))
    if (index === item.recommended) control.append(element('span', 'Recommended', 'option-recommendation'))
    controls.append(control)
  })
  const form = element('form', '', 'send-row other-answer')
  const input = labeledInput('input', 'Other answer', actions.otherDraft(item))
  input.placeholder = 'Other…'
  input.required = true
  input.addEventListener('input', () => actions.otherDraft(item, input.value))
  const submit = button('Send answer', () => {})
  submit.type = 'submit'
  form.addEventListener('submit', (event) => {
    event.preventDefault()
    if (input.value.trim()) actions.answer(item, {body: input.value.trim()})
  })
  form.append(input, submit)
  controls.append(form)
  return controls
}

export function renderCurrent(items, session, index, guid, caughtUp, actions) {
  const entries = (session.reviews || []).map((review) => {
    const article = element('article', '', 'review-link')
    article.dataset.entry = 'review:' + review.id
    const link = element('a', review.title)
    link.href = reviewUrl(guid, session, review)
    article.append(link, element('small', 'Review ↗'))
    return article
  })
  for (const item of items) {
    const article = element('article', '', 'current-item')
    article.dataset.itemId = item.id
    article.dataset.revision = item.revision
    article.dataset.entry = 'item:' + item.id
    const version = index.versions.get(versionKey(item.id, item.revision))
    const previous = index.versions.get(versionKey(item.id, item.revision - 1))
    const status = item.seq > caughtUp ? item.revision > 1 ? 'Updated' : 'New' : ''
    const header = labelAndTime(item.options.length ? 'Question' : 'Agent', version?.at)
    if (status) header.append(element('span', status, 'state changed'))
    article.append(header)
    article.append(passage(item.body, item, {
      marks: item.marks,
      changed: status === 'Updated' ? wordsWithChanges(item.body, previous?.body) : [],
      onTarget: actions.pickPassage,
    }))
    if (previous) article.append(prior(previous, actions.pickPassage))
    if (item.options.length) article.append(question(item, actions))
    const footer = element('div', '', 'item-actions')
    const passageCovered = covered(item.body, item.marks || [], 0, item.body.length)
    footer.append(tipReply(item, actions))
    if (passageCovered) footer.append(element('span', 'Passages covered', 'annotation-count'))
    if (!item.options.length) footer.append(button('Acknowledged', () => actions.ack(item), 'resolve'))
    article.append(footer)
    const notes = index.replies.get(item.id)
    if (notes?.length) article.append(repliesBlock(notes))
    entries.push(article)
  }
  return entries
}

export function renderChanges(events, index) {
  return events.map((event) => {
    const box = element('article', '', 'change-entry')
    const label = {say: 'Message', publish: 'New', revise: 'Revised', withdraw: 'Withdrawn', answer: 'Answered'}[event.op]
    box.append(element('h3', label))
    const version = event.item || index.versions.get(versionKey(event.id, event.revision)) || event
    if (version.body) {
      const previous = index.versions.get(versionKey(event.id, event.revision - 1))
      const changed = event.op === 'revise' ? wordsWithChanges(version.body, previous?.body) : []
      box.append(passage(version.body, null, {changed}))
      if (version.options?.length) box.append(choiceSummary(version))
      if (previous && event.op === 'revise') box.append(prior(previous, null, version.body))
      if (event.replaces?.length) {
        const details = element('details', '', 'prior')
        details.append(element('summary', 'What this replaced'))
        for (const reference of event.replaces) {
          const replaced = index.versions.get(versionKey(reference.id, reference.revision))
          if (replaced) details.append(passage(replaced.body))
        }
        if (details.childElementCount > 1) box.append(details)
      }
    }
    if (event.op === 'answer') box.append(passage(event.answer || event.body || version.options[event.choice]))
    return box
  })
}

export function selectionIn(node, range) {
  if (!node.contains(range.startContainer) || !node.contains(range.endContainer)) return null
  const before = range.cloneRange()
  before.selectNodeContents(node)
  before.setEnd(range.startContainer, range.startOffset)
  const start = before.toString().length
  const quote = range.toString()
  if (!quote.trim()) return null
  return {id: node.dataset.targetId, revision: Number(node.dataset.targetRevision), start, end: start + quote.length, quote}
}
