// api helper for vanshi care
// make sure flask is running on port 5000

var API = "http://localhost:5000/api";

// getting token from localstorage
function getToken() {
  return localStorage.getItem("ch_token");
}

// getting user data from localstorage
function getUser() {
  try {
    return JSON.parse(localStorage.getItem("ch_user"));
  } catch (e) {
    return null;
  }
}

// making auth headers
function authHeaders() {
  return {
    "Content-Type": "application/json",
    "Authorization": "Bearer " + getToken()
  };
}

// this function sends request to server and handles errors
async function req(url, options) {
  if (!options) options = {};

  try {
    var response = await fetch(url, options);

    var contentType = response.headers.get("content-type");

    // checking if response is json or not
    if (!contentType || contentType.indexOf("application/json") === -1) {
      var text = await response.text();
      console.error("Server returned non-JSON:", text);
      throw new Error("Server error: Route not found or backend not running.");
    }

    var data = await response.json();

    if (!response.ok) {
      // if token expired then logout
      if (response.status === 401 || (data.message && data.message.toLowerCase().indexOf("token") !== -1)) {
        console.warn("Token expired or invalid. Logging out...");
        localStorage.removeItem("ch_token");
        localStorage.removeItem("ch_user");
        window.location.href = "/login.html";
        throw new Error("Session expired. Please log in again.");
      }
      throw new Error(data.error || data.message || "Error " + response.status);
    }

    return data;

  } catch (error) {
    if (error.message === "Failed to fetch") {
      throw new Error("Cannot connect to server. Make sure Flask is running on port 5000.");
    }
    throw error;
  }
}

// login
async function loginUser(email, password) {
  var data = await req(API + "/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: email, password: password })
  });

  localStorage.setItem("ch_token", data.token);
  localStorage.setItem("ch_user", JSON.stringify(data.user));
  return data;
}

// register
async function registerUser(name, email, password, role, specialty, accessCode) {
  if (!specialty) specialty = "";
  if (!accessCode) accessCode = "";

  var data = await req(API + "/auth/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name: name, email: email, password: password, role: role, specialty: specialty, access_code: accessCode })
  });

  localStorage.setItem("ch_token", data.token);
  localStorage.setItem("ch_user", JSON.stringify(data.user));
  return data;
}

// logout
function logoutUser() {
  localStorage.removeItem("ch_token");
  localStorage.removeItem("ch_user");
  window.location.href = "/login.html";
}

// forgot password
async function forgotPassword(email) {
  return req(API + "/auth/forgot-password", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: email })
  });
}

// reset password
async function resetPassword(token, newPassword) {
  return req(API + "/auth/reset-password", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": "Bearer " + token
    },
    body: JSON.stringify({ password: newPassword })
  });
}

// get my profile
async function getMyProfile() {
  return req(API + "/auth/me", { headers: authHeaders() });
}

// update profile
async function updateProfile(data) {
  return req(API + "/auth/update", {
    method: "PUT",
    headers: authHeaders(),
    body: JSON.stringify(data)
  });
}

// change password
async function changePassword(oldPass, newPass) {
  return req(API + "/auth/change-password", {
    method: "PUT",
    headers: authHeaders(),
    body: JSON.stringify({ old_password: oldPass, new_password: newPass })
  });
}

// dashboard stats
async function getDashboardStats() {
  return req(API + "/dashboard/stats", { headers: authHeaders() });
}

// appointments
async function getAppointments() {
  return req(API + "/appointments/", { headers: authHeaders() });
}

async function bookAppointment(data) {
  return req(API + "/appointments/", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify(data)
  });
}

async function updateAppointmentStatus(id, status) {
  return req(API + "/appointments/" + id + "/status", {
    method: "PUT",
    headers: authHeaders(),
    body: JSON.stringify({ status: status })
  });
}

async function deleteAppointment(id) {
  return req(API + "/appointments/" + id, {
    method: "DELETE",
    headers: authHeaders()
  });
}

// patients
async function getPatients(search) {
  if (!search) search = "";
  var query = "";
  if (search) {
    query = "?search=" + encodeURIComponent(search);
  }
  return req(API + "/patients/" + query, { headers: authHeaders() });
}

async function addPatient(data) {
  return req(API + "/patients/", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify(data)
  });
}

async function updatePatient(id, data) {
  return req(API + "/patients/" + id, {
    method: "PUT",
    headers: authHeaders(),
    body: JSON.stringify(data)
  });
}

async function addPatientHistory(id, data) {
  return req(API + "/patients/" + id + "/history", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify(data)
  });
}

async function deletePatient(id) {
  return req(API + "/patients/" + id, {
    method: "DELETE",
    headers: authHeaders()
  });
}

// get full patient info with appointments and prescriptions
async function getPatientFull(id) {
  return req(API + "/patients/" + id + "/full", { headers: authHeaders() });
}

async function uploadPatientReport(id, formData) {
  var token = getToken();
  var res = await fetch(API + "/patients/" + id + "/reports", {
    method: "POST",
    headers: {
      "Authorization": "Bearer " + token
    },
    body: formData
  });
  if (!res.ok) {
    var data = await res.json();
    throw new Error(data.error || "Failed to upload report");
  }
  return res.json();
}

// prescriptions
async function getPrescriptions() {
  return req(API + "/prescriptions/", { headers: authHeaders() });
}

async function addPrescription(data) {
  return req(API + "/prescriptions/", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify(data)
  });
}

async function deletePrescription(id) {
  return req(API + "/prescriptions/" + id, {
    method: "DELETE",
    headers: authHeaders()
  });
}

// messages
async function getMessages() {
  return req(API + "/messages/", { headers: authHeaders() });
}

async function getUnreadCount() {
  return req(API + "/messages/unread-count", { headers: authHeaders() });
}

async function sendMessage(text, toRoom, toUser) {
  if (!toRoom) toRoom = null;
  if (!toUser) toUser = null;

  return req(API + "/messages/", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify({ text: text, to_room: toRoom, to_user: toUser })
  });
}

async function markMessagesRead() {
  return req(API + "/messages/mark-read", {
    method: "PUT",
    headers: authHeaders()
  });
}

// schedule
async function getSchedule() {
  return req(API + "/schedule/", { headers: authHeaders() });
}

async function addSchedule(data) {
  return req(API + "/schedule/", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify(data)
  });
}

async function deleteSchedule(id) {
  return req(API + "/schedule/" + id, {
    method: "DELETE",
    headers: authHeaders()
  });
}

// notifications
async function getNotifications() {
  return req(API + "/notifications/", { headers: authHeaders() });
}

async function markNotificationsRead() {
  return req(API + "/notifications/mark-read", {
    method: "PUT",
    headers: authHeaders()
  });
}

// registration codes (admin only)
async function getRegistrationCodes() {
  return req(API + "/codes/", { headers: authHeaders() });
}

async function generateRegistrationCode(role) {
  return req(API + "/codes/generate", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify({ role: role })
  });
}

async function deleteRegistrationCode(id) {
  return req(API + "/codes/" + id, {
    method: "DELETE",
    headers: authHeaders()
  });
}

// public doctors list (no login needed)
async function getPublicDoctors() {
  return req(API + "/doctors/public", {});
}

// reviews
async function getPublicReviews() {
  return req(API + "/reviews/public", {});
}

async function submitReview(rating, text) {
  return req(API + "/reviews/", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify({ rating: rating, text: text })
  });
}

async function deleteReview(id) {
  return req(API + "/reviews/" + id, {
    method: "DELETE",
    headers: authHeaders()
  });
}

// page guards - redirect to login if no auth
function requireAuth() {
  if (!getToken() || !getUser()) {
    window.location.href = "/login.html";
    return false;
  }
  return true;
}

function requireRole() {
  // getting all arguments
  var roles = Array.prototype.slice.call(arguments);
  var user = getUser();
  if (!user || roles.indexOf(user.role) === -1) {
    window.location.href = "/login.html";
    return false;
  }
  return true;
}

function redirectByRole(role) {
  if (role === "admin") {
    window.location.href = "/dashboard.html";
  } else if (role === "doctor") {
    window.location.href = "/doctor.html";
  } else if (role === "receptionist") {
    window.location.href = "/reception.html";
  } else if (role === "user") {
    window.location.href = "/appointments.html";
  } else {
    window.location.href = "/dashboard.html";
  }
}

// Global Chatbot loader for all pages
document.addEventListener("DOMContentLoaded", function() {
    var s = document.createElement("script");
    s.src = "/chatbot.js";
    document.body.appendChild(s);
    var c = document.createElement("link");
    c.rel = "stylesheet";
    c.href = "/chatbot.css";
    document.head.appendChild(c);
});