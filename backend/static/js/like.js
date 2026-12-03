// "Me gusta" con AJAX: avisa al servidor con fetch y actualiza el botón sin recargar la página
const likeBtn = document.getElementById("like-btn");
const likeCount = document.getElementById("like-count");

// Sin sesión no hay botón: el enlace lleva al login
if (likeBtn) {
  likeBtn.addEventListener("click", async function () {
    const csrfToken = document.querySelector("[name=csrfmiddlewaretoken]").value;

    likeBtn.disabled = true;  // evita dobles clics mientras responde el servidor

    try {
      // await: espera a que el servidor responda antes de seguir
      const response = await fetch(likeBtn.dataset.url, {
        method: "POST",
        headers: { "X-CSRFToken": csrfToken },
      });

      if (!response.ok) {
        throw new Error(`Error ${response.status}`);
      }

      const data = await response.json();  // {"liked": true, "likes_count": 3}

      likeBtn.classList.toggle("like__button--active", data.liked);
      likeBtn.setAttribute("aria-pressed", data.liked);
      likeCount.textContent = data.likes_count;
    } catch (error) {
      console.error("No se pudo actualizar el Me gusta:", error);
    } finally {
      likeBtn.disabled = false;
    }
  });
}
