// static/js/script.js
document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const preview = document.getElementById('file-preview');
    const ocrResult = document.getElementById('ocr-result');

    // Highlight drop zone when dragging file
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, e => {
            e.preventDefault();
            e.stopPropagation();
            dropZone.classList.add('dragover');
        });
    });

    // Remove highlight on drag leave
    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, e => {
            e.preventDefault();
            e.stopPropagation();
            dropZone.classList.remove('dragover');
        });
    });

    // Handle drop
    dropZone.addEventListener('drop', e => {
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            showPreview(files[0]);
        }
    });

    // Handle click on drop zone
    dropZone.addEventListener('click', () => fileInput.click());

    // Show preview on file input change
    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) {
            showPreview(fileInput.files[0]);
        }
    });

    function showPreview(file) {
        preview.innerHTML = '';
        if (file.type.startsWith('image/')) {
            const reader = new FileReader();
            reader.onload = e => {
                const img = document.createElement('img');
                img.src = e.target.result;
                preview.appendChild(img);
            };
            reader.readAsDataURL(file);
        } else {
            const p = document.createElement('p');
            p.textContent = "📄 Fichier sélectionné : " + file.name;
            preview.appendChild(p);
        }
    }

    // Animation: show OCR result smoothly if available
    if (ocrResult && ocrResult.innerText.trim().length > 0) {
        ocrResult.style.display = 'block';
        ocrResult.classList.add('fade-in');
    }
});
