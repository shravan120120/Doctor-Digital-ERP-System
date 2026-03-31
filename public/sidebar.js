// sidebar + theme logic

function initPage(activePage) {
  // get extra args as allowed roles
  var allowedRoles = Array.prototype.slice.call(arguments, 1);

  if (!requireAuth()) return;
  if (allowedRoles.length > 0 && !requireRole.apply(null, allowedRoles)) return;

  // apply saved theme
  var t = localStorage.getItem("ch_theme") || "dark";
  document.body.classList.remove("dark", "light");
  document.body.classList.add(t);

  // build sidebar html
  var el = document.querySelector(".sidebar");
  if (el) {
    el.innerHTML = buildSidebar(activePage);
    initSidebarToggle();
  }
}

// toggle dark/light mode
function toggleTheme() {
  var b = document.body;
  var next = "light";
  if (b.classList.contains("light")) {
    next = "dark";
  }
  b.classList.remove("dark", "light");
  b.classList.add(next);
  localStorage.setItem("ch_theme", next);
}

// sync theme if user has other tabs open
window.addEventListener("storage", function (e) {
  if (e.key === "ch_theme" && e.newValue) {
    document.body.classList.remove("dark", "light");
    document.body.classList.add(e.newValue);
  }
});

// generates the sidebar html based on user role
function buildSidebar(activePage) {
  var user = getUser();
  if (!user) return "";
  var role = user.role;

  // links for each role
  var allLinks = [
    { href: "dashboard.html", icon: "fa-chart-pie", label: "Dashboard", roles: ["admin", "doctor", "receptionist"] },
    { href: "patients.html", icon: "fa-user-injured", label: "Patients", roles: ["admin", "doctor", "receptionist"] },
    { href: "appointments.html", icon: "fa-calendar-check", label: "Appointments", roles: ["admin", "doctor", "receptionist", "user"] },
    { href: "profile.html", icon: "fa-id-card-alt", label: "My Health Profile", roles: ["user"] },
    { href: "prescriptions.html", icon: "fa-prescription", label: "Prescriptions", roles: ["admin", "doctor", "receptionist", "user"] },
    { href: "schedule.html", icon: "fa-clock", label: "Schedule", roles: ["admin", "doctor", "receptionist", "user"] },
    { href: "doctors.html", icon: "fa-user-md", label: "Our Doctors", roles: ["admin", "doctor", "receptionist", "user"] },
    { href: "messages.html", icon: "fa-envelope", label: "Messages", roles: ["admin", "doctor", "receptionist", "user"] },
    { href: "notification.html", icon: "fa-bell", label: "Notifications", roles: ["admin", "doctor", "receptionist", "user"] },
    { href: "doctor.html", icon: "fa-user-md", label: "Doctor Panel", roles: ["doctor"] },
    { href: "reception.html", icon: "fa-concierge-bell", label: "Reception", roles: ["receptionist"] },
    { href: "search.html", icon: "fa-search", label: "Search", roles: ["admin", "doctor", "receptionist"] },
    { href: "settings.html", icon: "fa-cog", label: "Settings", roles: ["admin", "doctor", "receptionist", "user"] },
  ];

  // only show links that match user's role
  var links = [];
  for (var i = 0; i < allLinks.length; i++) {
    if (allLinks[i].roles.indexOf(role) !== -1) {
      links.push(allLinks[i]);
    }
  }

  var path = window.location.pathname;

  // format the role name to look nicer
  var roleLabel = role;
  if (role === "admin") roleLabel = "Administrator";
  if (role === "doctor") roleLabel = "Doctor";
  if (role === "receptionist") roleLabel = "Receptionist";
  if (role === "user") roleLabel = "Patient";

  // build all the nav link elements
  var nav = "";
  for (var i = 0; i < links.length; i++) {
    var l = links[i];
    var active = path.endsWith(l.href.replace("/", "")) || path === l.href;
    var cls = active ? "active" : "";
    nav = nav + '<a href="' + l.href + '" class="' + cls + '"><i class="fas ' + l.icon + '"></i><span>' + l.label + '</span></a>';
  }

  // first letter of name for avatar circle
  var firstLetter = "?";
  if (user.name && user.name.length > 0) {
    firstLetter = user.name[0].toUpperCase();
  }

  var userName = user.name || "User";

  var html = '';
  html = html + '<a href="home.html" class="sb-logo" style="text-decoration:none;color:inherit">';
  html = html + '<div class="sb-logo-icon"><img src="vanshi-logo.jpg" alt="Vanshi Care" style="width:100%;height:100%;object-fit:cover;border-radius:10px"></div>';
  html = html + '<div class="sb-logo-text">Vanshi <span>Care</span></div>';
  html = html + '</a>';
  html = html + '<nav class="sb-nav">';
  html = html + '<a href="#" onclick="window.history.back();return false;" class="sb-back-btn"><i class="fas fa-arrow-left"></i><span>Back</span></a>';
  html = html + '<div class="sb-divider"></div>';
  html = html + nav;
  html = html + '<div class="sb-divider"></div>';
  html = html + '<a href="#" onclick="logoutUser();return false;"><i class="fas fa-sign-out-alt"></i><span>Logout</span></a>';
  html = html + '</nav>';
  html = html + '<div class="sb-user">';
  html = html + '<div class="sb-avatar">' + firstLetter + '</div>';
  html = html + '<div><div class="sb-name">' + userName + '</div><div class="sb-role">' + roleLabel + '</div></div>';
  html = html + '</div>';

  return html;
}

// handle sidebar open/close toggle
function initSidebarToggle() {
  var sidebar = document.querySelector(".sidebar");
  var page = document.querySelector(".page");
  if (!sidebar || !page) return;

  // create the hamburger button if it doesn't exist yet
  var toggle = document.querySelector(".sb-toggle");
  if (!toggle) {
    toggle = document.createElement("button");
    toggle.className = "sb-toggle";
    toggle.setAttribute("aria-label", "Toggle sidebar");
    toggle.innerHTML = '<div class="bar"><span></span><span></span><span></span></div>';
    document.body.appendChild(toggle);
  }

  // dark overlay behind sidebar on mobile
  var overlay = document.querySelector(".sb-overlay");
  if (!overlay) {
    overlay = document.createElement("div");
    overlay.className = "sb-overlay";
    document.body.appendChild(overlay);
  }

  // restore last saved state on desktop
  var savedState = localStorage.getItem("sb_open");
  var isDesktop = window.innerWidth >= 1024;

  if (isDesktop && savedState !== "false") {
    openSidebar(sidebar, toggle, page, overlay);
  }

  // handle click
  toggle.addEventListener("click", function () {
    if (sidebar.classList.contains("open")) {
      closeSidebar(sidebar, toggle, page, overlay);
    } else {
      openSidebar(sidebar, toggle, page, overlay);
    }
  });

  // close when clicking overlay
  overlay.addEventListener("click", function () {
    closeSidebar(sidebar, toggle, page, overlay);
  });

  // close on Escape key
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && sidebar.classList.contains("open")) {
      closeSidebar(sidebar, toggle, page, overlay);
    }
  });

  // handle window resize
  window.addEventListener("resize", function () {
    if (window.innerWidth >= 1024) {
      overlay.classList.remove("visible");
    }
  });
}

function openSidebar(sidebar, toggle, page, overlay) {
  sidebar.classList.add("open");
  toggle.classList.add("active");
  if (window.innerWidth >= 1024) {
    page.classList.add("sb-pushed");
  } else {
    overlay.classList.add("visible");
  }
  localStorage.setItem("sb_open", "true");
}

function closeSidebar(sidebar, toggle, page, overlay) {
  sidebar.classList.remove("open");
  toggle.classList.remove("active");
  page.classList.remove("sb-pushed");
  overlay.classList.remove("visible");
  localStorage.setItem("sb_open", "false");
}
