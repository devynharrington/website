// This walkthrough keeps its UI captures and local audit reports in one sequence.
(() => {
  const toc = document.querySelector('details.toc')
  if (toc) toc.open = false
  const shots = [...document.querySelectorAll('.ms-shot')].sort((a, b) => a.dataset.seq - b.dataset.seq)
  if (!shots.length || !window.HTMLDialogElement?.prototype.showModal) return

  const dialog = document.createElement('dialog')
  dialog.className = 'ms-view'
  dialog.setAttribute('aria-label', 'Home lab build gallery')
  dialog.innerHTML = `
    <div class="ms-panel">
      <div class="ms-bar">
        <button type="button" aria-label="Previous image" data-back>←</button>
        <span class="ms-count"></span>
        <button type="button" aria-label="Next image" data-next>→</button>
        <button type="button" data-zoom>Actual size</button>
        <button type="button" data-close autofocus>Close</button>
      </div>
      <div class="ms-frame" tabindex="0" role="region" aria-label="Image viewport">
        <img class="nozoom" alt="">
      </div>
      <p aria-live="polite"></p>
    </div>`
  document.body.append(dialog)
  const el = sel => dialog.querySelector(sel)
  const viewport = el('.ms-frame')
  const zoom = el('[data-zoom]')
  const image = el('img')
  let index
  function size(actual) {
    viewport.classList.toggle('ms-actual', actual)
    zoom.textContent = actual ? 'Fit to screen' : 'Actual size'
    viewport.scrollTo(0, 0)
  }
  function show(i) {
    index = (i + shots.length) % shots.length
    const shot = shots[index]
    image.src = shot.querySelector('a').href
    image.alt = shot.querySelector('img').alt
    el('p').textContent = shot.querySelector('figcaption').textContent
    el('.ms-count').textContent = (index + 1) + ' / ' + shots.length
    size(false)
  }
  shots.forEach((shot, i) => {
    const link = shot.querySelector('a')
    link.setAttribute('aria-haspopup', 'dialog')
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
      event.preventDefault()
      show(i)
      dialog.showModal()
    })
  })
  el('[data-back]').onclick = () => show(index - 1)
  el('[data-next]').onclick = () => show(index + 1)
  el('[data-close]').onclick = () => dialog.close()
  zoom.onclick = image.onclick = () => size(!viewport.classList.contains('ms-actual'))
  dialog.addEventListener('click', e => { if (e.target === dialog) dialog.close() })
  dialog.addEventListener('keydown', e => {
    if (e.target === viewport && viewport.classList.contains('ms-actual')) return
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      e.preventDefault()
      show(index + (e.key === 'ArrowRight' ? 1 : -1))
    }
  })
})()
