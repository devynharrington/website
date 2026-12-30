// On phones the full contents list would push the opening below the first screen.
const mobileContents = document.querySelector('details.toc')
if (mobileContents) mobileContents.open = false

// Keep the site's existing dialogs and add a native-size view for the UI labels.
for (const dialog of document.querySelectorAll('.article-content .lab-product-image__dialog')) {
  const image = dialog.querySelector('img')
  const panel = image.parentElement
  const viewport = document.createElement('div')
  viewport.className = 'figure-viewport'
  viewport.tabIndex = 0
  viewport.setAttribute('role', 'region')
  viewport.setAttribute('aria-label', 'Screenshot')
  panel.append(viewport)
  viewport.append(image)

  const button = document.createElement('button')
  button.type = 'button'
  button.className = 'figure-zoom'
  button.textContent = 'Actual size'
  panel.prepend(button)

  function setZoom(zoomed) {
    viewport.classList.toggle('actual-size', zoomed)
    button.textContent = zoomed ? 'Fit to screen' : 'Actual size'
    viewport.scrollTo(0, 0)
  }
  const toggleZoom = () => setZoom(!viewport.classList.contains('actual-size'))
  button.addEventListener('click', toggleZoom)
  image.addEventListener('click', toggleZoom)
  dialog.addEventListener('close', () => setZoom(false))
}
