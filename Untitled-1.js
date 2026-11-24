// ...autres require...
const sqlite3 = require('sqlite3').verbose();
const db = new sqlite3.Database('db.sqlite3');

// ...autres routes...

app.post('/scan', (req, res) => {
  const userId = req.session.userId; // adapte selon ta gestion de session
  const { fileName, scanResult } = req.body;

  // ...ton code de traitement du scan...

  // Ajoute ceci pour enregistrer dans l'historique
  db.run(
    `INSERT INTO historique (user_id, file_name, scan_result, date) VALUES (?, ?, ?, datetime('now'))`,
    [userId, fileName, scanResult],
    function(err) {
      if (err) {
        return res.status(500).json({ error: err.message });
      }
      res.json({ success: true });
    }
  );
});

// ...autres routes...