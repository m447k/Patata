(() => {
  "use strict";

  const menuToggle = document.querySelector(".menu-toggle");
  const navLinks = document.querySelector("#nav-links");
  const modalTriggers = document.querySelectorAll(".js-open-modal");
  const closeTriggers = document.querySelectorAll(".js-close-modal");
  // ".fade" = modales de Bootstrap (las maneja Bootstrap); aquí solo las modales propias.
  const modals = document.querySelectorAll(".modal:not(.fade)");

  let lastFocusedElement = null;

  // =========================================================
  // MENÚ MÓVIL
  // =========================================================

  function setMenu(open) {
    if (!menuToggle || !navLinks) return;

    navLinks.classList.toggle("is-open", open);
    menuToggle.setAttribute("aria-expanded", String(open));

    const label = open ? "Cerrar menú" : "Abrir menú";
    const labelNode = menuToggle.querySelector(".sr-only");

    if (labelNode) {
      labelNode.textContent = label;
    }
  }

  menuToggle?.addEventListener("click", () => {
    const isOpen =
      menuToggle.getAttribute("aria-expanded") === "true";

    setMenu(!isOpen);
  });

  // Cerrar el menú cuando se selecciona un enlace.
  navLinks?.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      setMenu(false);
    });
  });


  // =========================================================
  // ACCESIBILIDAD DE LOS MODALES
  // =========================================================

  function getFocusableElements(modal) {
    return [
      ...modal.querySelectorAll(
        'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
      )
    ];
  }


  // =========================================================
  // ABRIR MODAL
  // =========================================================

  function openModal(modalId) {
    const modal = document.getElementById(modalId);

    if (!modal) return;

    // Guardamos el elemento que tenía el foco antes de abrir.
    lastFocusedElement = document.activeElement;

    modal.hidden = false;

    document.body.classList.add("modal-open");

    // Colocar el foco dentro del modal.
    const focusableElements = getFocusableElements(modal);

    if (focusableElements.length > 0) {
      focusableElements[0].focus();
    }
  }


  // =========================================================
  // CERRAR MODAL
  // =========================================================

  function closeModal(modal) {
    if (!modal) return;

    modal.hidden = true;

    const anotherModalIsOpen = [...modals].some(
      (item) => !item.hidden
    );

    if (!anotherModalIsOpen) {
      document.body.classList.remove("modal-open");
    }

    // Regresar el foco al botón que abrió el modal.
    if (lastFocusedElement) {
      lastFocusedElement.focus();
    }
  }


  // =========================================================
  // BOTONES PARA ABRIR MODALES
  // =========================================================

  modalTriggers.forEach((trigger) => {
    trigger.addEventListener("click", () => {
      // Si el usuario está en móvil, cerramos el menú.
      setMenu(false);

      const modalId = trigger.dataset.modal;

      openModal(modalId);
    });
  });


  // =========================================================
  // BOTONES PARA CERRAR MODALES
  // =========================================================

  closeTriggers.forEach((trigger) => {
    trigger.addEventListener("click", () => {
      const modalId = trigger.dataset.closeModal;
      const modal = document.getElementById(modalId);

      closeModal(modal);
    });
  });


  // =========================================================
  // TECLADO: ESCAPE + TRAMPA DE FOCO
  // =========================================================

  document.addEventListener("keydown", (event) => {
    const openModalElement = [...modals].find(
      (modal) => !modal.hidden
    );

    // Si no hay ningún modal abierto, no hacemos nada.
    if (!openModalElement) return;


    // -------------------------------------------------------
    // ESCAPE → Cerrar modal
    // -------------------------------------------------------

    if (event.key === "Escape") {
      closeModal(openModalElement);
      return;
    }


    // -------------------------------------------------------
    // TAB → Mantener el foco dentro del modal
    // -------------------------------------------------------

    if (event.key !== "Tab") return;

    const focusableElements =
      getFocusableElements(openModalElement);

    if (!focusableElements.length) return;

    const firstElement = focusableElements[0];
    const lastElement =
      focusableElements[focusableElements.length - 1];


    // Shift + Tab desde el primer elemento
    if (
      event.shiftKey &&
      document.activeElement === firstElement
    ) {
      event.preventDefault();
      lastElement.focus();
    }

    // Tab desde el último elemento
    else if (
      !event.shiftKey &&
      document.activeElement === lastElement
    ) {
      event.preventDefault();
      firstElement.focus();
    }
  });


  // =========================================================
  // FORMULARIOS DE AUTENTICACIÓN
  // =========================================================
  //
  // Los formularios de login y registro se envían de forma nativa
  // (sin JavaScript) hacia las rutas /signin y /signup de Flask,
  // que son las que guardan/consultan los datos en la base de datos.


  // =========================================================
  // RESPONSIVE
  // =========================================================

  window.addEventListener("resize", () => {
    // Si pasamos a escritorio, cerramos el menú móvil.
    if (window.matchMedia("(min-width: 700px)").matches) {
      setMenu(false);
    }
  });

})();

// Los avisos (agregado al carrito, errores de acceso) se ocultan solos.
(() => {
  const area = document.querySelector(".flash-area");
  if (!area) return;
  setTimeout(() => area.classList.add("is-hidden"), 6000);
})();
