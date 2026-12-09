/* 宁夏航睿科技有限公司 — 站点交互
   原则：不接管滚动、不做滚动淡入、不劫持滚动条。只做导航、状态与表单。 */
(function () {
  "use strict";

  /* ---------- 1. 头部吸顶状态 ---------- */
  var head = document.querySelector(".head");
  if (head) {
    var onScroll = function () {
      head.classList.toggle("is-stuck", window.scrollY > 8);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  /* ---------- 2. 移动端菜单 ---------- */
  var burger = document.querySelector(".burger");
  var menu = document.querySelector(".menu");
  if (burger && menu) {
    var setMenu = function (open) {
      burger.setAttribute("aria-expanded", open ? "true" : "false");
      burger.setAttribute("aria-label", open ? "关闭菜单" : "打开菜单");
      menu.classList.toggle("is-open", open);
      document.body.style.overflow = open ? "hidden" : "";
    };
    burger.addEventListener("click", function () {
      setMenu(burger.getAttribute("aria-expanded") !== "true");
    });
    menu.addEventListener("click", function (e) {
      if (e.target.closest("a")) setMenu(false);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && menu.classList.contains("is-open")) {
        setMenu(false);
        burger.focus();
      }
    });
    window.addEventListener("resize", function () {
      if (window.innerWidth > 860 && menu.classList.contains("is-open")) {
        setMenu(false);
      }
    });
  }

  /* ---------- 3. 表单：本地校验 + 生成邮件 ---------- */
  var form = document.querySelector("[data-contact-form]");
  if (form) {
    var mailTo = form.getAttribute("data-mailto") || "contact@hangrui-tech.cn";
    var ok = form.querySelector(".form__ok");

    var showError = function (field, message) {
      var wrap = field.closest(".field");
      if (!wrap) return;
      var box = wrap.querySelector(".field__err");
      wrap.classList.toggle("is-bad", Boolean(message));
      if (box) box.textContent = message || "";
    };

    var validate = function () {
      var bad = null;
      var name = form.elements.name;
      var contact = form.elements.contact;
      var message = form.elements.message;

      if (!name.value.trim()) {
        showError(name, "请填写称呼");
        bad = bad || name;
      } else showError(name, "");

      var v = contact.value.trim();
      var isMail = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);
      var isTel = /^[\d\s+\-()]{7,20}$/.test(v);
      if (!v) {
        showError(contact, "请留下邮箱或电话，便于我们回复");
        bad = bad || contact;
      } else if (!isMail && !isTel) {
        showError(contact, "请填写有效的邮箱或电话");
        bad = bad || contact;
      } else showError(contact, "");

      if (message.value.trim().length < 8) {
        showError(message, "请用一两句话说明需求，至少 8 个字");
        bad = bad || message;
      } else showError(message, "");

      return bad;
    };

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var bad = validate();
      if (bad) {
        bad.focus();
        return;
      }
      var get = function (n) {
        var el = form.elements[n];
        return el && el.value ? el.value.trim() : "";
      };
      var topics = Array.prototype.map
        .call(form.querySelectorAll('input[name="topic"]:checked'), function (i) {
          return i.value;
        })
        .join("、");

      var body =
        "称呼：" + get("name") +
        "\n单位：" + (get("company") || "—") +
        "\n联系方式：" + get("contact") +
        "\n关注方向：" + (topics || "—") +
        "\n\n需求说明：\n" + get("message") +
        "\n\n—— 来自官网联系表单";

      var url =
        "mailto:" + mailTo +
        "?subject=" + encodeURIComponent("【官网咨询】" + (get("company") || get("name"))) +
        "&body=" + encodeURIComponent(body);

      window.location.href = url;
      if (ok) {
        ok.classList.add("is-on");
        ok.textContent =
          "已生成咨询邮件，请在邮件客户端中确认发送。若未自动打开，请直接写信至 " + mailTo + "。";
      }
    });

    form.addEventListener("input", function (e) {
      var wrap = e.target.closest(".field");
      if (wrap && wrap.classList.contains("is-bad")) {
        showError(e.target, "");
      }
    });
  }

  /* ---------- 4. 页脚年份 ---------- */
  var year = document.querySelector("[data-year]");
  if (year) year.textContent = String(new Date().getFullYear());
})();
