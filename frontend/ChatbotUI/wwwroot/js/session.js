window.mhSession = {
  get: function(key){ try { return window.localStorage.getItem(key); } catch { return null; } },
  set: function(key, value){ try { window.localStorage.setItem(key, value); } catch {} }
};

