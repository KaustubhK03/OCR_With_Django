const fileInput = document.getElementById('fileInput');
const welcomeText = document.getElementById('welcome-text');
const previewSection = document.getElementById('preview-section');
const previewImage = document.getElementById('preview-image');
let uploadedImagePath = null;


fileInput.addEventListener('change', function() {
    const file = this.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = function(e) {
            welcomeText.classList.add('d-none');
            previewSection.classList.remove('d-none');
            previewImage.src = e.target.result;
        };
        reader.readAsDataURL(file);
    } else {
        welcomeText.classList.remove('d-none');
        previewSection.classList.add('d-none');
    }
});

document.getElementById('processBtn').addEventListener('click', async function() {
    const file = fileInput.files[0];
    if (!file) {
        alert("Please upload an image first.");
        return;
    }
    // upload the image to the server
    const formData = new FormData();
    formData.append('image', file);
    const updateResponse = await fetch('/upload_image/', {method: 'POST', body: formData});
    const data = await updateResponse.json();

    if (data.error) {
        alert("Error uploading image: " + data.error);
        return;
    }

    uploadedImagePath = data.image_path;

    // unhide the modal and start websocket
    const modal = new bootstrap.Modal(document.getElementById('processingModal'));
    modal.show();

    const progressBar = document.getElementById('progress-bar');
    const progressText = document.getElementById('progress-text');
    const resultSection = document.getElementById('result-section');

    const socket = new WebSocket('ws://' + window.location.host + '/ws/ocr/');

    socket.onopen = () => {
        socket.send(JSON.stringify({ image_path: uploadedImagePath }));
    };
    // make a progress bar to show processing status
    socket.onmessage = function(event) {
        const data = JSON.parse(event.data);
        if (data.message) {
            progressBar.style.width = data.progress + '%';
            progressText.textContent = data.message;
        }

        if (data.result) {
            modal.hide();
            resultSection.classList.remove('d-none');
            document.getElementById('extracted-text').textContent = data.result.join('\n');
        }
        if (data.pan_card_number) {
            document.getElementById('pan-card-number').classList.remove('d-none');
            document.getElementById('aadhaar-number').classList.add('d-none');
            document.getElementById('pan-card-number').querySelector('span').textContent = data.pan_card_number;
        }
        if (data.Aadhaar_Number) {
            document.getElementById('aadhaar-number').classList.remove('d-none');
            document.getElementById('pan-card-number').classList.add('d-none');
            document.getElementById('aadhaar-number').querySelector('span').textContent = data.Aadhaar_Number;
        }
    }
});

