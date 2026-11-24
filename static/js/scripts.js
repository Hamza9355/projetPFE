document.addEventListener('DOMContentLoaded', function () {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const form = document.getElementById('upload-form');
    const filePreview = document.getElementById('file-preview');
    const ocrResult = document.getElementById('ocr-result');

    // Drag events
    ['dragenter', 'dragover'].forEach(event => {
        dropZone.addEventListener(event, e => {
            e.preventDefault();
            dropZone.classList.add('dragover');
        });
    });

    ['dragleave', 'drop'].forEach(event => {
        dropZone.addEventListener(event, e => {
            e.preventDefault();
            dropZone.classList.remove('dragover');
        });
    });

    // Drop handler
    dropZone.addEventListener('drop', e => {
        const file = e.dataTransfer.files[0];
        fileInput.files = e.dataTransfer.files;
        previewFile(file);
    });

    // Click opens file dialog
    dropZone.addEventListener('click', () => fileInput.click());

    // File selection
    fileInput.addEventListener('change', () => {
        previewFile(fileInput.files[0]);
    });

    // Form submit (AJAX)
    form.addEventListener('submit', e => {
        e.preventDefault();

        const formData = new FormData(form);
        fetch(form.action || '', {
            method: 'POST',
            body: formData
        })
        .then(res => res.json())
        .then(data => {
            ocrResult.style.display = 'block';
            ocrResult.innerText = data.text || "Aucun texte détecté.";
        })
        .catch(err => {
            ocrResult.style.display = 'block';
            ocrResult.innerText = "Erreur lors de l'extraction OCR.";
            console.error(err);
        });
    });

    function previewFile(file) {
        if (file && file.type.startsWith('image/')) {
            const reader = new FileReader();
            reader.onload = e => {
                filePreview.innerHTML = `<img src="${e.target.result}" alt="Aperçu du fichier">`;
            };
            reader.readAsDataURL(file);
        } else {
            filePreview.innerHTML = '';
        }
    }
});


