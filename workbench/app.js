(function () {
  "use strict";

  const state = {
    registry: null,
    selectedId: null,
    category: "all",
    query: "",
    view: "table",
    sort: "index",
    onlySuites: false,
    onlyScripts: false,
    onlyImages: false,
    activeTab: "overview",
    fileFilter: "",
    lightboxIndex: 0,
  };

  const els = {
    summaryBadge: document.getElementById("summary-badge"),
    searchInput: document.getElementById("search-input"),
    searchClear: document.getElementById("search-clear"),
    filterStatus: document.getElementById("filter-status"),
    categoryList: document.getElementById("category-list"),
    quickJumpList: document.getElementById("quick-jump-list"),
    chipSuite: document.getElementById("chip-suite"),
    chipScripts: document.getElementById("chip-scripts"),
    chipImages: document.getElementById("chip-images"),
    activeHeading: document.getElementById("active-heading"),
    activeSubtitle: document.getElementById("active-subtitle"),
    jumpHeading: document.getElementById("jump-heading"),
    sortSelect: document.getElementById("sort-select"),
    tableView: document.getElementById("table-view"),
    galleryView: document.getElementById("gallery-view"),
    skillsTbody: document.getElementById("skills-tbody"),
    emptyState: document.getElementById("empty-state"),
    resetFiltersBtn: document.getElementById("reset-filters-btn"),
    copyServeBtn: document.getElementById("copy-serve-cmd-btn"),
    inspectorEmpty: document.getElementById("inspector-empty"),
    inspectorContent: document.getElementById("inspector-content"),
    inspectorScroll: document.getElementById("inspector-scroll"),
    insHero: document.getElementById("ins-hero"),
    insHeroImg: document.getElementById("ins-hero-img"),
    insHeroBlueprint: document.getElementById("ins-hero-blueprint"),
    insHeroSeal: document.getElementById("ins-hero-seal"),
    insHeroZoom: document.getElementById("ins-hero-zoom"),
    insCode: document.getElementById("ins-code"),
    insCategory: document.getElementById("ins-category"),
    insSuiteBadge: document.getElementById("ins-suite-badge"),
    insTitle: document.getElementById("ins-title"),
    insIdPath: document.getElementById("ins-id-path"),
    insCopyPath: document.getElementById("ins-copy-path"),
    insCopyInstall: document.getElementById("ins-copy-install"),
    insDownloadZip: document.getElementById("ins-download-zip"),
    insDesc: document.getElementById("ins-desc"),
    insTags: document.getElementById("ins-tags"),
    insMetrics: document.getElementById("ins-metrics"),
    insSuiteSection: document.getElementById("ins-suite-section"),
    insSubskills: document.getElementById("ins-subskills"),
    addrDir: document.getElementById("addr-dir"),
    addrSkillmd: document.getElementById("addr-skillmd"),
    addrZip: document.getElementById("addr-zip"),
    insMarkdown: document.getElementById("ins-markdown"),
    openFullscreenMd: document.getElementById("open-fullscreen-md"),
    tabFilesCount: document.getElementById("tab-files-count"),
    tabImagesCount: document.getElementById("tab-images-count"),
    fileFilterInput: document.getElementById("file-filter-input"),
    insFileList: document.getElementById("ins-file-list"),
    filePreviewBox: document.getElementById("file-preview-box"),
    previewFilename: document.getElementById("preview-filename"),
    previewContent: document.getElementById("preview-content"),
    previewCopyPath: document.getElementById("preview-copy-path"),
    previewClose: document.getElementById("preview-close"),
    insImagesGrid: document.getElementById("ins-images-grid"),
    insImagesEmpty: document.getElementById("ins-images-empty"),
    insTocList: document.getElementById("ins-toc-list"),
    docModal: document.getElementById("doc-modal"),
    modalSubtitle: document.getElementById("modal-subtitle"),
    modalTitle: document.getElementById("modal-title"),
    modalMarkdown: document.getElementById("modal-markdown"),
    modalClose: document.getElementById("modal-close"),
    lightbox: document.getElementById("lightbox"),
    lightboxCaption: document.getElementById("lightbox-caption"),
    lightboxImg: document.getElementById("lightbox-img"),
    lightboxPrev: document.getElementById("lightbox-prev"),
    lightboxNext: document.getElementById("lightbox-next"),
    lightboxClose: document.getElementById("lightbox-close"),
    toast: document.getElementById("toast"),
  };

  let toastTimer = null;

  function showToast(msg) {
    els.toast.textContent = msg;
    els.toast.classList.remove("hidden");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      els.toast.classList.add("hidden");
    }, 2100);
  }

  function copyText(text, label) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(
        () => showToast(`已复制${label || "内容"}：${text}`),
        () => fallbackCopy(text, label)
      );
    } else {
      fallbackCopy(text, label);
    }
  }

  function fallbackCopy(text, label) {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try {
      document.execCommand("copy");
      showToast(`已复制${label || "内容"}：${text}`);
    } catch (_err) {
      showToast("复制失败，请手动复制");
    }
    document.body.removeChild(ta);
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function resolveSkillAssetUrl(skillId, relPath) {
    if (/^https?:\/\//i.test(relPath)) return relPath;
    const cleaned = relPath.replace(/^\.\//, "");
    if (!skillId) return cleaned;
    return `../skills/${encodeURIComponent(skillId)}/${cleaned}`;
  }

  function formatInlineMarkdown(text, skillId) {
    let html = escapeHtml(text);
    html = html.replace(/`([^`]+)`/g, "<code>$1</code>");
    html = html.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    html = html.replace(/\*([^*]+)\*/g, "<em>$1</em>");
    html = html.replace(
      /\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g,
      '<a href="$2" target="_blank" rel="noopener" style="color:var(--accent);text-decoration:underline;">$1</a>'
    );
    html = html.replace(
      /\[([^\]]+)\]\(([^)]+)\)/g,
      (_m, label, rel) =>
        `<button type="button" class="link-btn" data-md-rel="${escapeHtml(rel)}" style="padding:0;font-size:inherit;">${label}</button>`
    );
    return html;
  }

  function renderMarkdown(md, skillId) {
    if (!md) return "<p>暂无正文说明。</p>";
    const lines = md.replace(/\r\n/g, "\n").split("\n");
    const out = [];
    let i = 0;
    let headingIdx = 0;

    while (i < lines.length) {
      const line = lines[i];

      if (line.trim().startsWith("```")) {
        const codeLines = [];
        i += 1;
        while (i < lines.length && !lines[i].trim().startsWith("```")) {
          codeLines.push(lines[i]);
          i += 1;
        }
        i += 1;
        out.push(`<pre><code>${escapeHtml(codeLines.join("\n"))}</code></pre>`);
        continue;
      }

      const imgMatch = line.trim().match(/^!\[([^\]]*)\]\(([^)]+)\)$/);
      if (imgMatch) {
        const alt = imgMatch[1].trim();
        const src = resolveSkillAssetUrl(skillId, imgMatch[2].trim());
        out.push(
          `<figure class="md-figure"><img src="${escapeHtml(src)}" alt="${escapeHtml(alt)}" loading="lazy" />${
            alt ? `<figcaption>${escapeHtml(alt)}</figcaption>` : ""
          }</figure>`
        );
        i += 1;
        continue;
      }

      const hMatch = line.match(/^(#{1,4})\s+(.+)$/);
      if (hMatch) {
        const level = hMatch[1].length;
        headingIdx += 1;
        const anchor = `md-h-${headingIdx}`;
        out.push(`<h${level} id="${anchor}">${formatInlineMarkdown(hMatch[2].trim(), skillId)}</h${level}>`);
        i += 1;
        continue;
      }

      if (/^---+$/.test(line.trim())) {
        out.push("<hr style='border:none;border-top:1px solid var(--border-hairline);margin:14px 0;' />");
        i += 1;
        continue;
      }

      if (line.trim().startsWith(">")) {
        const quoteLines = [];
        while (i < lines.length && lines[i].trim().startsWith(">")) {
          quoteLines.push(lines[i].replace(/^\s*>\s?/, ""));
          i += 1;
        }
        out.push(`<blockquote>${quoteLines.map((l) => formatInlineMarkdown(l, skillId)).join("<br/>")}</blockquote>`);
        continue;
      }

      if (
        line.includes("|") &&
        i + 1 < lines.length &&
        /^\s*\|?[\s:-]+\|/.test(lines[i + 1])
      ) {
        const parseCells = (row) =>
          row
            .trim()
            .replace(/^\|/, "")
            .replace(/\|$/, "")
            .split("|")
            .map((c) => c.trim());
        const headers = parseCells(line);
        i += 2;
        const rows = [];
        while (i < lines.length && lines[i].includes("|") && lines[i].trim() !== "") {
          rows.push(parseCells(lines[i]));
          i += 1;
        }
        let tbl = "<table><thead><tr>";
        headers.forEach((h) => {
          tbl += `<th>${formatInlineMarkdown(h, skillId)}</th>`;
        });
        tbl += "</tr></thead><tbody>";
        rows.forEach((r) => {
          tbl += "<tr>";
          headers.forEach((_h, idx) => {
            tbl += `<td>${formatInlineMarkdown(r[idx] || "", skillId)}</td>`;
          });
          tbl += "</tr>";
        });
        tbl += "</tbody></table>";
        out.push(tbl);
        continue;
      }

      if (/^\s*[-*+]\s+/.test(line)) {
        const items = [];
        while (i < lines.length && /^\s*[-*+]\s+/.test(lines[i])) {
          items.push(lines[i].replace(/^\s*[-*+]\s+/, ""));
          i += 1;
        }
        out.push(`<ul>${items.map((it) => `<li>${formatInlineMarkdown(it, skillId)}</li>`).join("")}</ul>`);
        continue;
      }

      if (/^\s*\d+\.\s+/.test(line)) {
        const items = [];
        while (i < lines.length && /^\s*\d+\.\s+/.test(lines[i])) {
          items.push(lines[i].replace(/^\s*\d+\.\s+/, ""));
          i += 1;
        }
        out.push(`<ol>${items.map((it) => `<li>${formatInlineMarkdown(it, skillId)}</li>`).join("")}</ol>`);
        continue;
      }

      if (line.trim() === "") {
        i += 1;
        continue;
      }

      const para = [];
      while (
        i < lines.length &&
        lines[i].trim() !== "" &&
        !lines[i].trim().startsWith("```") &&
        !lines[i].trim().startsWith("![") &&
        !/^#{1,4}\s+/.test(lines[i]) &&
        !/^\s*[-*+]\s+/.test(lines[i]) &&
        !/^\s*\d+\.\s+/.test(lines[i]) &&
        !lines[i].trim().startsWith(">")
      ) {
        para.push(lines[i].trim());
        i += 1;
      }
      out.push(`<p>${formatInlineMarkdown(para.join(" "), skillId)}</p>`);
    }
    return out.join("\n");
  }

  function getCategoryInfo(catId) {
    const cats = state.registry ? state.registry.categories : [];
    return cats.find((c) => c.id === catId) || { id: catId, label: catId, short: catId, accent: "#1d4ed8" };
  }

  function getFilteredSkills() {
    const all = state.registry ? state.registry.skills : [];
    const q = state.query.trim().toLowerCase();
    const list = all.filter((s) => {
      if (state.category !== "all" && s.category !== state.category) return false;
      if (state.onlySuites && !s.is_suite) return false;
      if (state.onlyScripts && s.stats.scripts === 0) return false;
      if (state.onlyImages && s.stats.images === 0) return false;
      if (q && !s.searchable.includes(q)) return false;
      return true;
    });

    list.sort((a, b) => {
      if (state.sort === "files") return b.stats.total_files - a.stats.total_files || a.index - b.index;
      if (state.sort === "images") return b.stats.images - a.stats.images || a.index - b.index;
      if (state.sort === "zip") return b.stats.zip_bytes - a.stats.zip_bytes || a.index - b.index;
      return a.index - b.index;
    });
    return list;
  }

  function setViewMode(mode) {
    state.view = mode;
    document.querySelectorAll(".seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.view === mode));
    renderCatalog();
  }

  function renderSidebar() {
    const reg = state.registry;
    const skills = reg.skills;
    const filtered = getFilteredSkills();
    els.filterStatus.textContent = `${filtered.length} / ${skills.length}`;

    const counts = {};
    skills.forEach((s) => {
      counts[s.category] = (counts[s.category] || 0) + 1;
    });

    let catHtml = `
      <li>
        <button class="cat-item-btn ${state.category === "all" ? "active" : ""}" data-cat="all" type="button">
          <span class="cat-label-wrap"><span class="cat-dot" style="background:#16181d;"></span><span>全部 Skills</span></span>
          <span class="mono-meta">${skills.length}</span>
        </button>
      </li>
    `;

    reg.categories.forEach((c) => {
      catHtml += `
        <li>
          <button class="cat-item-btn ${state.category === c.id ? "active" : ""}" data-cat="${c.id}" type="button">
            <span class="cat-label-wrap"><span class="cat-dot" style="background:${c.accent};"></span><span>${escapeHtml(c.label)}</span></span>
            <span class="mono-meta">${counts[c.id] || 0}</span>
          </button>
        </li>
      `;
    });
    els.categoryList.innerHTML = catHtml;

    els.quickJumpList.innerHTML = skills
      .map(
        (s) => `
        <li>
          <button class="jump-btn ${s.id === state.selectedId ? "active" : ""}" data-id="${s.id}" type="button" title="${escapeHtml(s.title)}">
            <span class="jump-code">${s.code}</span>
            <span class="jump-name">${escapeHtml(s.id)}</span>
          </button>
        </li>`
      )
      .join("");
  }

  function renderCatalog() {
    const filtered = getFilteredSkills();
    const totalCount = state.registry ? state.registry.skills.length : filtered.length;
    if (els.jumpHeading) {
      els.jumpHeading.textContent = `编号速查（${state.registry.skills[0].code} ~ ${state.registry.skills[totalCount - 1].code}）`;
    }
    if (state.category === "all") {
      els.activeHeading.textContent = `全部 Skills（${filtered.length}）`;
      const zipCount = state.registry.skills.filter((skill) => skill.paths.zip).length;
      els.activeSubtitle.textContent = `共 ${totalCount} 个 Skill，${zipCount} 个可下载安装包`;
    } else {
      const cat = getCategoryInfo(state.category);
      els.activeHeading.textContent = `${cat.label}（${filtered.length}）`;
      els.activeSubtitle.textContent = cat.description || "";
    }

    const isEmpty = filtered.length === 0;
    els.emptyState.classList.toggle("hidden", !isEmpty);
    els.tableView.classList.toggle("hidden", isEmpty || state.view !== "table");
    els.galleryView.classList.toggle("hidden", isEmpty || state.view !== "gallery");

    if (isEmpty) {
      els.skillsTbody.innerHTML = "";
      els.galleryView.innerHTML = "";
      return;
    }

    els.skillsTbody.innerHTML = filtered
      .map((s) => {
        const cat = getCategoryInfo(s.category);
        const st = s.stats;
        const selectedCls = s.id === state.selectedId ? "selected" : "";
        const suiteBadge = s.is_suite
          ? `<span class="suite-pill">套件 · ${s.sub_skill_count} 子技能</span>`
          : "";
        const thumbHtml = s.cover_image
          ? `<img src="../skills/${escapeHtml(s.id)}/${escapeHtml(s.cover_image)}" alt="" loading="lazy" />`
          : `<span class="row-thumb-seal">${st.scripts > 0 ? "SCRIPT" : "SPEC"}</span>`;

        return `
          <tr class="${selectedCls}" data-id="${s.id}">
            <td><span class="code-badge">${s.code}</span></td>
            <td>
              <div class="row-main">
                <div class="row-thumb">${thumbHtml}</div>
                <div class="row-text">
                  <div class="row-title-line">
                    <span class="row-title">${escapeHtml(s.title)}</span>
                    ${suiteBadge}
                  </div>
                  <span class="row-path">${escapeHtml(s.paths.skill_md)}</span>
                  <p class="row-desc">${escapeHtml(s.description)}</p>
                </div>
              </div>
            </td>
            <td>
              <span class="cat-pill"><span class="cat-dot" style="background:${cat.accent};"></span>${escapeHtml(cat.short)}</span>
              <div class="row-stat-compact">${st.refs} 文档 · ${st.images} 图<br/>${st.zip_human}</div>
            </td>
            <td>
              <div class="row-actions">
                <button class="mini-btn" type="button" data-action="copy" data-id="${s.id}">复制路径</button>
                ${s.paths.zip ? `<a class="mini-btn mini-btn-accent" href="../${escapeHtml(s.paths.zip)}" download onclick="event.stopPropagation()">Zip</a>` : ""}
              </div>
            </td>
          </tr>
        `;
      })
      .join("");

    els.galleryView.innerHTML = filtered
      .map((s) => {
        const cat = getCategoryInfo(s.category);
        const selectedCls = s.id === state.selectedId ? "selected" : "";
        const coverHtml = s.cover_image
          ? `<img src="../skills/${escapeHtml(s.id)}/${escapeHtml(s.cover_image)}" alt="${escapeHtml(s.title)}" loading="lazy" />`
          : `<div class="card-cover-placeholder">${escapeHtml(s.id)}<br/>纯规范 / 脚本型 Skill</div>`;

        return `
          <article class="gallery-card ${selectedCls}" data-id="${s.id}">
            <div class="card-cover">
              ${coverHtml}
              <span class="card-code-float">${s.code}</span>
            </div>
            <div class="card-body">
              <div><span class="cat-pill"><span class="cat-dot" style="background:${cat.accent};"></span>${escapeHtml(cat.short)}</span></div>
              <div class="card-title">${escapeHtml(s.title)}</div>
              <p class="card-desc">${escapeHtml(s.description)}</p>
              <div class="card-foot">
                <span>${s.stats.images} 图 · ${s.stats.refs} 文档</span>
                <span>${s.stats.zip_human}</span>
              </div>
            </div>
          </article>
        `;
      })
      .join("");
  }

  function getSelectedSkill() {
    if (!state.registry || !state.selectedId) return null;
    return state.registry.skills.find((s) => s.id === state.selectedId) || null;
  }

  function selectSkill(skillId, updateHash = true) {
    state.selectedId = skillId;
    if (updateHash) {
      history.replaceState(null, "", `#${encodeURIComponent(skillId)}`);
    }
    els.filePreviewBox.classList.add("hidden");
    renderSidebar();
    renderCatalog();
    renderInspector();
  }

  function renderInspector() {
    const s = getSelectedSkill();
    els.inspectorEmpty.classList.toggle("hidden", Boolean(s));
    els.inspectorContent.classList.toggle("hidden", !s);
    if (!s) return;

    const cat = getCategoryInfo(s.category);
    const hasCover = Boolean(s.cover_image);

    els.insHero.classList.toggle("is-blueprint", !hasCover);
    els.insHeroImg.classList.toggle("hidden", !hasCover);
    els.insHeroBlueprint.classList.toggle("hidden", hasCover);
    els.insHeroZoom.classList.toggle("hidden", !hasCover);
    if (hasCover) {
      els.insHeroImg.src = `../skills/${s.id}/${s.cover_image}`;
      els.insHeroImg.alt = s.title;
    } else {
      els.insHeroImg.removeAttribute("src");
      els.insHeroSeal.textContent = s.is_suite ? `SUITE · ${s.sub_skill_count} SKILLS` : `${s.id.toUpperCase()} · SPEC`;
    }

    els.insCode.textContent = s.code;
    els.insCategory.innerHTML = `<span class="cat-dot" style="background:${cat.accent};"></span>${escapeHtml(cat.label)}`;
    els.insSuiteBadge.classList.toggle("hidden", !s.is_suite);
    if (s.is_suite) {
      els.insSuiteBadge.textContent = `组合套件 · 含 ${s.sub_skill_count} 个子技能`;
    }

    els.insTitle.textContent = s.title;
    els.insIdPath.textContent = `${s.id} · ${s.paths.skill_md}`;
    els.insDownloadZip.classList.toggle("hidden", !s.paths.zip);
    if (s.paths.zip) els.insDownloadZip.href = `../${s.paths.zip}`;
    else els.insDownloadZip.removeAttribute("href");
    els.insDownloadZip.textContent = `下载 .zip (${s.stats.zip_human})`;

    els.insDesc.textContent = s.description;
    els.insTags.innerHTML = s.tags.map((t) => `<span class="tag-pill">${escapeHtml(t)}</span>`).join("");

    els.insMetrics.innerHTML = `
      <div class="metric-item"><div class="metric-val">${s.stats.total_files}</div><div class="metric-lbl">全部文件</div></div>
      <div class="metric-item"><div class="metric-val">${s.stats.refs}</div><div class="metric-lbl">参考文档</div></div>
      <div class="metric-item"><div class="metric-val">${s.stats.scripts}</div><div class="metric-lbl">工具脚本</div></div>
      <div class="metric-item"><div class="metric-val">${s.stats.images}</div><div class="metric-lbl">视觉样本</div></div>
    `;

    els.insSuiteSection.classList.toggle("hidden", !s.is_suite);
    if (s.is_suite) {
      els.insSubskills.innerHTML = s.sub_skills
        .map(
          (sub, idx) => `
          <button class="subskill-btn" type="button" data-sub-idx="${idx}">
            <div>
              <div class="subskill-title">${escapeHtml(sub.title)}</div>
              <div class="subskill-path">${escapeHtml(sub.path)}</div>
            </div>
            <span class="link-btn">阅读</span>
          </button>`
        )
        .join("");
    } else {
      els.insSubskills.innerHTML = "";
    }

    els.addrDir.textContent = s.paths.dir;
    els.addrSkillmd.textContent = s.paths.skill_md;
    els.addrZip.textContent = s.paths.zip || "—";
    els.addrZip.closest("button").disabled = !s.paths.zip;

    els.insMarkdown.innerHTML = renderMarkdown(s.markdown, s.id);
    els.tabFilesCount.textContent = String(s.files.length);
    els.tabImagesCount.textContent = String(s.images.length);

    renderFilesList(s);
    renderImagesGallery(s);
    renderToc(s);
    els.inspectorScroll.scrollTop = 0;
  }

  function renderFilesList(s) {
    const q = state.fileFilter.trim().toLowerCase();
    const list = s.files.filter((f) => !q || f.rel_path.toLowerCase().includes(q));
    els.insFileList.innerHTML = list
      .map((f) => {
        const sizeStr = f.size < 1024 ? `${f.size} B` : `${(f.size / 1024).toFixed(1)} KB`;
        const badge = f.kind === "script" ? "脚本" : f.kind === "image" ? "图片" : "文档";
        return `
          <div class="file-row">
            <button class="file-path-btn" type="button" data-rel="${escapeHtml(f.rel_path)}" data-kind="${f.kind}">
              ${escapeHtml(f.rel_path)}
            </button>
            <div class="file-meta-right">
              <span class="mini-tag">${badge}</span>
              <span class="mono-meta">${sizeStr}</span>
              <button class="link-btn" type="button" data-copy-repo="${escapeHtml(f.repo_path)}">复制</button>
            </div>
          </div>
        `;
      })
      .join("");
  }

  function renderImagesGallery(s) {
    const hasImgs = s.images.length > 0;
    els.insImagesGrid.classList.toggle("hidden", !hasImgs);
    els.insImagesEmpty.classList.toggle("hidden", hasImgs);
    if (!hasImgs) {
      els.insImagesGrid.innerHTML = "";
      return;
    }

    els.insImagesGrid.innerHTML = s.images
      .map(
        (imgRel, idx) => `
        <button class="thumb-btn" type="button" data-img-idx="${idx}">
          <img src="../skills/${escapeHtml(s.id)}/${escapeHtml(imgRel)}" alt="${escapeHtml(imgRel)}" loading="lazy" />
          <span class="thumb-caption">${escapeHtml(imgRel)}</span>
        </button>`
      )
      .join("");
  }

  function renderToc(s) {
    if (!s.headings || s.headings.length === 0) {
      els.insTocList.innerHTML = '<li class="empty-mini">当前 SKILL.md 无二级以上标题大纲。</li>';
      return;
    }
    els.insTocList.innerHTML = s.headings
      .map(
        (h, idx) => `
        <li>
          <button class="toc-btn level-${h.level}" type="button" data-toc-text="${escapeHtml(h.text)}" data-toc-idx="${idx}">
            ${escapeHtml(h.text)}
          </button>
        </li>`
      )
      .join("");
  }

  function switchTab(tabName) {
    state.activeTab = tabName;
    document.querySelectorAll(".tab-btn").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.tab === tabName);
    });
    document.querySelectorAll(".tab-panel").forEach((panel) => {
      panel.classList.toggle("active", panel.id === `tab-${tabName}`);
    });
  }

  async function previewFile(s, relPath, kind) {
    if (kind === "image") {
      const idx = s.images.indexOf(relPath);
      if (idx >= 0) openLightbox(idx);
      return;
    }
    const repoPath = `skills/${s.id}/${relPath}`;
    els.previewFilename.textContent = repoPath;
    els.filePreviewBox.classList.remove("hidden");

    if (relPath === "SKILL.md") {
      els.previewContent.textContent = s.markdown;
      return;
    }

    if (window.location.protocol === "file:") {
      els.previewContent.textContent =
        `当前通过 file:// 离线协议打开，浏览器安全策略限制直接读取源码文件。\n\n请运行本地工作台服务查看任意参考文档与脚本源码：\npython3 scripts/build_registry.py --serve --port 4173\n\n目标文件精确路径：\n${repoPath}`;
      return;
    }

    els.previewContent.textContent = "加载中…";
    try {
      const resp = await fetch(`../${repoPath}`);
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const text = await resp.text();
      els.previewContent.textContent = text;
    } catch (err) {
      els.previewContent.textContent = `无法读取文件 (${err.message})。\n文件路径：${repoPath}`;
    }
  }

  function openModal(title, subtitle, markdownText, skillId) {
    els.modalTitle.textContent = title;
    els.modalSubtitle.textContent = subtitle;
    els.modalMarkdown.innerHTML = renderMarkdown(markdownText, skillId);
    els.docModal.classList.remove("hidden");
  }

  function openLightbox(idx) {
    const s = getSelectedSkill();
    if (!s || !s.images.length) return;
    const total = s.images.length;
    state.lightboxIndex = ((idx % total) + total) % total;
    const imgRel = s.images[state.lightboxIndex];
    els.lightboxImg.src = `../skills/${s.id}/${imgRel}`;
    els.lightboxCaption.textContent = `[${state.lightboxIndex + 1}/${total}] skills/${s.id}/${imgRel}`;
    els.lightbox.classList.remove("hidden");
  }

  function stepSelection(delta) {
    const filtered = getFilteredSkills();
    if (!filtered.length) return;
    const curIdx = filtered.findIndex((item) => item.id === state.selectedId);
    const nextIdx = curIdx < 0 ? 0 : (curIdx + delta + filtered.length) % filtered.length;
    selectSkill(filtered[nextIdx].id);
    const row = els.skillsTbody.querySelector(`tr[data-id="${filtered[nextIdx].id}"]`);
    if (row) row.scrollIntoView({ block: "nearest" });
  }

  function bindEvents() {
    els.searchInput.addEventListener("input", () => {
      state.query = els.searchInput.value;
      els.searchClear.classList.toggle("hidden", state.query === "");
      renderSidebar();
      renderCatalog();
    });

    els.searchClear.addEventListener("click", () => {
      state.query = "";
      els.searchInput.value = "";
      els.searchClear.classList.add("hidden");
      renderSidebar();
      renderCatalog();
    });

    document.addEventListener("keydown", (e) => {
      const inInput = ["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName || "");
      const lightboxOpen = !els.lightbox.classList.contains("hidden");
      const modalOpen = !els.docModal.classList.contains("hidden");

      if (lightboxOpen) {
        if (e.key === "ArrowLeft") {
          e.preventDefault();
          openLightbox(state.lightboxIndex - 1);
          return;
        }
        if (e.key === "ArrowRight") {
          e.preventDefault();
          openLightbox(state.lightboxIndex + 1);
          return;
        }
      }

      if ((e.key === "/" || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k")) && !inInput) {
        e.preventDefault();
        els.searchInput.focus();
        els.searchInput.select();
        return;
      }

      if (e.key === "Escape") {
        if (lightboxOpen) {
          els.lightbox.classList.add("hidden");
          return;
        }
        if (modalOpen) {
          els.docModal.classList.add("hidden");
          return;
        }
      }

      if (!inInput && !lightboxOpen && !modalOpen) {
        if (e.key.toLowerCase() === "v" && !e.metaKey && !e.ctrlKey) {
          setViewMode(state.view === "table" ? "gallery" : "table");
          return;
        }
        if (e.key === "ArrowDown") {
          e.preventDefault();
          stepSelection(1);
          return;
        }
        if (e.key === "ArrowUp") {
          e.preventDefault();
          stepSelection(-1);
        }
      }
    });

    document.querySelectorAll(".seg-btn").forEach((btn) => {
      btn.addEventListener("click", () => setViewMode(btn.dataset.view));
    });

    els.sortSelect.addEventListener("change", () => {
      state.sort = els.sortSelect.value;
      renderCatalog();
    });

    els.categoryList.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-cat]");
      if (!btn) return;
      state.category = btn.dataset.cat;
      renderSidebar();
      renderCatalog();
    });

    els.quickJumpList.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-id]");
      if (btn) selectSkill(btn.dataset.id);
    });

    els.chipSuite.addEventListener("click", () => {
      state.onlySuites = !state.onlySuites;
      els.chipSuite.classList.toggle("active", state.onlySuites);
      renderSidebar();
      renderCatalog();
    });

    els.chipScripts.addEventListener("click", () => {
      state.onlyScripts = !state.onlyScripts;
      els.chipScripts.classList.toggle("active", state.onlyScripts);
      renderSidebar();
      renderCatalog();
    });

    els.chipImages.addEventListener("click", () => {
      state.onlyImages = !state.onlyImages;
      els.chipImages.classList.toggle("active", state.onlyImages);
      renderSidebar();
      renderCatalog();
    });

    els.resetFiltersBtn.addEventListener("click", () => {
      state.category = "all";
      state.query = "";
      state.onlySuites = false;
      state.onlyScripts = false;
      state.onlyImages = false;
      els.searchInput.value = "";
      els.searchClear.classList.add("hidden");
      els.chipSuite.classList.remove("active");
      els.chipScripts.classList.remove("active");
      els.chipImages.classList.remove("active");
      renderSidebar();
      renderCatalog();
    });

    els.skillsTbody.addEventListener("click", (e) => {
      const copyBtn = e.target.closest("[data-action='copy']");
      if (copyBtn) {
        e.stopPropagation();
        copyText(`skills/${copyBtn.dataset.id}/SKILL.md`, "路径");
        return;
      }
      const row = e.target.closest("tr[data-id]");
      if (row) selectSkill(row.dataset.id);
    });

    els.galleryView.addEventListener("click", (e) => {
      const card = e.target.closest(".gallery-card[data-id]");
      if (card) selectSkill(card.dataset.id);
    });

    document.querySelectorAll(".tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });

    els.insHeroZoom.addEventListener("click", () => {
      const s = getSelectedSkill();
      if (!s || !s.images.length) return;
      const idx = s.cover_image ? Math.max(0, s.images.indexOf(s.cover_image)) : 0;
      openLightbox(idx);
    });

    els.insCopyPath.addEventListener("click", () => {
      const s = getSelectedSkill();
      if (s) copyText(s.paths.skill_md, "主文档路径");
    });

    els.insCopyInstall.addEventListener("click", () => {
      const s = getSelectedSkill();
      if (s) copyText(`cp -r skills/${s.id} ~/.agents/skills/`, "安装命令");
    });

    document.querySelectorAll(".addr-copy-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const s = getSelectedSkill();
        if (!s) return;
        const key = btn.dataset.addrTarget;
        const val = s.paths[key];
        if (val) copyText(val, "精确路径");
      });
    });

    els.copyServeBtn.addEventListener("click", () => {
      copyText("python3 scripts/build_registry.py --serve --port 4173", "启动命令");
    });

    els.insSubskills.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-sub-idx]");
      const s = getSelectedSkill();
      if (!btn || !s) return;
      const sub = s.sub_skills[Number(btn.dataset.subIdx)];
      if (sub) openModal(sub.title, sub.path, sub.markdown, s.id);
    });

    els.insMarkdown.addEventListener("click", (e) => {
      const relBtn = e.target.closest("[data-md-rel]");
      const s = getSelectedSkill();
      if (!relBtn || !s) return;
      const rel = relBtn.dataset.mdRel.replace(/^\.\//, "");
      const sub = s.sub_skills.find((item) => item.rel_path === rel);
      if (sub) {
        openModal(sub.title, sub.path, sub.markdown, s.id);
        return;
      }
      switchTab("files");
      previewFile(s, rel, "doc");
    });

    els.openFullscreenMd.addEventListener("click", () => {
      const s = getSelectedSkill();
      if (s) openModal(s.title, s.paths.skill_md, s.markdown, s.id);
    });

    els.fileFilterInput.addEventListener("input", () => {
      state.fileFilter = els.fileFilterInput.value;
      const s = getSelectedSkill();
      if (s) renderFilesList(s);
    });

    els.insFileList.addEventListener("click", (e) => {
      const copyBtn = e.target.closest("[data-copy-repo]");
      if (copyBtn) {
        copyText(copyBtn.dataset.copyRepo, "文件路径");
        return;
      }
      const btn = e.target.closest(".file-path-btn");
      const s = getSelectedSkill();
      if (btn && s) previewFile(s, btn.dataset.rel, btn.dataset.kind);
    });

    els.previewCopyPath.addEventListener("click", () => {
      copyText(els.previewFilename.textContent, "文件路径");
    });

    els.previewClose.addEventListener("click", () => {
      els.filePreviewBox.classList.add("hidden");
    });

    els.insImagesGrid.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-img-idx]");
      if (btn) openLightbox(Number(btn.dataset.imgIdx));
    });

    els.insTocList.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-toc-text]");
      if (!btn) return;
      const targetText = btn.dataset.tocText;
      switchTab("overview");
      const headings = els.insMarkdown.querySelectorAll("h1, h2, h3, h4");
      for (const h of headings) {
        if (h.textContent.trim() === targetText) {
          h.scrollIntoView({ behavior: "smooth", block: "start" });
          break;
        }
      }
    });

    els.modalClose.addEventListener("click", () => els.docModal.classList.add("hidden"));
    els.docModal.addEventListener("click", (e) => {
      if (e.target === els.docModal) els.docModal.classList.add("hidden");
    });

    els.lightboxPrev.addEventListener("click", () => openLightbox(state.lightboxIndex - 1));
    els.lightboxNext.addEventListener("click", () => openLightbox(state.lightboxIndex + 1));
    els.lightboxClose.addEventListener("click", () => els.lightbox.classList.add("hidden"));
    els.lightbox.addEventListener("click", (e) => {
      if (e.target === els.lightbox) els.lightbox.classList.add("hidden");
    });
  }

  async function init() {
    let reg = window.SKILLS_REGISTRY || null;
    if (!reg && window.location.protocol !== "file:") {
      const resp = await fetch("./data/registry.json");
      reg = await resp.json();
    }
    if (!reg || !reg.skills || !reg.skills.length) {
      els.summaryBadge.textContent = "注册表为空，请先运行 python3 scripts/build_registry.py";
      return;
    }
    state.registry = reg;
    const sum = reg.summary;
    els.sortSelect.options[0].textContent = `默认编号 (${reg.skills[0].code} → ${reg.skills[reg.skills.length - 1].code})`;
    els.summaryBadge.textContent = `${sum.total_skills} Skills · ${sum.total_sub_skills} 子技能 · ${sum.total_images} 样本图 · ${sum.total_zip_human}`;

    const hashId = decodeURIComponent(window.location.hash.replace(/^#/, ""));
    const initial = reg.skills.find((s) => s.id === hashId) || reg.skills[0];
    state.selectedId = initial.id;

    bindEvents();
    renderSidebar();
    renderCatalog();
    renderInspector();
  }

  init().catch((err) => {
    console.error("Workbench init failed:", err);
    els.summaryBadge.textContent = "初始化失败：" + err.message;
  });
})();
