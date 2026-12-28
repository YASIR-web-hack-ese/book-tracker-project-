(() => {
  'use strict';

  const STORAGE_KEY = 'book_tracker_books_v1';

  const SAMPLE_BOOKS = [
    {
      id: 'sample-1',
      title: 'The Origin of Species',
      author: 'Charles Darwin',
      genre: 'Science',
      status: 'Completed',
      rating: 5,
      currentPage: 502,
      totalPages: 502,
      notes: 'Clear, patient argument that reshaped how we read natural history.',
    },
    {
      id: 'sample-2',
      title: 'Sharp Objects',
      author: 'Gillian Flynn',
      genre: 'Mystery',
      status: 'Currently Reading',
      rating: 4,
      currentPage: 164,
      totalPages: 254,
      notes: 'Gripping atmosphere and sharp pacing heading into the final chapters.',
    },
    {
      id: 'sample-3',
      title: "It's Only the Himalayas",
      author: 'S. Bedford',
      genre: 'Travel',
      status: 'Want to Read',
      rating: 4,
      currentPage: 0,
      totalPages: 312,
      notes: 'Added from the Travel reading list for the next weekend trip.',
    },
    {
      id: 'sample-4',
      title: 'Immunity: How Elie Metchnikoff Changed Medicine',
      author: 'Luba Vikhanski',
      genre: 'Science',
      status: 'Currently Reading',
      rating: 5,
      currentPage: 96,
      totalPages: 288,
      notes: 'Fascinating portrait of early immunology research.',
    },
  ];

  const els = {
    statTotal: document.getElementById('statTotal'),
    statReading: document.getElementById('statReading'),
    statCompleted: document.getElementById('statCompleted'),
    statRating: document.getElementById('statRating'),
    statusTabs: document.getElementById('statusTabs'),
    searchInput: document.getElementById('searchInput'),
    booksGrid: document.getElementById('booksGrid'),
    emptyState: document.getElementById('emptyState'),
    emptyMessage: document.getElementById('emptyMessage'),
    addBookBtn: document.getElementById('addBookBtn'),
    emptyAddBtn: document.getElementById('emptyAddBtn'),
    bookModal: document.getElementById('bookModal'),
    modalTitle: document.getElementById('modalTitle'),
    closeModalBtn: document.getElementById('closeModalBtn'),
    cancelModalBtn: document.getElementById('cancelModalBtn'),
    bookForm: document.getElementById('bookForm'),
    bookId: document.getElementById('bookId'),
    bookTitle: document.getElementById('bookTitle'),
    bookAuthor: document.getElementById('bookAuthor'),
    bookGenre: document.getElementById('bookGenre'),
    bookStatus: document.getElementById('bookStatus'),
    currentPage: document.getElementById('currentPage'),
    totalPages: document.getElementById('totalPages'),
    starPicker: document.getElementById('starPicker'),
    bookNotes: document.getElementById('bookNotes'),
    formError: document.getElementById('formError'),
    deleteModal: document.getElementById('deleteModal'),
    deleteCopy: document.getElementById('deleteCopy'),
    cancelDeleteBtn: document.getElementById('cancelDeleteBtn'),
    confirmDeleteBtn: document.getElementById('confirmDeleteBtn'),
  };

  let books = loadBooks();
  let activeStatus = 'All';
  let selectedRating = 4;
  let pendingDeleteId = null;

  function loadBooks() {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw === null) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(SAMPLE_BOOKS));
      return SAMPLE_BOOKS.map((b) => ({ ...b }));
    }
    try {
      const parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }

  function saveBooks() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(books));
  }

  function esc(text) {
    return String(text).replace(/[&<>"']/g, (ch) => (
      { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]
    ));
  }

  function statusClass(status) {
    if (status === 'Currently Reading') return 'pill-reading';
    if (status === 'Completed') return 'pill-done';
    return 'pill-want';
  }

  function renderStars(rating) {
    let out = '';
    for (let i = 1; i <= 5; i += 1) {
      out += `<span class="${i <= rating ? '' : 'muted'}">★</span>`;
    }
    return out;
  }

  function renderStats() {
    const total = books.length;
    const reading = books.filter((b) => b.status === 'Currently Reading').length;
    const completed = books.filter((b) => b.status === 'Completed').length;
    const avgRating = total
      ? (books.reduce((sum, b) => sum + Number(b.rating || 0), 0) / total).toFixed(1)
      : '0.0';

    els.statTotal.textContent = String(total);
    els.statReading.textContent = String(reading);
    els.statCompleted.textContent = String(completed);
    els.statRating.textContent = avgRating;
  }

  function renderBooks() {
    renderStats();
    const q = els.searchInput.value.trim().toLowerCase();
    const filtered = books.filter((b) => {
      const statusOk = activeStatus === 'All' || b.status === activeStatus;
      const queryOk = !q || b.title.toLowerCase().includes(q) || b.author.toLowerCase().includes(q);
      return statusOk && queryOk;
    });

    if (!filtered.length) {
      els.booksGrid.innerHTML = '';
      els.emptyMessage.textContent = books.length
        ? 'No books match your current filter or search.'
        : 'Your library is empty. Add a book to get started!';
      els.emptyState.hidden = false;
      return;
    }

    els.emptyState.hidden = true;
    els.booksGrid.innerHTML = filtered
      .map((book) => {
        const totalPages = Math.max(1, Number(book.totalPages) || 1);
        const currentPage = Math.min(totalPages, Math.max(0, Number(book.currentPage) || 0));
        const pct = Math.round((currentPage / totalPages) * 100);
        const notesHtml = book.notes
          ? `<p class="book-notes">${esc(book.notes)}</p>`
          : '';

        return `
        <article class="book-card glass">
          <div class="card-top">
            <span class="pill pill-genre">${esc(book.genre)}</span>
            <span class="pill ${statusClass(book.status)}">${esc(book.status)}</span>
          </div>
          <h2 class="book-title">${esc(book.title)}</h2>
          <p class="book-author">by ${esc(book.author)}</p>
          <div class="stars" aria-label="Rated ${book.rating} out of 5 stars">${renderStars(book.rating)}</div>
          <div>
            <div class="progress-head">
              <span>${currentPage} / ${totalPages} pages</span>
              <span>${pct}%</span>
            </div>
            <div class="progress-track" role="progressbar" aria-valuenow="${pct}" aria-valuemin="0" aria-valuemax="100">
              <div class="progress-fill" style="width:${pct}%"></div>
            </div>
          </div>
          ${notesHtml}
          <div class="card-actions">
            <button class="btn btn-ghost btn-sm" type="button" data-edit="${esc(book.id)}">Edit</button>
            <button class="btn btn-ghost btn-sm" type="button" data-delete="${esc(book.id)}">Delete</button>
          </div>
        </article>`;
      })
      .join('');
  }

  function updateStarPicker(rating) {
    selectedRating = Math.min(5, Math.max(1, Number(rating) || 1));
    els.starPicker.querySelectorAll('button').forEach((btn) => {
      const val = Number(btn.dataset.star);
      btn.classList.toggle('is-lit', val <= selectedRating);
      btn.setAttribute('aria-pressed', String(val === selectedRating));
    });
  }

  function openBookModal(book = null) {
    els.formError.hidden = true;
    if (book) {
      els.modalTitle.textContent = 'Edit Book';
      els.bookId.value = book.id;
      els.bookTitle.value = book.title;
      els.bookAuthor.value = book.author;
      els.bookGenre.value = book.genre;
      els.bookStatus.value = book.status;
      els.currentPage.value = String(book.currentPage);
      els.totalPages.value = String(book.totalPages);
      els.bookNotes.value = book.notes || '';
      updateStarPicker(book.rating);
    } else {
      els.modalTitle.textContent = 'Add Book';
      els.bookForm.reset();
      els.bookId.value = '';
      els.currentPage.value = '0';
      els.totalPages.value = '250';
      updateStarPicker(4);
    }
    els.bookModal.hidden = false;
    els.bookTitle.focus();
  }

  function closeBookModal() {
    els.bookModal.hidden = true;
  }

  function openDeleteModal(book) {
    pendingDeleteId = book.id;
    els.deleteCopy.textContent = `Remove "${book.title}" by ${book.author} from your library?`;
    els.deleteModal.hidden = false;
    els.confirmDeleteBtn.focus();
  }

  function closeDeleteModal() {
    pendingDeleteId = null;
    els.deleteModal.hidden = true;
  }

  // Events
  els.addBookBtn.addEventListener('click', () => openBookModal(null));
  els.emptyAddBtn.addEventListener('click', () => openBookModal(null));
  els.closeModalBtn.addEventListener('click', closeBookModal);
  els.cancelModalBtn.addEventListener('click', closeBookModal);
  els.bookModal.addEventListener('click', (e) => {
    if (e.target === els.bookModal) closeBookModal();
  });

  els.cancelDeleteBtn.addEventListener('click', closeDeleteModal);
  els.deleteModal.addEventListener('click', (e) => {
    if (e.target === els.deleteModal) closeDeleteModal();
  });
  els.confirmDeleteBtn.addEventListener('click', () => {
    if (pendingDeleteId) {
      books = books.filter((b) => b.id !== pendingDeleteId);
      saveBooks();
      renderBooks();
    }
    closeDeleteModal();
  });

  els.starPicker.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-star]');
    if (btn) updateStarPicker(Number(btn.dataset.star));
  });

  els.bookStatus.addEventListener('change', () => {
    if (els.bookStatus.value === 'Completed') {
      els.currentPage.value = els.totalPages.value;
    }
  });

  els.bookForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const title = els.bookTitle.value.trim();
    const author = els.bookAuthor.value.trim();
    const genre = els.bookGenre.value.trim();
    const status = els.bookStatus.value;
    const totalPages = Number(els.totalPages.value);
    let currentPage = Number(els.currentPage.value);
    const notes = els.bookNotes.value.trim();

    if (!title || !author || !genre) {
      els.formError.textContent = 'Please fill in Title, Author, and Genre.';
      els.formError.hidden = false;
      return;
    }
    if (!Number.isFinite(totalPages) || totalPages < 1) {
      els.formError.textContent = 'Total Pages must be at least 1.';
      els.formError.hidden = false;
      return;
    }
    if (!Number.isFinite(currentPage) || currentPage < 0 || currentPage > totalPages) {
      els.formError.textContent = `Current Page must be between 0 and ${totalPages}.`;
      els.formError.hidden = false;
      return;
    }
    if (status === 'Completed') {
      currentPage = totalPages;
    }

    const existingId = els.bookId.value;
    if (existingId) {
      books = books.map((b) =>
        b.id === existingId
          ? { ...b, title, author, genre, status, rating: selectedRating, currentPage, totalPages, notes }
          : b
      );
    } else {
      const id = `book-${Date.now()}-${Math.random().toString(16).slice(2, 7)}`;
      books.unshift({ id, title, author, genre, status, rating: selectedRating, currentPage, totalPages, notes });
    }

    saveBooks();
    renderBooks();
    closeBookModal();
  });

  els.statusTabs.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-status]');
    if (!btn) return;
    activeStatus = btn.dataset.status;
    els.statusTabs.querySelectorAll('.tab-btn').forEach((t) => {
      const active = t === btn;
      t.classList.toggle('is-active', active);
      t.setAttribute('aria-selected', String(active));
    });
    renderBooks();
  });

  els.searchInput.addEventListener('input', renderBooks);

  els.booksGrid.addEventListener('click', (e) => {
    const editBtn = e.target.closest('[data-edit]');
    const delBtn = e.target.closest('[data-delete]');
    if (editBtn) {
      const book = books.find((b) => b.id === editBtn.dataset.edit);
      if (book) openBookModal(book);
    } else if (delBtn) {
      const book = books.find((b) => b.id === delBtn.dataset.delete);
      if (book) openDeleteModal(book);
    }
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      if (!els.bookModal.hidden) closeBookModal();
      if (!els.deleteModal.hidden) closeDeleteModal();
    }
  });

  renderBooks();
})();
