document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('generateForm');
    const labelChips = document.querySelectorAll('.label-chip');
    const selectedLabelInput = document.getElementById('selectedLabel');
    const submitBtn = document.getElementById('submitBtn');
    
    // Preview Elements
    const previewArea = document.getElementById('previewArea');
    const previewContent = document.getElementById('previewContent');
    const previewIcon = document.getElementById('previewIcon');
    const previewTitle = document.getElementById('previewTitle');
    const refineInput = document.getElementById('refineInput');
    const refineBtn = document.getElementById('refineBtn');
    const publishBtn = document.getElementById('publishBtn');

    // Result/Error Elements
    const resultArea = document.getElementById('resultArea');
    const errorArea = document.getElementById('errorArea');
    const noteTitle = document.getElementById('noteTitle');
    const noteLink = document.getElementById('noteLink');
    const errorMessage = document.getElementById('errorMessage');
    const configCheck = document.getElementById('configCheck');
    const configStatusText = document.getElementById('configStatus text');

    let currentDraft = null;

    // 1. Vérification au chargement
    fetch('/health')
        .then(res => res.json())
        .then(data => {
            if (data.status === 'ok') {
                configCheck.classList.add('ok');
                configStatusText.textContent = "Système prêt ✅";
            } else {
                configCheck.classList.add('error');
                configStatusText.textContent = "Erreur de configuration ⚠️";
            }
        });

    // 2. Sélection des étiquettes (Chips)
    labelChips.forEach(chip => {
        chip.addEventListener('click', () => {
            labelChips.forEach(c => c.classList.remove('selected'));
            chip.classList.add('selected');
            selectedLabelInput.value = chip.dataset.value;
        });
    });

    // 2b. Sélection du fichier & Feedback
    const fileInput = document.getElementById('attachment');
    const fileLabel = document.querySelector('.file-label');
    const fileNameSpan = document.querySelector('.file-name');

    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) {
            const fileName = fileInput.files[0].name;
            fileNameSpan.textContent = `Fichier prêt : ${fileName}`;
            fileLabel.classList.add('has-file');
        } else {
            fileNameSpan.textContent = "Joindre un document (PDF, Word, TXT)";
            fileLabel.classList.remove('has-file');
        }
    });

    const renderPreview = (draft) => {
        currentDraft = draft;
        previewIcon.value = draft.icon || '📝';
        previewTitle.value = draft.title || '';
        
        let html = `
            <p><strong>Résumé :</strong> ${draft.summary}</p>
            <h2>🎯 Objectifs</h2>
            <ul>${draft.objectives.map(o => `<li>${o}</li>`).join('')}</ul>
            <h2>🔧 Étapes</h2>
            ${draft.steps.map(s => `
                <div class="step-preview">
                    <h3>${s.title}</h3>
                    <p>${s.explanation}</p>
                    ${s.code ? `<pre><code>${s.code}</code></pre>` : ''}
                </div>
            `).join('')}
        `;
        previewContent.innerHTML = html;
        previewArea.classList.remove('hidden');
        previewArea.scrollIntoView({ behavior: 'smooth' });
    };

    // 3. Soumission initiale (Génération)
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const topic = document.getElementById('topic').value;
        const label = selectedLabelInput.value;
        const file = fileInput.files[0];

        if (!label) return alert("Veuillez sélectionner une étiquette !");

        submitBtn.disabled = true;
        submitBtn.querySelector('.loader-inline').style.display = 'block';
        
        try {
            const formData = new FormData();
            formData.append('topic', topic);
            formData.append('label', label);
            if (file) {
                formData.append('attachment', file);
            }

            const res = await fetch('/generate', {
                method: 'POST',
                // Pas de 'Content-Type' header pour laisser le navigateur le gérer avec Boundary
                body: formData
            });
            const data = await res.json();
            if (data.success) {
                renderPreview(data.draft);
                form.classList.add('hidden'); // On cache le formulaire initial
            } else {
                alert(data.error);
            }
        } catch (err) {
            alert("Erreur de connexion");
        } finally {
            submitBtn.disabled = false;
            submitBtn.querySelector('.loader-inline').style.display = 'none';
        }
    });

    // 4. Affinement
    refineBtn.addEventListener('click', async () => {
        const instruction = refineInput.value;
        if (!instruction) return;

        refineBtn.disabled = true;
        refineBtn.textContent = "Affinement...";

        try {
            const res = await fetch('/refine', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    draft: currentDraft, 
                    instruction, 
                    label: selectedLabelInput.value 
                })
            });
            const data = await res.json();
            if (data.success) {
                renderPreview(data.draft);
                refineInput.value = '';
            } else {
                alert(data.error);
            }
        } catch (err) {
            alert("Erreur");
        } finally {
            refineBtn.disabled = false;
            refineBtn.textContent = "Affiner";
        }
    });

    // 5. Publication Finale
    publishBtn.addEventListener('click', async () => {
        publishBtn.disabled = true;
        publishBtn.querySelector('.loader-inline').style.display = 'block';

        // Update draft with user edits on title/icon
        currentDraft.title = previewTitle.value;
        currentDraft.icon = previewIcon.value;

        try {
            const res = await fetch('/publish', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    draft: currentDraft, 
                    label: selectedLabelInput.value 
                })
            });
            const data = await res.json();
            if (data.success) {
                previewArea.classList.add('hidden');
                noteTitle.textContent = data.title;
                noteLink.href = data.url;
                resultArea.classList.remove('hidden');
            } else {
                alert(data.error);
            }
        } catch (err) {
            alert("Erreur");
        } finally {
            publishBtn.disabled = false;
            publishBtn.querySelector('.loader-inline').style.display = 'none';
        }
    });
});
