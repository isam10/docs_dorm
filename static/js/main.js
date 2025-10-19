/**
 * Document Converter & Merger - Main JavaScript with Sidebar Navigation
 */

// Configuration
const MAX_FILE_SIZE = 200 * 1024 * 1024; // 200MB
const ALLOWED_TYPES = {
    'pdf-merge': ['.pdf', 'application/pdf'],
    'pdf-to-docx': ['.pdf', 'application/pdf'],
    'images-to-pdf': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', 'image/jpeg', 'image/png', 'image/gif', 'image/bmp', 'image/webp']
};

// Store files for each operation
const filesStore = {
    'pdf-merge': [],
    'pdf-to-docx': [],
    'images-to-pdf': []
};

/**
 * Initialize application
 */
document.addEventListener('DOMContentLoaded', function() {
    console.log('Document Converter initialized');
    initializeSidebarNavigation();
    initializeOperations();
    checkLibreOfficeStatus();
});

/**
 * Initialize sidebar navigation
 */
function initializeSidebarNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    
    navItems.forEach(item => {
        item.addEventListener('click', function() {
            const operation = this.dataset.operation;
            switchToOperation(operation);
        });
    });
}

/**
 * Switch to a different operation
 */
function switchToOperation(operation) {
    // Update nav items
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.remove('active');
    });
    document.querySelector(`[data-operation="${operation}"]`).classList.add('active');
    
    // Update sections
    document.querySelectorAll('.operation-section').forEach(section => {
        section.classList.remove('active');
    });
    document.getElementById(`${operation}-section`).classList.add('active');
    
    console.log(`Switched to operation: ${operation}`);
}

/**
 * Initialize all operations
 */
function initializeOperations() {
    const operations = ['pdf-merge', 'pdf-to-docx', 'images-to-pdf'];
    
    operations.forEach(operation => {
        const dropZone = document.getElementById(`${operation}-drop`);
        const fileInput = document.getElementById(`${operation}-input`);
        const button = document.getElementById(`${operation}-btn`);
        
        if (dropZone && fileInput && button) {
            // Special handling for images-to-pdf
            if (operation === 'images-to-pdf') {
                initializeImagesOperation();
            } else {
                // Standard drag and drop events
                dropZone.addEventListener('dragover', handleDragOver);
                dropZone.addEventListener('dragleave', handleDragLeave);
                dropZone.addEventListener('drop', (e) => handleDrop(e, operation));
                
                // Click to open file picker - only on drop zone, not on label/button
                dropZone.addEventListener('click', (e) => {
                    // Don't trigger if clicking on the label or button inside
                    if (!e.target.closest('.file-input-label') && !e.target.closest('.btn')) {
                        fileInput.click();
                    }
                });
                
                // File input change
                fileInput.addEventListener('change', (e) => handleFileSelect(e, operation));
                
                // Button click
                button.addEventListener('click', () => handleSubmit(operation));
            }
        }
    });
    
    console.log('Operations initialized');
}

/**
 * Check LibreOffice status
 */
async function checkLibreOfficeStatus() {
    try {
        const response = await fetch('/check-libreoffice');
        const data = await response.json();
        
        if (!data.installed) {
            const section = document.getElementById('docx-to-pdf-section');
            const card = section.querySelector('.content-card');
            const warning = document.createElement('div');
            warning.className = 'result-container result-error';
            warning.style.display = 'block';
            warning.style.marginBottom = '1.5rem';
            warning.innerHTML = `
                <p class="result-message">⚠️ LibreOffice Not Installed</p>
                <p style="font-size: 0.875rem; color: #64748b; text-align: center; margin-top: 0.5rem;">
                    DOCX to PDF conversion requires LibreOffice. Please install it from libreoffice.org
                </p>
            `;
            card.insertBefore(warning, card.firstChild);
        }
    } catch (error) {
        console.error('Error checking LibreOffice:', error);
    }
}

/**
 * Initialize images-to-pdf operation with drag-and-drop ordering
 */
function initializeImagesOperation() {
    const dropZone = document.getElementById('images-to-pdf-drop');
    const fileInput = document.getElementById('images-to-pdf-input');
    const button = document.getElementById('images-to-pdf-btn');
    const previewContainer = document.getElementById('images-to-pdf-preview');
    
    // Drag and drop events for file upload
    dropZone.addEventListener('dragover', handleDragOver);
    dropZone.addEventListener('dragleave', handleDragLeave);
    dropZone.addEventListener('drop', (e) => handleDrop(e, 'images-to-pdf'));
    
    // Click to open file picker - only on drop zone, not on label/button
    dropZone.addEventListener('click', (e) => {
        // Don't trigger if clicking on the label or button inside
        if (!e.target.closest('.file-input-label') && !e.target.closest('.btn')) {
            fileInput.click();
        }
    });
    
    // File input change
    fileInput.addEventListener('change', (e) => handleFileSelect(e, 'images-to-pdf'));
    
    // Button click
    button.addEventListener('click', () => handleSubmit('images-to-pdf'));
    
    console.log('Images-to-PDF operation initialized with drag-and-drop ordering');
}

/**
 * Add image files and display previews
 */
function addImageFiles(files) {
    const allowedExtensions = ALLOWED_TYPES['images-to-pdf'];
    
    hideResult('images-to-pdf');
    
    for (const file of files) {
        // Validate file type
        const fileExtension = '.' + file.name.split('.').pop().toLowerCase();
        const isValidType = allowedExtensions.some(type => 
            type === fileExtension || type === file.type
        );
        
        if (!isValidType) {
            showError('images-to-pdf', `Invalid file type: ${file.name}. Please upload image files only (JPG, PNG, GIF, BMP, WEBP).`);
            continue;
        }
        
        // Validate file size
        if (file.size > MAX_FILE_SIZE) {
            showError('images-to-pdf', `File too large: ${file.name}. Maximum size is 200MB.`);
            continue;
        }
        
        filesStore['images-to-pdf'].push(file);
    }
    
    console.log(`Total images:`, filesStore['images-to-pdf'].length);
    updateImagePreviews();
    updateButton('images-to-pdf');
}

/**
 * Update image previews with drag-and-drop ordering
 */
function updateImagePreviews() {
    const previewContainer = document.getElementById('images-to-pdf-preview');
    const orderingHint = document.getElementById('images-ordering-hint');
    const files = filesStore['images-to-pdf'];
    
    if (files.length === 0) {
        previewContainer.innerHTML = '';
        if (orderingHint) orderingHint.style.display = 'none';
        return;
    }
    
    // Show ordering hint when images are present
    if (orderingHint && files.length > 1) {
        orderingHint.style.display = 'block';
    }
    
    previewContainer.innerHTML = '';
    
    // Process files in order and maintain correct sequence
    const loadPromises = files.map((file, index) => {
        return new Promise((resolve) => {
            const reader = new FileReader();
            
            reader.onload = function(e) {
                const previewItem = document.createElement('div');
                previewItem.className = 'image-preview-item';
                previewItem.draggable = true;
                previewItem.dataset.index = index;
                previewItem.dataset.filename = file.name; // Store filename for debugging
                
                previewItem.innerHTML = `
                    <img src="${e.target.result}" alt="${escapeHtml(file.name)}">
                    <div class="image-preview-order">${index + 1}</div>
                    <button class="image-preview-remove" onclick="removeImageFile(${index})" title="Remove">×</button>
                    <div class="image-preview-name">${escapeHtml(file.name)}</div>
                `;
                
                // Drag events for reordering
                previewItem.addEventListener('dragstart', handleImageDragStart);
                previewItem.addEventListener('dragend', handleImageDragEnd);
                previewItem.addEventListener('dragover', handleImageDragOver);
                previewItem.addEventListener('drop', handleImageDrop);
                
                resolve({ index, element: previewItem });
            };
            
            reader.readAsDataURL(file);
        });
    });
    
    // Wait for all images to load, then add them in correct order
    Promise.all(loadPromises).then(results => {
        // Sort by index to ensure correct order
        results.sort((a, b) => a.index - b.index);
        
        // Append in correct order
        results.forEach(result => {
            previewContainer.appendChild(result.element);
        });
        
        console.log('Image previews updated. Order:', files.map((f, i) => `${i + 1}. ${f.name}`).join(', '));
    });
}

let draggedImageIndex = null;
let draggedImageElement = null;

/**
 * Handle image drag start
 */
function handleImageDragStart(e) {
    draggedImageIndex = parseInt(e.currentTarget.dataset.index);
    draggedImageElement = e.currentTarget;
    e.currentTarget.classList.add('dragging');
    e.dataTransfer.effectAllowed = 'move';
    e.dataTransfer.setData('text/html', e.currentTarget.innerHTML);
    console.log(`Drag started from index: ${draggedImageIndex}`);
}

/**
 * Handle image drag end
 */
function handleImageDragEnd(e) {
    e.currentTarget.classList.remove('dragging');
    
    // Remove drag-over class from all items
    document.querySelectorAll('.image-preview-item').forEach(item => {
        item.classList.remove('drag-over');
    });
    
    console.log('Drag ended');
    
    // Reset after a small delay to ensure drop completes first
    setTimeout(() => {
        draggedImageIndex = null;
        draggedImageElement = null;
    }, 50);
}

/**
 * Handle image drag over
 */
function handleImageDragOver(e) {
    if (e.preventDefault) {
        e.preventDefault();
    }
    
    e.dataTransfer.dropEffect = 'move';
    
    const item = e.currentTarget;
    if (item.classList.contains('image-preview-item') && item !== draggedImageElement) {
        // Remove drag-over from all items first
        document.querySelectorAll('.image-preview-item').forEach(el => {
            if (el !== item) el.classList.remove('drag-over');
        });
        item.classList.add('drag-over');
    }
    
    return false;
}

/**
 * Handle image drop for reordering
 */
function handleImageDrop(e) {
    if (e.stopPropagation) {
        e.stopPropagation();
    }
    
    e.preventDefault();
    
    const dropTarget = e.currentTarget;
    const dropIndex = parseInt(dropTarget.dataset.index);
    
    console.log(`[DROP] Target index: ${dropIndex}, Dragged index: ${draggedImageIndex}`);
    
    // Make sure we have valid indices and they're different
    if (draggedImageIndex === null || draggedImageIndex === dropIndex || isNaN(dropIndex) || isNaN(draggedImageIndex)) {
        console.log('[DROP] Invalid drop - same position or invalid indices');
        dropTarget.classList.remove('drag-over');
        return false;
    }
    
    // Get current files array
    const files = filesStore['images-to-pdf'];
    
    // Verify indices are within bounds
    if (draggedImageIndex < 0 || draggedImageIndex >= files.length || dropIndex < 0 || dropIndex >= files.length) {
        console.log('[DROP] Invalid drop - indices out of bounds');
        dropTarget.classList.remove('drag-over');
        return false;
    }
    
    console.log(`[SWAP] Swapping position ${draggedImageIndex + 1} (${files[draggedImageIndex].name}) with position ${dropIndex + 1} (${files[dropIndex].name})`);
    
    // Perform the swap
    const temp = files[draggedImageIndex];
    files[draggedImageIndex] = files[dropIndex];
    files[dropIndex] = temp;
    
    // Update the store
    filesStore['images-to-pdf'] = files;
    
    console.log('[SWAP] Complete. New order:', files.map((f, i) => `${i + 1}:${f.name}`).join(' | '));
    
    // Update the UI
    updateImagePreviews();
    
    // Remove drag-over class
    dropTarget.classList.remove('drag-over');
    
    return false;
}

/**
 * Remove image file
 */
function removeImageFile(index) {
    filesStore['images-to-pdf'].splice(index, 1);
    console.log(`Removed image at index ${index}`);
    updateImagePreviews();
    updateButton('images-to-pdf');
    hideResult('images-to-pdf');
}

// PDF File Drag and Drop for Reordering
let draggedFileIndex = null;
let draggedFileElement = null;
let draggedFileOperation = null;

/**
 * Handle file item drag start
 */
function handleFileDragStart(e) {
    draggedFileIndex = parseInt(e.currentTarget.dataset.index);
    draggedFileElement = e.currentTarget;
    draggedFileOperation = e.currentTarget.dataset.operation;
    e.currentTarget.classList.add('dragging');
    e.dataTransfer.effectAllowed = 'move';
    e.dataTransfer.setData('text/html', e.currentTarget.innerHTML);
    console.log(`[FILE DRAG] Started from index: ${draggedFileIndex} in ${draggedFileOperation}`);
}

/**
 * Handle file item drag end
 */
function handleFileDragEnd(e) {
    e.currentTarget.classList.remove('dragging');
    
    // Remove drag-over class from all items
    document.querySelectorAll('.file-item').forEach(item => {
        item.classList.remove('drag-over');
    });
    
    console.log('[FILE DRAG] Ended');
    
    // Reset after a small delay
    setTimeout(() => {
        draggedFileIndex = null;
        draggedFileElement = null;
        draggedFileOperation = null;
    }, 50);
}

/**
 * Handle file item drag over
 */
function handleFileDragOver(e) {
    if (e.preventDefault) {
        e.preventDefault();
    }
    
    e.dataTransfer.dropEffect = 'move';
    
    const item = e.currentTarget;
    if (item.classList.contains('file-item') && item !== draggedFileElement) {
        // Remove drag-over from all items first
        document.querySelectorAll('.file-item').forEach(el => {
            if (el !== item) el.classList.remove('drag-over');
        });
        item.classList.add('drag-over');
    }
    
    return false;
}

/**
 * Handle file item drop for reordering
 */
function handleFileDrop(e) {
    if (e.stopPropagation) {
        e.stopPropagation();
    }
    
    e.preventDefault();
    
    const dropTarget = e.currentTarget;
    const dropIndex = parseInt(dropTarget.dataset.index);
    const dropOperation = dropTarget.dataset.operation;
    
    console.log(`[FILE DROP] Target index: ${dropIndex}, Dragged index: ${draggedFileIndex}, Operation: ${dropOperation}`);
    
    // Make sure we're in the same operation
    if (draggedFileOperation !== dropOperation) {
        console.log('[FILE DROP] Different operations - ignoring');
        dropTarget.classList.remove('drag-over');
        return false;
    }
    
    // Make sure we have valid indices and they're different
    if (draggedFileIndex === null || draggedFileIndex === dropIndex || isNaN(dropIndex) || isNaN(draggedFileIndex)) {
        console.log('[FILE DROP] Invalid drop - same position or invalid indices');
        dropTarget.classList.remove('drag-over');
        return false;
    }
    
    // Get current files array
    const files = filesStore[dropOperation];
    
    // Verify indices are within bounds
    if (draggedFileIndex < 0 || draggedFileIndex >= files.length || dropIndex < 0 || dropIndex >= files.length) {
        console.log('[FILE DROP] Invalid drop - indices out of bounds');
        dropTarget.classList.remove('drag-over');
        return false;
    }
    
    console.log(`[FILE SWAP] Swapping position ${draggedFileIndex + 1} (${files[draggedFileIndex].name}) with position ${dropIndex + 1} (${files[dropIndex].name})`);
    
    // Perform the swap
    const temp = files[draggedFileIndex];
    files[draggedFileIndex] = files[dropIndex];
    files[dropIndex] = temp;
    
    // Update the store
    filesStore[dropOperation] = files;
    
    console.log('[FILE SWAP] Complete. New order:', files.map((f, i) => `${i + 1}:${f.name}`).join(' | '));
    
    // Update the UI
    updateFileList(dropOperation);
    
    // Remove drag-over class
    dropTarget.classList.remove('drag-over');
    
    return false;
}

/**
 * Handle drag over
 */
function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    e.currentTarget.classList.add('drag-over');
}

/**
 * Handle drag leave
 */
function handleDragLeave(e) {
    e.preventDefault();
    e.stopPropagation();
    e.currentTarget.classList.remove('drag-over');
}

/**
 * Handle drop
 */
function handleDrop(e, operation) {
    e.preventDefault();
    e.stopPropagation();
    e.currentTarget.classList.remove('drag-over');
    
    const files = Array.from(e.dataTransfer.files);
    console.log(`Dropped ${files.length} files for ${operation}`);
    addFiles(files, operation);
}

/**
 * Handle file select
 */
function handleFileSelect(e, operation) {
    const files = Array.from(e.target.files);
    console.log(`Selected ${files.length} files for ${operation}`);
    addFiles(files, operation);
}

/**
 * Add files to operation
 */
function addFiles(files, operation) {
    // Special handling for images-to-pdf
    if (operation === 'images-to-pdf') {
        addImageFiles(files);
        return;
    }
    
    const allowedExtensions = ALLOWED_TYPES[operation];
    const isMerge = operation.includes('merge');
    
    hideResult(operation);
    
    for (const file of files) {
        // Validate file type
        const fileExtension = '.' + file.name.split('.').pop().toLowerCase();
        const isValidType = allowedExtensions.some(type => 
            type === fileExtension || type === file.type
        );
        
        if (!isValidType) {
            showError(operation, `Invalid file type: ${file.name}. Please upload ${allowedExtensions[0]} files only.`);
            continue;
        }
        
        // Validate file size
        if (file.size > MAX_FILE_SIZE) {
            showError(operation, `File too large: ${file.name}. Maximum size is 200MB.`);
            continue;
        }
        
        // For conversion operations, replace existing file
        if (!isMerge) {
            filesStore[operation] = [file];
        } else {
            filesStore[operation].push(file);
        }
    }
    
    console.log(`Files for ${operation}:`, filesStore[operation].length);
    updateFileList(operation);
    updateButton(operation);
}

/**
 * Update file list display
 */
function updateFileList(operation) {
    const fileListContainer = document.getElementById(`${operation}-files`);
    const files = filesStore[operation];
    
    if (files.length === 0) {
        fileListContainer.innerHTML = '';
        // Hide ordering hint
        const orderingHint = document.getElementById('pdf-ordering-hint');
        if (orderingHint && operation === 'pdf-merge') {
            orderingHint.style.display = 'none';
        }
        return;
    }
    
    const isMerge = operation.includes('merge');
    
    // Show ordering hint for merge operations with 2+ files
    if (isMerge && files.length >= 2) {
        const orderingHint = document.getElementById('pdf-ordering-hint');
        if (orderingHint && operation === 'pdf-merge') {
            orderingHint.style.display = 'block';
        }
    }
    
    fileListContainer.innerHTML = files.map((file, index) => {
        const fileSize = formatFileSize(file.size);
        const fileIcon = getFileIcon(file.name);
        
        return `
            <div class="file-item" ${isMerge ? `draggable="true" data-index="${index}" data-operation="${operation}"` : ''}>
                ${isMerge ? `<div class="file-order">${index + 1}</div>` : ''}
                <div class="file-info">
                    <div class="file-icon">${fileIcon}</div>
                    <div class="file-details">
                        <div class="file-name">${escapeHtml(file.name)}</div>
                        <div class="file-size">${fileSize}</div>
                    </div>
                </div>
                <button class="file-remove" onclick="removeFile('${operation}', ${index})" title="Remove">
                    ×
                </button>
            </div>
        `;
    }).join('');
    
    // Add drag-and-drop event listeners for merge operations
    if (isMerge) {
        const fileItems = fileListContainer.querySelectorAll('.file-item');
        fileItems.forEach(item => {
            item.addEventListener('dragstart', handleFileDragStart);
            item.addEventListener('dragend', handleFileDragEnd);
            item.addEventListener('dragover', handleFileDragOver);
            item.addEventListener('drop', handleFileDrop);
        });
        
        console.log(`File list updated for ${operation}. Order:`, files.map((f, i) => `${i + 1}:${f.name}`).join(' | '));
    }
}

/**
 * Remove file
 */
function removeFile(operation, index) {
    filesStore[operation].splice(index, 1);
    console.log(`Removed file at index ${index} from ${operation}`);
    updateFileList(operation);
    updateButton(operation);
    hideResult(operation);
}

/**
 * Update button state
 */
function updateButton(operation) {
    const button = document.getElementById(`${operation}-btn`);
    const files = filesStore[operation];
    const isMerge = operation.includes('merge');
    
    let isValid = false;
    if (operation === 'images-to-pdf') {
        isValid = files.length >= 1; // At least 1 image
    } else {
        isValid = isMerge ? files.length >= 2 : files.length === 1;
    }
    
    button.disabled = !isValid;
}

/**
 * Handle form submission
 */
async function handleSubmit(operation) {
    const files = filesStore[operation];
    const button = document.getElementById(`${operation}-btn`);
    
    console.log(`Submitting ${operation} with ${files.length} files`);
    
    if (files.length === 0) {
        showError(operation, 'Please select files to upload.');
        return;
    }
    
    // Prepare form data
    const formData = new FormData();
    const isMerge = operation.includes('merge');
    
    if (operation === 'images-to-pdf') {
        // Images to PDF - multiple files
        files.forEach(file => {
            formData.append('files[]', file);
        });
    } else if (isMerge) {
        // PDF merge - multiple files
        files.forEach(file => {
            formData.append('files[]', file);
        });
    } else {
        // Single file conversion
        formData.append('file', files[0]);
    }
    
    // Show progress
    showProgress(operation);
    setButtonLoading(button, true);
    
    try {
        // Map operation names to Flask endpoints
        const endpointMap = {
            'pdf-merge': '/merge-pdf',
            'pdf-to-docx': '/pdf-to-docx',
            'images-to-pdf': '/images-to-pdf'
        };
        
        const endpoint = endpointMap[operation] || `/${operation}`;
        console.log(`Sending POST to ${endpoint}`);
        
        const response = await fetch(endpoint, {
            method: 'POST',
            body: formData
        });
        
        console.log(`Response status: ${response.status}`);
        
        const data = await response.json();
        console.log('Response data:', data);
        
        if (response.ok && data.success) {
            showSuccess(operation, data.download_url, data.filename);
            filesStore[operation] = [];
            
            // Clear UI based on operation type
            if (operation === 'images-to-pdf') {
                updateImagePreviews();
            } else {
                updateFileList(operation);
            }
            
            updateButton(operation);
        } else {
            showError(operation, data.error || 'An error occurred during processing.');
        }
    } catch (error) {
        console.error('Submission error:', error);
        showError(operation, `Network error: ${error.message}. Please ensure the server is running.`);
    } finally {
        hideProgress(operation);
        setButtonLoading(button, false);
    }
}

/**
 * Show progress
 */
function showProgress(operation) {
    const progressContainer = document.getElementById(`${operation}-progress`);
    const progressFill = document.getElementById(`${operation}-progress-fill`);
    
    progressContainer.style.display = 'block';
    
    let progress = 0;
    const interval = setInterval(() => {
        progress += Math.random() * 15;
        if (progress > 90) {
            progress = 90;
            clearInterval(interval);
        }
        progressFill.style.width = `${progress}%`;
    }, 500);
    
    progressContainer.dataset.intervalId = interval;
}

/**
 * Hide progress
 */
function hideProgress(operation) {
    const progressContainer = document.getElementById(`${operation}-progress`);
    const progressFill = document.getElementById(`${operation}-progress-fill`);
    
    if (!progressContainer || !progressFill) {
        console.warn(`Progress elements not found for operation: ${operation}`);
        return;
    }
    
    const intervalId = progressContainer.dataset.intervalId;
    if (intervalId) {
        clearInterval(parseInt(intervalId));
    }
    
    progressFill.style.width = '100%';
    
    setTimeout(() => {
        progressContainer.style.display = 'none';
        progressFill.style.width = '0%';
    }, 500);
}

/**
 * Set button loading state
 */
function setButtonLoading(button, loading) {
    if (loading) {
        button.classList.add('loading');
        button.disabled = true;
    } else {
        button.classList.remove('loading');
    }
}

/**
 * Show success message
 */
function showSuccess(operation, downloadUrl, filename) {
    const resultContainer = document.getElementById(`${operation}-result`);
    
    if (!resultContainer) {
        console.error(`Result container not found for operation: ${operation}`);
        return;
    }
    
    resultContainer.className = 'result-container result-success';
    resultContainer.style.display = 'block';
    resultContainer.innerHTML = `
        <p class="result-message">✅ Success! Your file is ready.</p>
        <a href="${downloadUrl}" class="btn download-btn" download="${filename}">
            <span>⬇️ Download ${escapeHtml(filename)}</span>
        </a>
    `;
    
    resultContainer.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

/**
 * Show error message
 */
function showError(operation, message) {
    const resultContainer = document.getElementById(`${operation}-result`);
    
    if (!resultContainer) {
        console.error(`Result container not found for operation: ${operation}`);
        alert(`Error: ${message}`);
        return;
    }
    
    resultContainer.className = 'result-container result-error';
    resultContainer.style.display = 'block';
    resultContainer.innerHTML = `
        <p class="result-message">❌ Error</p>
        <p style="font-size: 0.875rem; color: #64748b; text-align: center; margin-top: 0.5rem;">
            ${escapeHtml(message)}
        </p>
    `;
    
    setTimeout(() => hideResult(operation), 5000);
}

/**
 * Hide result
 */
function hideResult(operation) {
    const resultContainer = document.getElementById(`${operation}-result`);
    if (resultContainer) {
        resultContainer.style.display = 'none';
    }
}

/**
 * Format file size
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

/**
 * Get file icon
 */
function getFileIcon(filename) {
    const extension = filename.split('.').pop().toLowerCase();
    return extension === 'pdf' ? '📕' : '📘';
}

/**
 * Escape HTML
 */
function escapeHtml(text) {
    const map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' };
    return text.replace(/[&<>"']/g, m => map[m]);
}

// Expose functions to global scope
window.removeFile = removeFile;
window.removeImageFile = removeImageFile;
