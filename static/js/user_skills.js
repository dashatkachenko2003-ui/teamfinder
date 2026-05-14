
(function(){
  document.addEventListener("DOMContentLoaded", () => {
    const section = document.querySelector(".skills-section");
    if (!section) return;

    const isOwner = section.dataset.isOwner === "true";
    const userId = section.dataset.userId;
    const autocompleteUrl = section.dataset.autocompleteUrl;
    const addUrl = section.dataset.addUrl;

    const tagsContainer = document.getElementById("skills-tags");
    const addBtn = document.getElementById("skill-add-btn");
    const inputWrapper = document.getElementById("skill-input-wrapper");
    const input = document.getElementById("skill-input");
    const suggestions = document.getElementById("skill-suggestions");

    if (!isOwner || !addBtn) return;

    addBtn.addEventListener("click", () => {
      inputWrapper.style.display = "block";
      addBtn.style.display = "none";
      input.value = "";
      suggestions.innerHTML = "";
      input.focus();
    });

    let timer = null;
    input.addEventListener("input", () => {
      const q = input.value.trim();
      clearTimeout(timer);
      if (!q) { suggestions.innerHTML = ""; return; }
      timer = setTimeout(async () => {
        const res = await fetch(`${autocompleteUrl}?q=${encodeURIComponent(q)}`);
        if (!res.ok) return;
        const data = await res.json();

        suggestions.innerHTML = "";
        data.forEach(s => {
          const li = document.createElement("li");
          li.textContent = s.name;
          li.dataset.id = s.id;
          li.className = "suggestion-item";
          suggestions.appendChild(li);
        });

        const exact = data.some(s => s.name.toLowerCase() === q.toLowerCase());
        if (!exact && q) {
          const liNew = document.createElement("li");
          liNew.textContent = `Создать «${q}»`;
          liNew.dataset.name = q;
          liNew.className = "suggestion-item create-new";
          suggestions.appendChild(liNew);
        }
      }, 200);
    });

    suggestions.addEventListener("mousedown", async (e) => {
      const li = e.target.closest("li");
      if (!li) return;
      if (li.dataset.name) {
        await addSkill(null, li.dataset.name);
      } else if (li.dataset.id) {
        await addSkill(li.dataset.id, null);
      }
      hideInput();
    });

    input.addEventListener("keydown", async (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        const q = input.value.trim();
        if (!q) return;
        const first = suggestions.querySelector("li[data-id]");
        if (first) await addSkill(first.dataset.id, null);
        else await addSkill(null, q);
        hideInput();
      }
      if (e.key === "Escape") hideInput();
    });

    input.addEventListener("blur", () => setTimeout(hideInput, 150));

    function hideInput() {
      if (inputWrapper) inputWrapper.style.display = "none";
      if (addBtn) addBtn.style.display = "";
      if (suggestions) suggestions.innerHTML = "";
    }

    async function addSkill(skillId, name) {
      const body = new URLSearchParams();
      if (skillId) body.append("skill_id", skillId);
      else if (name) body.append("name", name);

      const res = await fetch(addUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
          "X-CSRFToken": getCookie("csrftoken"),
        },
        body: body.toString(),
      });

      if (res.ok) {
        const data = await res.json();
        if (data.added) appendTag(data.skill_id, name || document.querySelector(`[data-id="${data.skill_id}"]`)?.textContent || "");
      }
    }

    function appendTag(id, name) {
      const empty = document.getElementById("skills-empty");
      if (empty) empty.remove();

      if (tagsContainer.querySelector(`[data-skill-id="${id}"]`)) return;

      const span = document.createElement("span");
      span.className = "skill-tag";
      span.dataset.skillId = id;
      span.innerHTML = `${name} <button class="skill-remove-btn" data-skill-id="${id}" title="Удалить">×</button>`;
      tagsContainer.appendChild(span);
    }

    tagsContainer.addEventListener("click", async (e) => {
      const btn = e.target.closest(".skill-remove-btn");
      if (!btn) return;
      const skillId = btn.dataset.skillId;
      const removeUrl = `/users/${userId}/skills/${skillId}/remove/`;
      const res = await fetch(removeUrl, {
        method: "POST",
        headers: { "X-CSRFToken": getCookie("csrftoken") },
      });
      if (res.ok) {
        btn.closest(".skill-tag").remove();
        if (!tagsContainer.querySelector(".skill-tag")) {
          const empty = document.createElement("span");
          empty.id = "skills-empty";
          empty.className = "skills-empty";
          empty.textContent = "Навыки не добавлены";
          tagsContainer.appendChild(empty);
        }
      }
    });

    function getCookie(name) {
      let val = null;
      if (document.cookie) {
        for (let c of document.cookie.split(";")) {
          c = c.trim();
          if (c.startsWith(name + "=")) {
            val = decodeURIComponent(c.substring(name.length + 1));
            break;
          }
        }
      }
      return val;
    }
  });
})();