/* VanDrishti SD2: connects the portal page to this server's shared register.
   The page asks for two services: "db" (the shared works register) and "downloads"
   (saving CSV/report files). This file provides both, so the page itself is unchanged.
   Every officer's browser reads and writes the same register on the server. */
(function () {
  var POLL_MS = 4000;
  var watchers = [];

  function snapshot(list) {
    return { docs: list.map(function (d) { return { id: d.id, data: function () { return JSON.parse(JSON.stringify(d)); } }; }) };
  }
  function refreshAll() { watchers.forEach(function (w) { w(); }); }

  var db = {
    collection: function (name) {
      return {
        onSnapshot: function (onData, onError) {
          var last = null, stopped = false, first = true, timer = null;
          function tick() {
            if (stopped) return;
            clearTimeout(timer);
            fetch("api/" + name, { cache: "no-store", credentials: "same-origin" })
              .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.text(); })
              .then(function (txt) {
                first = false;
                if (txt !== last) { last = txt; onData(snapshot(JSON.parse(txt))); }
                timer = setTimeout(tick, POLL_MS);
              })
              .catch(function (e) {
                if (first) { first = false; stopped = true; if (onError) onError(e); return; }
                timer = setTimeout(tick, POLL_MS * 2);
              });
          }
          watchers.push(tick);
          tick();
          return function () { stopped = true; clearTimeout(timer); };
        }
      };
    },
    doc: function (path) {
      var parts = path.split("/");
      var url = "api/" + parts[0] + "/" + encodeURIComponent(parts[1]);
      return {
        set: function (data) {
          return fetch(url, { method: "PUT", credentials: "same-origin", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
            .then(function (r) { if (!r.ok) throw new Error("Could not save (HTTP " + r.status + ")"); refreshAll(); });
        },
        delete: function () {
          return fetch(url, { method: "DELETE", credentials: "same-origin" })
            .then(function (r) { if (!r.ok) throw new Error("Could not delete (HTTP " + r.status + ")"); refreshAll(); });
        }
      };
    }
  };

  var downloads = {
    save: function (opts) {
      var blob = opts.data instanceof Blob ? opts.data : new Blob([opts.data]);
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = opts.filename || "download";
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 10000);
      return Promise.resolve();
    }
  };

  var services = { db: db, downloads: downloads };
  window.claude = {
    use: function (name) {
      if (!services[name]) return Promise.reject(new Error("Service not available: " + name));
      return Promise.resolve(services[name]);
    }
  };
})();
