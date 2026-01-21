const API = "http://localhost:8000";

function login() {
  fetch(API + "/login", {
    method: "POST",
    headers: {"Content-Type": "application/x-www-form-urlencoded"},
    body: new URLSearchParams({
      username: email.value,
      password: password.value
    })
  })
  .then(r => r.json())
  .then(d => {
    localStorage.setItem("token", d.access_token);
    window.location = "dashboard.html";
  });
}

function cargarPipeline() {
  fetch(API + "/pipeline", {
    headers: {
      "Authorization": "Bearer " + localStorage.getItem("token")
    }
  })
  .then(r => r.json())
  .then(data => {
    const cont = document.getElementById("pipeline");
    cont.innerHTML = "";

    data.forEach(col => {
      let div = document.createElement("div");
      div.className = "column";
      div.innerHTML = <h3>${col.estado}</h3>;

      col.leads.forEach(l => {
        div.innerHTML += <div class="lead">${l.nombre}<br>${l.telefono}</div>;
      });

      cont.appendChild(div);
    });
  });
}

if (document.getElementById("pipeline")) {
  cargarPipeline();
}