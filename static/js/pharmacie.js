/* ================================================================
   PHARMACIE PRO - JavaScript principal
   ================================================================ */

"use strict";

// ════════════════════════════════════════════════
// SIDEBAR - Toggle mobile/desktop
// ════════════════════════════════════════════════
function toggleSidebar() {
  const sidebar = document.getElementById("sidebarPrincipal");
  const overlay = document.getElementById("sidebarOverlay");
  if (!sidebar) return;
  const estOuvert = sidebar.classList.toggle("ouvert");
  overlay && overlay.classList.toggle("actif", estOuvert);
  document.body.style.overflow =
    estOuvert && window.innerWidth < 768 ? "hidden" : "";
}

// Fermer la sidebar en cliquant sur un lien (mobile)
document.addEventListener("DOMContentLoaded", () => {
  if (window.innerWidth < 768) {
    document.querySelectorAll(".nav-item").forEach((item) => {
      item.addEventListener("click", () => {
        const sidebar = document.getElementById("sidebarPrincipal");
        const overlay = document.getElementById("sidebarOverlay");
        sidebar && sidebar.classList.remove("ouvert");
        overlay && overlay.classList.remove("actif");
        document.body.style.overflow = "";
      });
    });
  }
});

// ════════════════════════════════════════════════
// TOOLTIPS Bootstrap
// ════════════════════════════════════════════════
document.addEventListener("DOMContentLoaded", () => {
  const tooltips = document.querySelectorAll('[data-bs-toggle="tooltip"]');
  tooltips.forEach((el) => new bootstrap.Tooltip(el));
});

// ════════════════════════════════════════════════
// CONFIRMATION DE SUPPRESSION
// ════════════════════════════════════════════════
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-confirm]").forEach((el) => {
    el.addEventListener("click", function (e) {
      const msg = this.dataset.confirm || "Confirmer cette action ?";
      if (!confirm(msg)) e.preventDefault();
    });
  });
});

// ════════════════════════════════════════════════
// FILTRES AUTO-SUBMIT
// ════════════════════════════════════════════════
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-auto-submit]").forEach((el) => {
    el.addEventListener("change", function () {
      this.closest("form") && this.closest("form").submit();
    });
  });
});

// ════════════════════════════════════════════════
// POINT DE VENTE (POS)
// ════════════════════════════════════════════════
const POS = {
  panier: [],
  clientId: null,
  remise: 0,

  categorieActive: null, // id de la catégorie sélectionnée

  init() {
    const champRecherche = document.getElementById("posRecherche");
    if (!champRecherche) return;

    champRecherche.addEventListener(
      "input",
      this.debounce(this.rechercherMedicaments.bind(this), 300)
    );
    champRecherche.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        this.rechercherMedicaments({ target: champRecherche });
      }
    });
    this.mettreAJourAffichage();
  },

  /** Appelée depuis les boutons de catégorie dans le template */
  filtrerParCategorie(categorieId, btnEl) {
    // Toggle : re-cliquer désélectionne
    if (this.categorieActive === categorieId) {
      this.categorieActive = null;
      document
        .querySelectorAll(".cat-btn")
        .forEach((b) => b.classList.remove("actif"));
    } else {
      this.categorieActive = categorieId;
      document
        .querySelectorAll(".cat-btn")
        .forEach((b) => b.classList.remove("actif"));
      if (btnEl) btnEl.classList.add("actif");
    }
    // Déclenche la recherche avec le texte actuel + la catégorie
    const q = document.getElementById("posRecherche")?.value || "";
    this._execRecherche(q, this.categorieActive);
  },

  debounce(fn, ms) {
    let timer;
    return function (...args) {
      clearTimeout(timer);
      timer = setTimeout(() => fn.apply(this, args), ms);
    };
  },

  async rechercherMedicaments(e) {
    const q = e.target.value.trim();
    // Si catégorie active, on peut chercher même avec texte vide
    if (!this.categorieActive && q.length < 2) {
      document.getElementById("posResultats").innerHTML = "";
      return;
    }
    await this._execRecherche(q, this.categorieActive);
  },

  async _execRecherche(q, categorieId) {
    const resultatDiv = document.getElementById("posResultats");
    if (!resultatDiv) return;

    // Indicateur de chargement
    resultatDiv.innerHTML =
      '<p class="text-muted text-center py-3 small"><span class="spinner-border spinner-border-sm me-2"></span>Recherche...</p>';

    try {
      let url = "/ventes/api/rechercher-medicament/?";
      if (q) url += `q=${encodeURIComponent(q)}&`;
      if (categorieId)
        url += `categorie_id=${encodeURIComponent(categorieId)}&`;
      const resp = await fetch(url);
      const data = await resp.json();
      this.afficherResultats(data.resultats, q, categorieId);
    } catch (err) {
      console.error("Erreur recherche:", err);
      resultatDiv.innerHTML =
        '<p class="text-danger text-center py-3 small"><i class="bi bi-exclamation-triangle me-1"></i>Erreur de connexion</p>';
    }
  },

  afficherResultats(resultats, q, categorieId) {
    const div = document.getElementById("posResultats");
    if (!div) return;
    if (!resultats.length) {
      const msg = categorieId
        ? "Aucun médicament en stock dans cette catégorie"
        : "Aucun médicament trouvé pour « " + q + " »";
      div.innerHTML = `<p class="text-muted text-center py-4 small"><i class="bi bi-search d-block fs-2 mb-2 opacity-25"></i>${msg}</p>`;
      return;
    }
    div.innerHTML = resultats
      .map(
        (m) => `
      <div class="pos-medicament-item" onclick="POS.ajouterAuPanier(${JSON.stringify(
        m
      ).replace(/"/g, "&quot;")})">
        <div class="flex-grow-1">
          <div class="med-nom">${m.denomination}</div>
          <div class="med-info">${m.dosage || ""} ${m.forme || ""} | Lot: ${
          m.lot_numero || "-"
        } | Exp: ${m.date_expiration || "-"}</div>
        </div>
        <div class="text-end ms-2">
          <div class="med-prix">${parseFloat(m.prix_vente).toFixed(2)} G</div>
          <span class="${
            m.statut_stock === "ok"
              ? "stock-badge-ok"
              : m.statut_stock === "faible"
              ? "stock-badge-faible"
              : "stock-badge-rupture"
          } med-stock-badge">
            ${m.stock} en stock
          </span>
        </div>
      </div>
    `
      )
      .join("");
  },

  ajouterAuPanier(medicament) {
    if (medicament.stock === 0) {
      this.afficherErreur("Rupture de stock pour " + medicament.denomination);
      return;
    }
    const existant = this.panier.find((l) => l.medicament_id === medicament.id);
    if (existant) {
      if (existant.quantite < medicament.stock) {
        existant.quantite++;
      } else {
        this.afficherErreur("Stock insuffisant");
        return;
      }
    } else {
      this.panier.push({
        medicament_id: medicament.id,
        lot_id: medicament.lot_id,
        denomination: medicament.denomination,
        dosage: medicament.dosage,
        prix_unitaire: parseFloat(medicament.prix_vente),
        quantite: 1,
        stock_max: medicament.stock
      });
    }
    this.mettreAJourAffichage();
    document.getElementById("posRecherche").value = "";
    document.getElementById("posResultats").innerHTML = "";
  },

  modifierQuantite(index, delta) {
    const ligne = this.panier[index];
    if (!ligne) return;
    const nvQte = ligne.quantite + delta;
    if (nvQte <= 0) {
      this.supprimerLigne(index);
      return;
    }
    if (nvQte > ligne.stock_max) {
      this.afficherErreur("Stock maximum atteint");
      return;
    }
    ligne.quantite = nvQte;
    this.mettreAJourAffichage();
  },

  supprimerLigne(index) {
    this.panier.splice(index, 1);
    this.mettreAJourAffichage();
  },

  viderPanier() {
    if (this.panier.length === 0) return;
    // Ouvre le modal de confirmation (défini dans le template)
    const modal = document.getElementById("modalViderPanier");
    if (modal) new bootstrap.Modal(modal).show();
    else {
      this.panier = [];
      this.mettreAJourAffichage();
    } // fallback
  },

  confirmerViderPanier() {
    this.panier = [];
    this.categorieActive = null;
    document
      .querySelectorAll(".cat-btn")
      .forEach((b) => b.classList.remove("actif"));
    document.getElementById("posRecherche").value = "";
    document.getElementById("posResultats").innerHTML = "";
    this.mettreAJourAffichage();
    bootstrap.Modal.getInstance(
      document.getElementById("modalViderPanier")
    )?.hide();
  },

  calculerTotaux() {
    const sousTotal = this.panier.reduce(
      (s, l) => s + l.prix_unitaire * l.quantite,
      0
    );
    const remiseMontant = (sousTotal * this.remise) / 100;
    return { sousTotal, remiseMontant, total: sousTotal - remiseMontant };
  },

  mettreAJourAffichage() {
    const lignesDiv = document.getElementById("panierLignes");
    const compteur = document.getElementById("panierCompteur");
    if (!lignesDiv) return;

    if (this.panier.length === 0) {
      lignesDiv.innerHTML =
        '<p class="text-muted text-center py-4 small"><i class="bi bi-cart3 fs-2 d-block mb-2"></i>Panier vide</p>';
    } else {
      lignesDiv.innerHTML = this.panier
        .map(
          (l, i) => `
        <div class="panier-ligne">
          <div class="flex-grow-1">
            <div class="fw-600 small">${l.denomination}</div>
            <div class="text-muted" style="font-size:0.75rem">${
              l.dosage || ""
            }</div>
          </div>
          <div class="d-flex align-items-center gap-1">
            <button class="btn btn-sm btn-outline-secondary px-2 py-0" onclick="POS.modifierQuantite(${i}, -1)" style="min-width:26px">−</button>
            <span class="font-mono fw-bold" style="min-width:24px;text-align:center">${
              l.quantite
            }</span>
            <button class="btn btn-sm btn-outline-secondary px-2 py-0" onclick="POS.modifierQuantite(${i}, 1)" style="min-width:26px">+</button>
          </div>
          <div class="text-end" style="min-width:80px">
            <div class="fw-bold text-vert font-mono small">${(
              l.prix_unitaire * l.quantite
            ).toFixed(2)} G</div>
            <div class="text-muted" style="font-size:0.72rem">${l.prix_unitaire.toFixed(
              2
            )} G/u</div>
          </div>
          <button class="btn btn-sm btn-link text-danger p-1" onclick="POS.supprimerLigne(${i})"><i class="bi bi-trash3"></i></button>
        </div>
      `
        )
        .join("");
    }

    const { sousTotal, remiseMontant, total } = this.calculerTotaux();
    const setVal = (id, val) => {
      const e = document.getElementById(id);
      if (e) e.textContent = val;
    };
    setVal("panierSousTotal", sousTotal.toFixed(2) + " G");
    setVal("panierRemise", "-" + remiseMontant.toFixed(2) + " G");
    setVal("panierTotal", total.toFixed(2) + " G");
    setVal("totalFinal", total.toFixed(2) + " G");
    if (compteur)
      compteur.textContent = this.panier.reduce((s, l) => s + l.quantite, 0);

    // Monnaie rendue
    this.calculerMonnaie();
  },

  calculerMonnaie() {
    const montantPayeEl = document.getElementById("montantPaye");
    const monnaieEl = document.getElementById("monnaieRendue");
    if (!montantPayeEl || !monnaieEl) return;
    const { total } = this.calculerTotaux();
    const paye = parseFloat(montantPayeEl.value) || 0;
    const monnaie = Math.max(0, paye - total);
    monnaieEl.textContent = monnaie.toFixed(2) + " G";
    monnaieEl.classList.toggle("text-success", monnaie >= 0);
  },

  async validerVente() {
    if (this.panier.length === 0) {
      this.afficherErreur("Le panier est vide");
      return;
    }
    const modePaiement =
      document.getElementById("modePaiement")?.value || "especes";
    const montantPaye = parseFloat(
      document.getElementById("montantPaye")?.value || 0
    );
    const { total } = this.calculerTotaux();
    if (modePaiement === "especes" && montantPaye < total) {
      this.afficherErreur("Montant payé insuffisant");
      return;
    }

    const btnValider = document.getElementById("btnValider");
    if (btnValider) {
      btnValider.disabled = true;
      btnValider.innerHTML =
        '<span class="spinner-border spinner-border-sm me-2"></span>Traitement...';
    }

    try {
      const payload = {
        lignes: this.panier,
        client_id: this.clientId,
        mode_paiement: modePaiement,
        remise: this.remise,
        montant_paye: montantPaye,
        notes: document.getElementById("notesVente")?.value || ""
      };

      const resp = await fetch("/ventes/creer/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": getCsrfToken()
        },
        body: JSON.stringify(payload)
      });
      const data = await resp.json();

      if (data.succes) {
        this.afficherSuccesVente(data);
        this.panier = [];
        this.mettreAJourAffichage();
      } else {
        this.afficherErreur(data.erreur || "Erreur lors de la vente");
      }
    } catch (err) {
      this.afficherErreur("Erreur de connexion");
    } finally {
      if (btnValider) {
        btnValider.disabled = false;
        btnValider.innerHTML =
          '<i class="bi bi-check-circle me-2"></i>Valider la vente';
      }
    }
  },

  afficherSuccesVente(data) {
    const modal = document.getElementById("modalSuccesVente");
    if (modal) {
      document.getElementById("succesNumero").textContent = data.numero;
      document.getElementById("succesTotal").textContent =
        data.montant_total.toFixed(2) + " G";
      document.getElementById("succesMonnaie").textContent =
        data.monnaie_rendue.toFixed(2) + " G";
      document.getElementById(
        "lienRecu"
      ).href = `/ventes/${data.vente_id}/recu/`;
      new bootstrap.Modal(modal).show();
    }
  },

  afficherErreur(msg) {
    const div = document.getElementById("posErreur");
    if (div) {
      div.textContent = msg;
      div.style.display = "block";
      setTimeout(() => {
        div.style.display = "none";
      }, 4000);
    } else {
      alert(msg);
    }
  }
};

// Initialiser le POS si on est sur la page
document.addEventListener("DOMContentLoaded", () => {
  if (document.getElementById("posRecherche")) POS.init();
});

// ════════════════════════════════════════════════
// UTILITAIRES
// ════════════════════════════════════════════════
function getCsrfToken() {
  return (
    document.querySelector("[name=csrfmiddlewaretoken]")?.value ||
    document.cookie
      .split(";")
      .find((c) => c.trim().startsWith("csrftoken="))
      ?.split("=")[1] ||
    ""
  );
}

function formaterMontant(val) {
  return (
    parseFloat(val).toLocaleString("fr-FR", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    }) + " G"
  );
}

// ════════════════════════════════════════════════
// GRAPHIQUES TABLEAU DE BORD
// ════════════════════════════════════════════════
function initialiserGraphiques() {
  // Graphique ventes 7 jours
  const ctxVentes = document.getElementById("graphiqueVentes7j");
  if (ctxVentes && typeof ventes7jData !== "undefined") {
    new Chart(ctxVentes, {
      type: "line",
      data: {
        labels: labels7jData,
        datasets: [
          {
            label: "Ventes (HTG)",
            data: ventes7jData,
            borderColor: "#0f7a5a",
            backgroundColor: "rgba(15,122,90,0.08)",
            fill: true,
            tension: 0.4,
            borderWidth: 2.5,
            pointBackgroundColor: "#0f7a5a",
            pointRadius: 4
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: (ctx) => formaterMontant(ctx.raw)
            }
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            grid: { color: "#f1f5f9" },
            ticks: { callback: (v) => v.toLocaleString("fr-FR") + " G" }
          },
          x: { grid: { display: false } }
        }
      }
    });
  }

  // Graphique 6 mois
  const ctxMois = document.getElementById("graphiqueVentes6m");
  if (ctxMois && typeof ventes6mData !== "undefined") {
    new Chart(ctxMois, {
      type: "bar",
      data: {
        labels: labels6mData,
        datasets: [
          {
            label: "CA mensuel (HTG)",
            data: ventes6mData,
            backgroundColor: "rgba(15,122,90,0.75)",
            borderRadius: 6
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          y: {
            beginAtZero: true,
            grid: { color: "#f1f5f9" },
            ticks: { callback: (v) => v.toLocaleString("fr-FR") }
          },
          x: { grid: { display: false } }
        }
      }
    });
  }
}

document.addEventListener("DOMContentLoaded", initialiserGraphiques);
