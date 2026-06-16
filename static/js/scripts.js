// scripts.js — form validation and simple utilities

document.addEventListener('DOMContentLoaded', function () {
  // Register form validation
  const registerForm = document.getElementById('registerForm');
  if (registerForm) {
    registerForm.addEventListener('submit', function (e) {
      const p1 = document.getElementById('id_password1');
      const p2 = document.getElementById('id_password2');
      if (p1 && p2 && p1.value !== p2.value) {
        e.preventDefault();
        alert('Passwords do not match. Please confirm your password.');
        p2.focus();
        return false;
      }
      // Basic email validation
      const email = document.getElementById('id_email');
      if (email && email.value && !/^\S+@\S+\.\S+$/.test(email.value)) {
        e.preventDefault();
        alert('Please enter a valid email address.');
        email.focus();
        return false;
      }
    });
  }

  // Planner form validation
  const plannerForm = document.getElementById('plannerForm');
  if (plannerForm) {
    plannerForm.addEventListener('submit', function (e) {
      const start = document.getElementById('id_start');
      const end = document.getElementById('id_end');
      const travellers = document.getElementById('id_travelers');
      const country = document.getElementById('id_country');
      const state = document.getElementById('id_state');
      const city = document.getElementById('id_city');

      if (country && !country.value) {
        e.preventDefault();
        alert('Please select a country.');
        country.focus();
        return false;
      }
      if (state && !state.value) {
        e.preventDefault();
        alert('Please select a state or province.');
        state.focus();
        return false;
      }
      if (city && !city.value) {
        e.preventDefault();
        alert('Please select a city.');
        city.focus();
        return false;
      }

      if (start && end && start.value && end.value) {
        const s = new Date(start.value);
        const en = new Date(end.value);
        if (en < s) {
          e.preventDefault();
          alert('End date must be the same or after start date.');
          end.focus();
          return false;
        }
      }

      if (travellers && Number(travellers.value) < 1) {
        e.preventDefault();
        alert('Number of travelers must be at least 1.');
        travellers.focus();
        return false;
      }
    });
  }

  // Location picker: Country > State/Province > City
  const $countrySelect = $('#id_country');
  const $stateSelect = $('#id_state');
  const $citySelect = $('#id_city');

  const toggleLoadingIndicator = (id, show) => {
    const spinner = document.getElementById(id + 'Loading');
    if (spinner) {
      spinner.classList.toggle('d-none', !show);
    }
  };

  function setSelectLoading($select, loading) {
    $select.prop('disabled', loading);
    const placeholder = $select.data('placeholder') || 'Loading...';
    if (loading) {
      $select.html('<option value="">' + placeholder + '</option>');
      $select.trigger('change.select2');
    }
    toggleLoadingIndicator($select.attr('id'), loading);
  }

  function populateSelect($select, items, placeholderText) {
    $select.empty();
    $select.append('<option value="">' + placeholderText + '</option>');
    items.forEach(item => {
      const value = item.code || item.iso2 || item.name;
      const label = item.name;
      $select.append('<option value="' + value + '">' + label + '</option>');
    });
    $select.prop('disabled', false);
    $select.trigger('change.select2');
  }

  function populateCitySelect(items) {
    $citySelect.empty();
    $citySelect.append('<option value="">Select a city</option>');
    items.forEach(item => {
      const label = item.name;
      const value = item.name;
      $citySelect.append('<option value="' + value + '">' + label + '</option>');
    });
    $citySelect.prop('disabled', false);
    $citySelect.trigger('change.select2');
  }

  if ($countrySelect.length && window.jQuery && $.fn.select2) {
    const selectOptions = {
      theme: 'bootstrap-5',
      width: '100%',
      allowClear: true,
      placeholder: function () { return $(this).data('placeholder'); },
      minimumResultsForSearch: 10
    };

    $countrySelect.select2($.extend({}, selectOptions, { placeholder: 'Country' }));
    $stateSelect.select2($.extend({}, selectOptions, { placeholder: 'State / Province' }));
    $citySelect.select2($.extend({}, selectOptions, { placeholder: 'City' }));

    $countrySelect.on('change', function () {
      const countryCode = $(this).val();
      if (!countryCode) {
        populateSelect($stateSelect, [], 'Select a state or province');
        populateCitySelect([]);
        $stateSelect.prop('disabled', true);
        $citySelect.prop('disabled', true);
        return;
      }

      setSelectLoading($stateSelect, true);
      setSelectLoading($citySelect, true);
      $.getJSON('/api/locations/states/', { country_code: countryCode })
        .done(function (response) {
          populateSelect($stateSelect, response.states || [], 'Select a state or province');
          populateCitySelect([]);
          $citySelect.prop('disabled', true);
        })
        .fail(function () {
          alert('Unable to load states/provinces at this time. Please try again later.');
          $stateSelect.prop('disabled', true);
          $citySelect.prop('disabled', true);
          toggleLoadingIndicator('id_state', false);
          toggleLoadingIndicator('id_city', false);
        });
    });

    $stateSelect.on('change', function () {
      const countryCode = $countrySelect.val();
      const stateCode = $(this).val();
      if (!countryCode || !stateCode) {
        populateCitySelect([]);
        $citySelect.prop('disabled', true);
        return;
      }

      setSelectLoading($citySelect, true);
      $.getJSON('/api/locations/cities/', { country_code: countryCode, state_code: stateCode })
        .done(function (response) {
          populateCitySelect(response.cities || []);
        })
        .fail(function () {
          alert('Unable to load cities at this time. Please try again later.');
          $citySelect.prop('disabled', true);
          toggleLoadingIndicator('id_city', false);
        });
    });
  }

  // Download itinerary as PDF (uses html2pdf.js library loaded via CDN in base template)
  const downloadBtn = document.getElementById('downloadPdfBtn');
  if (downloadBtn) {
    downloadBtn.addEventListener('click', function () {
      const element = document.getElementById('itineraryContent');
      if (!element) {
        alert('Nothing to export.');
        return;
      }
      // html2pdf options – client-side only, good for demo / prototype
      const opt = {
        margin:       0.4,
        filename:     'itinerary.pdf',
        image:        { type: 'jpeg', quality: 0.98 },
        html2canvas:  { scale: 2 },
        jsPDF:        { unit: 'in', format: 'a4', orientation: 'portrait' }
      };
      html2pdf().set(opt).from(element).save();
    });
  }

  // Navbar shrink on scroll — adds subtle compact style
  const navbar = document.getElementById('siteNavbar');
  if (navbar) {
    const onScroll = () => {
      if (window.scrollY > 60) navbar.classList.add('navbar-shrink');
      else navbar.classList.remove('navbar-shrink');
    };
    onScroll();
    window.addEventListener('scroll', onScroll);
  }

  // Smooth scroll for internal anchors
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
      const target = this.getAttribute('href');
      if (target && target.length > 1) {
        e.preventDefault();
        const el = document.querySelector(target);
        if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  });

  // Initialize Select2 on destination select (if Select2 is available)
  const destSelectEl = document.getElementById('id_destination');
  if (destSelectEl && window.jQuery && $.fn.select2) {
    // Enhance existing <select> with Select2 (Bootstrap 5 theme)
    $(destSelectEl).select2({
      theme: 'bootstrap-5',
      placeholder: $(destSelectEl).data('placeholder') || 'Search or select a destination',
      allowClear: true,
      width: '100%',
      // Uncomment and configure the AJAX block below to fetch results from the server
      /*
      ajax: {
        url: '/api/destinations/',
        dataType: 'json',
        delay: 250,
        data: function (params) { return { q: params.term }; },
        processResults: function (data) {
          // Expecting { results: [{ id: 1, text: 'Paris, France' }, ... ] }
          return { results: data.results };
        },
      },
      */
    });
  } else if (destSelectEl) {
    // No Select2 available — keep native select
    destSelectEl.classList.add('form-select');
  }

  // ===== TRIP MANAGER AI ASSISTANT - INITIALIZE =====
  initTripManager();
});

/**
 * Initialize Trip Manager AI Assistant
 */
function initTripManager() {
  const fabButton = document.getElementById('fabButton');
  const chatInput = document.getElementById('chatInput');
  const sendMessageBtn = document.getElementById('sendMessageBtn');
  const chatBody = document.getElementById('chatBody');
  const quickActionButtons = document.querySelectorAll('.quick-action-btn');
  const tripManagerModal = document.getElementById('tripManagerModal');

  if (!fabButton || !tripManagerModal) return; // Exit if elements don't exist

  // Initialize Bootstrap modal
  const modal = new bootstrap.Modal(tripManagerModal, { backdrop: 'static' });

  // Open modal on FAB button click
  fabButton.addEventListener('click', () => {
    modal.show();
    // Focus on chat input after modal is shown
    setTimeout(() => chatInput?.focus(), 500);
  });

  // Send message on button click
  sendMessageBtn?.addEventListener('click', () => {
    const message = chatInput?.value.trim();
    if (message) {
      addUserMessage(message, chatBody);
      chatInput.value = '';
      
      // Simulate bot response
      setTimeout(() => {
        addBotMessage(getBotResponse(message), chatBody);
      }, 800);
    }
  });

  // Send message on Enter key
  chatInput?.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessageBtn?.click();
    }
  });

  // Quick action button handlers
  quickActionButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      const action = btn.getAttribute('data-action');
      handleQuickAction(action, chatBody, chatInput);
    });
  });

  // Initialize tooltips if Bootstrap tooltips are enabled
  if (typeof bootstrap !== 'undefined') {
    const tooltipElement = document.querySelector('#tripManagerFAB');
    if (tooltipElement) {
      new bootstrap.Tooltip(tooltipElement);
    }
  }
}

/**
 * Add user message to chat
 */
function addUserMessage(message, chatBody) {
  const messageDiv = document.createElement('div');
  messageDiv.className = 'chat-message user-message';
  messageDiv.innerHTML = `
    <div class="message-content">
      <p>${escapeHtml(message)}</p>
    </div>
    <div class="message-avatar">
      <i class="fas fa-user"></i>
    </div>
  `;
  chatBody.appendChild(messageDiv);
  chatBody.scrollTop = chatBody.scrollHeight;
}

/**
 * Add bot message to chat
 */
function addBotMessage(message, chatBody) {
  const messageDiv = document.createElement('div');
  messageDiv.className = 'chat-message bot-message';
  messageDiv.innerHTML = `
    <div class="message-avatar">
      <i class="fas fa-robot"></i>
    </div>
    <div class="message-content">
      <p>${message}</p>
    </div>
  `;
  chatBody.appendChild(messageDiv);
  chatBody.scrollTop = chatBody.scrollHeight;
}

/**
 * Generate bot response based on user message
 */
function getBotResponse(userMessage) {
  const lowerMessage = userMessage.toLowerCase();

  // Travel-related keywords responses
  const responses = {
    hello: "Hey there! Welcome to Trip Manager. I can help you plan your next adventure. Would you like to generate an itinerary or find some travel recommendations?",
    plan: "I'd be happy to help you plan! You can use the 'Generate Itinerary' quick action to create a customized travel plan. Tell me about your destination and travel dates!",
    destination: "Great! Exploring new destinations is exciting. Use 'Find Destinations' to discover amazing places based on your preferences, budget, and travel style.",
    budget: "Budget planning is crucial for any trip. Let me help you allocate funds wisely. Tell me your total budget and I can suggest how to distribute it across accommodation, food, activities, and transport.",
    recommend: "I can provide personalized recommendations based on your interests. Are you looking for adventure activities, cultural sites, food experiences, or relaxation destinations?",
    itinerary: "Creating an itinerary is easy! Tell me your destination, travel dates, number of travelers, and budget. I'll generate a day-by-day plan optimized for an amazing experience.",
    hotel: "For accommodation, I recommend checking various platforms. Do you prefer luxury hotels, budget hostels, or vacation rentals? Let me suggest options based on your needs.",
    flight: "For flight bookings, popular options include Skyscanner, Google Flights, and Kayak. These platforms help you find great deals. What's your departure and destination city?",
    activity: "Activities make trips memorable! I can suggest hiking, museums, local markets, water sports, and more depending on your destination and interests.",
    weather: "Weather is important for packing and planning activities. What destination are you traveling to? I can give you seasonal information.",
    document: "Don't forget travel essentials: passport, visa (if needed), travel insurance, and copies of important documents. Which country are you traveling to?",
    default: "That's interesting! I can help with itinerary planning, destination suggestions, budget advice, and travel recommendations. What would you like to know more about?"
  };

  // Check for keyword matches
  for (const [key, response] of Object.entries(responses)) {
    if (lowerMessage.includes(key)) {
      return response;
    }
  }

  // Default response
  return responses.default;
}

/**
 * Handle quick action button clicks
 */
function handleQuickAction(action, chatBody, chatInput) {
  const actions = {
    'generate-itinerary': {
      userMessage: "I want to generate an itinerary",
      botResponse: "Great! To create your perfect itinerary, I'll need to know: 1) Destination, 2) Travel dates, 3) Number of travelers, 4) Budget. Let's start - where would you like to go?",
      redirect: '/planner'
    },
    'find-destinations': {
      userMessage: "Find destinations for me",
      botResponse: "Exciting! I can help you discover amazing destinations. Tell me: What type of experience are you looking for? (e.g., adventure, relaxation, culture, beach, mountain) And what's your preferred climate or time of year?",
      redirect: '/saved-destinations'
    },
    'budget-help': {
      userMessage: "I need help with travel budget",
      botResponse: "Smart thinking! Budget planning ensures a stress-free trip. Tell me your total budget and I'll help allocate it wisely: 🏨 Accommodation, 🍽️ Food, 🎭 Activities, 🚗 Transport. What's your budget range?",
      redirect: null
    },
    'recommendations': {
      userMessage: "Give me travel recommendations",
      botResponse: "I'd love to recommend places! Help me understand your preferences: 1) When do you want to travel? 2) What's your style? (luxury/budget/adventure) 3) Solo, couple, or group? 4) Duration? 5) Any specific interests?",
      redirect: null
    },
    'view-trips': {
      userMessage: "Show me my trips",
      botResponse: "Perfect! Let's review your trips. I'll redirect you to your dashboard where you can view all your saved itineraries and trips.",
      redirect: '/dashboard'
    }
  };

  const action_config = actions[action];
  if (!action_config) return;

  // Add user message
  addUserMessage(action_config.userMessage, chatBody);

  // Add bot response
  setTimeout(() => {
    addBotMessage(action_config.botResponse, chatBody);

    // Redirect if specified
    if (action_config.redirect) {
      setTimeout(() => {
        window.location.href = action_config.redirect;
      }, 1000);
    }
  }, 800);
}

/**
 * Escape HTML special characters to prevent XSS
 */
function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}
