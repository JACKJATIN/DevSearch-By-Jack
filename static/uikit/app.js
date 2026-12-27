// Invoke Functions Call on Document Loaded
document.addEventListener('DOMContentLoaded', function () {
  if (window.hljs) {
    window.hljs.highlightAll();
  }
});


document.querySelectorAll('.alert').forEach((alertWrapper) => {
  const alertClose = alertWrapper.querySelector('.alert__close')
  if (alertClose) {
    alertClose.addEventListener('click', () => {
      alertWrapper.remove()
    })
  }
})
