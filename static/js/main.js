// AgroSavdo Main JavaScript

document.addEventListener('DOMContentLoaded', function() {
    
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Phone number formatting
    const phoneInputs = document.querySelectorAll('input[type="tel"], input[name*="phone"]');
    phoneInputs.forEach(function(input) {
        input.addEventListener('input', function(e) {
            let value = e.target.value.replace(/\D/g, '');
            if (value.startsWith('998')) {
                value = '+' + value;
            } else if (value.startsWith('0')) {
                value = '+998' + value.substring(1);
            } else if (value.length > 0 && !value.startsWith('+')) {
                value = '+998' + value;
            }
            e.target.value = value;
        });
    });

    // Image preview for file inputs
    const imageInputs = document.querySelectorAll('input[type="file"][accept*="image"]');
    imageInputs.forEach(function(input) {
        input.addEventListener('change', function(e) {
            const file = e.target.files[0];
            const previewId = e.target.dataset.preview;
            if (previewId) {
                const preview = document.getElementById(previewId);
                if (preview && file) {
                    const reader = new FileReader();
                    reader.onload = function(e) {
                        preview.innerHTML = `<img src="${e.target.result}" class="img-fluid rounded" style="max-height: 200px;">`;
                    }
                    reader.readAsDataURL(file);
                }
            }
        });
    });

    // Drag and drop for image upload
    const dropZones = document.querySelectorAll('.image-upload-area');
    dropZones.forEach(function(zone) {
        zone.addEventListener('dragover', function(e) {
            e.preventDefault();
            zone.classList.add('dragover');
        });

        zone.addEventListener('dragleave', function(e) {
            e.preventDefault();
            zone.classList.remove('dragover');
        });

        zone.addEventListener('drop', function(e) {
            e.preventDefault();
            zone.classList.remove('dragover');
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                const input = zone.querySelector('input[type="file"]');
                if (input) {
                    input.files = files;
                    input.dispatchEvent(new Event('change'));
                }
            }
        });
    });

    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Form validation enhancement
    const forms = document.querySelectorAll('.needs-validation');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // Rating stars interaction
    const ratingStars = document.querySelectorAll('.rating-stars .fa-star');
    ratingStars.forEach(function(star, index) {
        star.addEventListener('click', function() {
            const ratingContainer = this.closest('.rating-stars');
            const stars = ratingContainer.querySelectorAll('.fa-star');
            const rating = index + 1;
            
            stars.forEach(function(s, i) {
                if (i < rating) {
                    s.classList.remove('far');
                    s.classList.add('fas');
                } else {
                    s.classList.remove('fas');
                    s.classList.add('far');
                }
            });

            // Update hidden input if exists
            const ratingInput = ratingContainer.querySelector('input[name="rating"]');
            if (ratingInput) {
                ratingInput.value = rating;
            }
        });
    });

    // Search form enhancement
    const searchForm = document.querySelector('form[action*="search"]');
    if (searchForm) {
        const searchInput = searchForm.querySelector('input[name="query"]');
        const searchButton = searchForm.querySelector('button[type="submit"]');
        
        if (searchInput && searchButton) {
            searchInput.addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    e.preventDefault();
                    searchForm.submit();
                }
            });
        }
    }

    // Lazy loading for images
    const images = document.querySelectorAll('img[data-src]');
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.removeAttribute('data-src');
                observer.unobserve(img);
            }
        });
    });

    images.forEach(img => imageObserver.observe(img));

    // Infinite scroll for announcements (if needed)
    let page = 1;
    let loading = false;
    const loadMoreBtn = document.querySelector('.load-more');
    
    if (loadMoreBtn) {
        loadMoreBtn.addEventListener('click', function() {
            if (!loading) {
                loading = true;
                loadMoreBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Yuklanmoqda...';
                
                // Simulate AJAX request
                setTimeout(function() {
                    // Add your AJAX logic here
                    loading = false;
                    loadMoreBtn.innerHTML = 'Ko\'proq yuklash';
                }, 1000);
            }
        });
    }

    // Price range slider (if exists)
    const priceRange = document.querySelector('#price-range');
    if (priceRange) {
        const minPrice = document.querySelector('#min-price');
        const maxPrice = document.querySelector('#max-price');
        
        priceRange.addEventListener('input', function() {
            const value = this.value;
            if (minPrice) minPrice.textContent = value;
            if (maxPrice) maxPrice.textContent = value;
        });
    }

    // Category filter enhancement
    const categorySelect = document.querySelector('select[name="category"]');
    if (categorySelect) {
        categorySelect.addEventListener('change', function() {
            // Auto-submit form when category changes
            this.closest('form').submit();
        });
    }

    // User type filter enhancement
    const userTypeSelect = document.querySelector('select[name="user_type"]');
    if (userTypeSelect) {
        userTypeSelect.addEventListener('change', function() {
            // Auto-submit form when user type changes
            this.closest('form').submit();
        });
    }

    // Announcement status change
    const statusButtons = document.querySelectorAll('.status-change-btn');
    statusButtons.forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const status = this.dataset.status;
            const announcementId = this.dataset.announcement;
            
            if (confirm('E\'lon holatini o\'zgartirishni xohlaysizmi?')) {
                const form = document.createElement('form');
                form.method = 'POST';
                form.action = `/announcement/${announcementId}/status/`;
                
                const csrfInput = document.createElement('input');
                csrfInput.type = 'hidden';
                csrfInput.name = 'csrfmiddlewaretoken';
                csrfInput.value = document.querySelector('[name=csrfmiddlewaretoken]').value;
                
                const statusInput = document.createElement('input');
                statusInput.type = 'hidden';
                statusInput.name = 'status';
                statusInput.value = status;
                
                form.appendChild(csrfInput);
                form.appendChild(statusInput);
                document.body.appendChild(form);
                form.submit();
            }
        });
    });

    // Image gallery lightbox (simple implementation)
    const galleryImages = document.querySelectorAll('.image-gallery img');
    galleryImages.forEach(function(img) {
        img.addEventListener('click', function() {
            const modal = document.createElement('div');
            modal.className = 'modal fade';
            modal.innerHTML = `
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">Rasm</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body text-center">
                            <img src="${this.src}" class="img-fluid">
                        </div>
                    </div>
                </div>
            `;
            document.body.appendChild(modal);
            const bsModal = new bootstrap.Modal(modal);
            bsModal.show();
            modal.addEventListener('hidden.bs.modal', function() {
                document.body.removeChild(modal);
            });
        });
    });

    // Profile image upload enhancement
    const profileImageInput = document.querySelector('input[name="profile_image"]');
    if (profileImageInput) {
        profileImageInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            const preview = document.getElementById('profile-preview');
            
            if (file && preview) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    preview.innerHTML = `<img src="${e.target.result}" class="rounded-circle" style="width: 100%; height: 100%; object-fit: cover;">`;
                }
                reader.readAsDataURL(file);
            }
        });
    }

    // Add fade-in animation to cards
    const cards = document.querySelectorAll('.card');
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
            }
        });
    });

    cards.forEach(card => observer.observe(card));

    // Console log for debugging
    console.log('AgroSavdo JavaScript loaded successfully!');
}); 