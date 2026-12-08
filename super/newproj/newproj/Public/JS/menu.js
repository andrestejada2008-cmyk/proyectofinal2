(function () {
  var contenedor = document.getElementById('container');
  if (!contenedor) return;

  function enfocar(id) {
    setTimeout(function () {
      var el = document.getElementById(id);
      if (el && el.offsetParent !== null) el.focus();
    }, 650);
  }
  function abrirRegistro() { contenedor.classList.add('right-panel-active'); enfocar('user'); }
  function abrirLogin() { contenedor.classList.remove('right-panel-active'); enfocar('usu'); }

  [['signUp', abrirRegistro], ['signIn', abrirLogin], ['signUpMovil', abrirRegistro], ['signInMovil', abrirLogin]]
    .forEach(function (par) {
      var el = document.getElementById(par[0]);
      if (el) el.addEventListener('click', par[1]);
    });
})();
