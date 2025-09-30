# app.py
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import List

from flask import Flask, render_template, request, redirect, url_for

# -----------------------------------------------------------------------------
# App + DB
# -----------------------------------------------------------------------------
BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "recipes.db"

app = Flask(__name__)

def _connect():
    """SQLite connection with Row dicts."""
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def _parse_tokens(raw: str) -> List[str]:
    """
    Parse user input into unique, lowercase tokens.
    Accepts comma-separated and space-separated entries.
    """
    if not raw:
        return []
    rough = [p.strip().lower() for p in raw.split(",")]
    tokens: List[str] = []
    for part in rough:
        if not part:
            continue
        tokens.extend(t for t in part.split() if t)
    # de-duplicate, preserve order
    seen = set()
    out: List[str] = []
    for t in tokens:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out

# -----------------------------------------------------------------------------
# Routes
# -----------------------------------------------------------------------------
@app.route("/")
def home():
    return render_template("home.html")

@app.route("/ingredients", methods=["GET", "POST"])
def ingredients():
    if request.method == "POST":
        raw = request.form.get("ingredients", "")
        # send to /recipes so URL is shareable (also supports GET)
        return redirect(url_for("recipes", q=raw))
    return render_template("ingredients.html")

@app.route("/recipes", methods=["GET", "POST"])
def recipes():
    """
    Flexible search:
    - If POSTed, read from form input 'ingredients'.
    - If GET, read from ?q= (or ?ingredients=) in the URL.
    Matching:
    - Primary: any ingredient overlap (>=1 match), case-insensitive partial LIKE.
    - Fallback: match tokens against recipe name if ingredients yielded nothing.
    Ordering:
    - More matches first, then fewer total ingredients (simpler recipes), then name.
    """
    # Accept from POST or GET
    if request.method == "POST":
        raw = request.form.get("ingredients", "") or ""
    else:
        raw = request.args.get("q", "") or request.args.get("ingredients", "") or ""

    tokens = _parse_tokens(raw)
    if not tokens:
        return redirect(url_for("ingredients"))

    # Pagination params (hooks are here; add UI controls in template if you want)
    try:
        page = max(int(request.args.get("page", 1)), 1)
    except ValueError:
        page = 1
    try:
        per_page = max(min(int(request.args.get("per_page", 10)), 50), 1)
    except ValueError:
        per_page = 10
    offset = (page - 1) * per_page

    like_params = [f"%{t}%" for t in tokens]
    # Build OR condition for tokens against ingredient name
    or_cond = " OR ".join(["LOWER(i.name) LIKE ?"] * len(tokens))

    with _connect() as conn:
        cur = conn.cursor()

        # --- PRIMARY: match on INGREDIENTS (>=1 match) ---
        # SUM(CASE WHEN token matches THEN 1 ELSE 0 END) across tokens
        sum_matches = " + ".join([f"(CASE WHEN LOWER(i.name) LIKE ? THEN 1 ELSE 0 END)"] * len(tokens))
        sql_primary = f"""
            SELECT
                r.id,
                r.name,
                COALESCE(r.steps, '') AS steps,
                COUNT(DISTINCT i.id) AS total_ingredients,
                SUM(CASE WHEN {or_cond} THEN 1 ELSE 0 END) AS matched_count
            FROM recipes r
            LEFT JOIN ingredients i ON i.recipe_id = r.id
            GROUP BY r.id
            HAVING matched_count >= 1
            ORDER BY matched_count DESC, total_ingredients ASC, r.name ASC
            LIMIT ? OFFSET ?;
        """
        rows = cur.execute(sql_primary, (*like_params, per_page, offset)).fetchall()

        # --- FALLBACK: if no ingredient match, try recipe NAME tokens ---
        if not rows:
            name_sum = " + ".join(["(CASE WHEN LOWER(r.name) LIKE ? THEN 1 ELSE 0 END)"] * len(tokens))
            sql_fallback = f"""
                SELECT
                    r.id,
                    r.name,
                    COALESCE(r.steps, '') AS steps,
                    COUNT(DISTINCT i.id) AS total_ingredients,
                    {name_sum} AS matched_count
                FROM recipes r
                LEFT JOIN ingredients i ON i.recipe_id = r.id
                GROUP BY r.id
                HAVING matched_count >= 1
                ORDER BY matched_count DESC, total_ingredients ASC, r.name ASC
                LIMIT ? OFFSET ?;
            """
            rows = cur.execute(sql_fallback, (*like_params, per_page, offset)).fetchall()

    # Shape for template
    results = []
    for row in rows:
        total_ings = int(row["total_ingredients"] or 0)
        matched = int(row["matched_count"] or 0)
        results.append({
            "id": row["id"],
            "name": row["name"],
            "steps": row["steps"],
            "matched_count": matched,
            "missing_count": max(total_ings - matched, 0),
        })

    return render_template(
        "recipes.html",          # make sure your template filename is exactly this
        ingredients=tokens,
        recipes=results,
        page=page,
        per_page=per_page
    )

# -----------------------------------------------------------------------------
# Dev helpers (optional): create index to speed up LIKE queries on big datasets
# Run once by visiting /create-index or execute the SQL manually in sqlite3.
# -----------------------------------------------------------------------------
@app.route("/create-index")
def create_index():
    with _connect() as conn:
        conn.execute("CREATE INDEX IF NOT EXISTS idx_ingredients_name ON ingredients(name);")
    return "Index created: idx_ingredients_name on ingredients(name)."

# Simple health check
@app.route("/health")
def health():
    ok = DB_PATH.exists()
    return {"ok": True, "db_exists": ok}

# -----------------------------------------------------------------------------
# Entry
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    # If deploying inside a container/vm, you can switch to host='0.0.0.0'
    app.run(host="127.0.0.1", port=5000, debug=True)
