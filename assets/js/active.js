// Emit only non-personal click signals. A draft is never a confirmed lead.
(function () {
  'use strict';
  const form = document.getElementById('quote-form');
  const plans = ['starter', 'business', 'premium'];
  function record(event, fields) {
    const detail = { event, page: location.pathname, ...fields };
    document.dispatchEvent(new CustomEvent('codefy:interaction', { detail }));
    if (Array.isArray(window.dataLayer)) window.dataLayer.push(detail);
  }
  document.addEventListener('click', function (event) {
    const link = event.target.closest('a');
    if (!link) return;
    const placement = link.closest('footer') ? 'footer' : link.closest('header') ? 'header' :
      link.closest('#products') ? 'products' : link.closest('#quote') ? 'quote' : 'content';
    if (plans.includes(link.dataset.plan)) {
      record('plan_select', { plan: link.dataset.plan, placement });
    } else if (['mailto:', 'tel:'].includes(link.protocol) || link.hostname === 'wa.me') {
      const channel = link.hostname === 'wa.me' ? 'whatsapp' : link.protocol === 'tel:' ? 'phone' : 'email';
      record('contact_click', { channel, placement });
    } else if (['docfixer.online', 'versabill-production.up.railway.app'].includes(link.hostname)) {
      record('product_click', { product: link.hostname === 'docfixer.online' ? 'docfixer' : 'minty', placement });
    }
  });

  // Keep the desktop menu, drawer and fallback links in sync.
  const menuLinks = document.querySelectorAll('.main-menu a, #mobile-menu a, .fallback-nav a');
  function markCurrentPage() {
    const path = location.pathname.replace(/index\.html$/, '');
    const section = path === '/' && ['#products', '#projects'].includes(location.hash)
      ? location.hash : '';
    const parent = path.startsWith('/products/') ? '/#products' :
      path.startsWith('/work/') ? '/#projects' :
      path === '/website-development.html' ? '/services.html' : '';
    menuLinks.forEach(link => {
      const target = link.pathname.replace(/index\.html$/, '') + link.hash;
      if (target === path + section || target === parent) {
        link.setAttribute('aria-current', parent || section ? 'location' : 'page');
      } else {
        link.removeAttribute('aria-current');
      }
    });
  }
  markCurrentPage();
  window.addEventListener('hashchange', markCurrentPage);

  if (!form) return;
  const plan = document.getElementById('plan');
  const selected = new URLSearchParams(location.search).get('plan');
  const status = document.getElementById('draft-status');
  const copy = document.getElementById('draft-text');
  const mail = document.getElementById('direct-mail');
  const chat = document.getElementById('direct-chat');
  const emailBase = mail.href;
  const chatBase = chat.href;
  const encode = encodeURIComponent;
  if (plans.includes(selected)) plan.value = selected;
  const services = new Map([
    ['web-design', 'Web design'], ['ui-ux', 'UI/UX design'], ['it-services', 'IT support'],
    ['graphic-design', 'Graphic design'], ['social-media', 'Social media management'],
    ['app', 'App development'], ['website', 'Website development'],
    ['catalogue', 'Catalogue and quote requests'], ['minty', 'Minty']
  ]);
  const service = services.get(new URLSearchParams(location.search).get('service'));
  const subject = document.getElementById('subject');
  if (service && plan.value === 'custom') subject.value = service;
  const counter = document.getElementById('brief-count');
  const message = document.getElementById('message');
  function topic() {
    return 'Codefy enquiry — ' + (plan.value === 'custom' && service && subject.value === service ? service : plan.selectedOptions[0].textContent);
  }
  function resetDraft() {
    if (counter) counter.textContent = message.value.length + ' / ' + message.maxLength;
    status.textContent = '';
    copy.hidden = true;
    copy.value = '';
    mail.href = emailBase + '?subject=' + encode(topic());
    chat.href = chatBase + '?text=' + encode(topic());
  }
  function brief() {
    const data = new FormData(form);
    return [topic(), 'Name: ' + data.get('fname').trim(),
      ...['email', 'phone', 'subject'].map(key => data.get(key).trim()).filter(Boolean),
      '', data.get('message').trim()].join('\r\n');
  }
  // A required text field must contain more than spaces.
  for (const field of [document.getElementById('fname'), message]) {
    field.addEventListener('input', function () {
      field.setCustomValidity(field.value && !field.value.trim() ? 'Please enter more than spaces.' : '');
    });
  }
  form.addEventListener('input', resetDraft);
  plan.addEventListener('change', resetDraft);
  form.addEventListener('submit', function (event) {
    event.preventDefault();
    const whatsapp = event.submitter && event.submitter.value === 'whatsapp';
    const url = (whatsapp ? chat.href + '%0A%0A' : mail.href + '&body=') +
      encode(whatsapp ? brief().split('\r\n').slice(1).join('\r\n') : brief());
    if (url.length > 1900) {
      status.textContent = 'This draft is too long for a link. Copy your brief and paste it into an email or WhatsApp message.';
      return;
    }
    status.textContent = 'Send the draft in your app to finish. If it did not open, copy your brief and email codefywork@gmail.com.';
    record('contact_click', { channel: whatsapp ? 'whatsapp' : 'email', plan: plan.value, placement: 'draft' });
    if (whatsapp) window.open(url, '_blank', 'noopener,noreferrer');
    else window.location.href = url;
  });
  document.getElementById('copy-brief').addEventListener('click', async function () {
    if (!form.reportValidity()) return;
    const text = brief();
    try {
      await navigator.clipboard.writeText(text);
      status.textContent = 'Copied. Paste your brief into your preferred app and send it to Codefy.';
    } catch {
      copy.hidden = false;
      copy.value = text;
      copy.focus();
      copy.select();
      status.textContent = 'Copy the selected text and send it to Codefy.';
    }
  });
  resetDraft();
  form.hidden = false;
})();

/* ===================================================================
    Author          : Inter Theme
    Version         : 1.0
* ================================================================= */

(function($) {
  "use strict";

  // Native buttons remain independent of the carousel and image plugins.
  const filters = document.querySelector("#projects .cf-filters[aria-controls]");
  if (filters) {
    const results = document.getElementById(filters.getAttribute("aria-controls"));
    filters.classList.add("ready");
    const cards = results.querySelectorAll("article");
    const buttons = filters.querySelectorAll("button[data-filter]");
    filters.addEventListener("click", function(event) {
      const selected = event.target.closest("button[data-filter]");
      if (!selected || selected.getAttribute("aria-pressed") === "true") return;
      buttons.forEach(function(button) {
        button.classList.toggle("active", button === selected);
        button.setAttribute("aria-pressed", String(button === selected));
      });
      cards.forEach(function(card) {
        card.hidden = !card.matches(selected.dataset.filter);
      });
    });
  }

  // Only request decorative backgrounds as they approach the viewport.
  const backgrounds = document.querySelectorAll("[data-background]");
  function showBackground(element) {
    element.style.backgroundImage = 'url("' + element.dataset.background + '")';
    element.removeAttribute("data-background");
  }
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(function(entries) {
      entries.forEach(function(entry) {
        if (!entry.isIntersecting) return;
        showBackground(entry.target);
        observer.unobserve(entry.target);
      });
    }, { rootMargin: "480px 0px" });
    backgrounds.forEach(function(element) { observer.observe(element); });
  } else {
    backgrounds.forEach(showBackground);
  }

  $(document).ready(function() {
    if (window.WOW && !matchMedia("(prefers-reduced-motion: reduce)").matches) new WOW().init();

    const hero = $('.hero-1 .hero-slider-active');
    if (hero.length && $.fn.slick) {
      const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
      function loadSlide(index) {
        hero.find('.slide-' + (index + 1)).addClass('ready');
      }
      function syncSlides(event, slider, current = 0) {
        hero.find('.slick-slide').each(function () {
          this.inert = this.classList.contains('slick-cloned') || !this.classList.contains('slick-current');
        });
        loadSlide(current);
      }
      hero.on('init reInit afterChange', syncSlides)
        .on('beforeChange', function (e, slider, from, to) { loadSlide(to); })
        .slick({
          autoplay: !reduced.matches,
          autoplaySpeed: 5200,
          speed: reduced.matches ? 0 : 900,
          arrows: true,
          dots: true,
          dotsClass: 'slide-dots',
          prevArrow: '<button type="button" aria-label="Previous slide" class="slick-nav prev-arrow"><i></i><svg aria-hidden="true"><use href="#circle"></use></svg></button>',
          nextArrow: '<button type="button" aria-label="Next slide" class="slick-nav next-arrow"><i></i><svg aria-hidden="true"><use href="#circle"></use></svg></button>'
        });
      if ($.fn.slickAnimation && !reduced.matches) {
        hero.slickAnimation();
        hero.addClass('with-animation');
      }
      // Fetch one upcoming slide during idle time, leaving the initial artwork first.
      function queueNext() {
        clearTimeout(heroTimer);
        if (!reduced.matches) heroTimer = setTimeout(function () {
          loadSlide((hero.slick('slickCurrentSlide') + 1) % hero.slick('getSlick').slideCount);
        }, 1800);
      }
      let heroTimer;
      hero.on('afterChange', queueNext);
      queueNext();
    }

    const $gallery = $("#projects .project-showcase-carousel-active");
    if ($gallery.length) {
      $gallery.slick({
        infinite: false,
        slidesToShow: 3,
        slidesToScroll: 1,
        speed: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 400,
        prevArrow: $(".project-carousel-nav-prev"),
        nextArrow: $(".project-carousel-nav-next"),
        responsive: [
          { breakpoint: 992, settings: { slidesToShow: 2 } },
          { breakpoint: 768, settings: { slidesToShow: 1 } }
        ]
      });
    }

    if ($(".testimonial-carousel-grid-active").length > 0) {
      $(".testimonial-carousel-grid-active").slick({
        infinite: true,
        slidesToShow: 2,
        slidesToScroll: 2,
        arrows: false,
        dots: true,
        dotsClass: "circle-dots",
        speed: 800,
        responsive: [
          {
            breakpoint: 768,
            settings: {
              slidesToShow: 1,
              center: true
            }
          },
          {
            breakpoint: 480,
            settings: {
              slidesToShow: 1
            }
          }
        ]
      });
    }

    $(".slick-nav").on("click touch", function(e) {
      e.preventDefault();

      var arrow = $(this);

      if (!arrow.hasClass("animate")) {
        arrow.addClass("animate");
        setTimeout(() => {
          arrow.removeClass("animate");
        }, 1600);
      }
    });

    /* =============================================
            # Magnific popup init
         ===============================================*/
    if ($.fn.magnificPopup) {
      $(".popup-link").magnificPopup({ type: "image", fixedContentPos: false });
    }

    /*==========================
           Scroll To Up Init
        ============================*/
    $.scrollUp({
      scrollName: "scrollUp", // Element ID
      topDistance: "1110", // Distance from top before showing element (px)
      topSpeed: 2000, // Speed back to top (ms)
      animation: "slide", // Fade, slide, none
      animationInSpeed: 300, // Animation in speed (ms)
      animationOutSpeed: 300, // Animation out speed (ms)
      scrollText: '<i class="fal fa-angle-up"></i>', // Text for element
      activeOverlay: false // Set CSS color to display scrollUp active point, e.g '#00FFFF'
    });

    // A deep link may resolve before Slick collapses the stacked slides.
    const initialHash = window.location.hash;
    if (initialHash === "#products" || initialHash === "#projects") {
      const alignSection = function() {
        window.requestAnimationFrame(function() {
          const section = document.getElementById(initialHash.slice(1));
          if (section && window.location.hash === initialHash) {
            section.scrollIntoView({ behavior: "instant" });
          }
        });
      };
      if (document.readyState === "complete") {
        alignSection();
      } else {
        $(window).one("load", alignSection);
      }
    }

    // The inner-page header stays in flow with CSS sticky positioning.
    if (!document.body.classList.contains('inner-page')) {
      const header = document.querySelector("header");
      const wideScreen = window.matchMedia("(min-width: 768px)");
      function syncHeader() {
        header.classList.toggle("sticky", wideScreen.matches && window.scrollY > 100);
      }
      syncHeader();
      window.addEventListener("scroll", syncHeader, { passive: true });
      window.addEventListener("resize", syncHeader);
    }

    const nav = document.querySelector('.mobile-nav');
    const toggle = document.getElementById('hamburger');
    const close = nav.querySelector('.close-nav');
    function showMenu(open) {
      nav.classList.toggle('show', open);
      nav.inert = !open;
      document.querySelector('.overlay').classList.toggle('active', open);
      toggle.setAttribute('aria-expanded', String(open));
      if (open) close.focus();
      else toggle.focus({preventScroll: true});
    }
    nav.inert = true;
    toggle.addEventListener('click', () => showMenu(true));
    $('.close-nav, .overlay, #mobile-menu a').on('click', () => showMenu(false));
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && nav.classList.contains('show')) showMenu(false);
    });
    document.documentElement.classList.add('navigation-ready');
    $('#scrollUp').attr('aria-label', 'Back to top');
  });
})(jQuery);
