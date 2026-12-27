
//GET SEARCH FORM AND PAGE LINKS
let searchForm = document.getElementById('searchForm')
let pageLinks = document.getElementsByClassName('page-link')

document.querySelectorAll('img[data-fallback]').forEach((image) => {
    image.addEventListener('error', () => {
        const fallback = image.dataset.fallback
        if (fallback && image.src !== new URL(fallback, window.location.href).href) {
            image.src = fallback
        }
    }, { once: true })
})

//ENSURE SEARCH FORM EXISTS
if (searchForm) {
    for (let i = 0; pageLinks.length > i; i++) {
        pageLinks[i].addEventListener('click', function (e) {
            e.preventDefault()

            //GET THE DATA ATTRIBUTE
            let page = this.dataset.page

            //ADD HIDDEN SEARCH INPUT TO FORM
            searchForm.innerHTML += `<input value=${page} name="page" hidden/>`


            //SUBMIT FORM
            searchForm.submit()
        })
    }
}



document.querySelectorAll('.project-tag').forEach((tagButton) => {
    tagButton.addEventListener('click', async () => {
        tagButton.disabled = true
        try {
            const response = await fetch('/api/remove-tag/', {
                method: 'DELETE',
                headers: {
                    'Content-Type': 'application/json'
                },
                credentials: 'same-origin',
                body: JSON.stringify({
                    project: tagButton.dataset.project,
                    tag: tagButton.dataset.tag
                })
            })
            if (!response.ok) {
                throw new Error('The tag could not be removed.')
            }
            tagButton.remove()
        } catch (error) {
            tagButton.disabled = false
            tagButton.title = error.message
        }
    })
})
