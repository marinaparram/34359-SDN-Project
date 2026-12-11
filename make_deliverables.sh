#!/bin/bash
# Builds the code deliverables of the 34359 SDN project into .docs/
# Run it INSIDE THE VM, from the root of the repository:   ./make_deliverables.sh
#
#   .docs/2_java_code.oar   compiled ONOS application (org.student.project)
#   .docs/2_rest_api.zip    web application (Flask) + start-up script
#   .docs/2_code.zip        Mininet topologies + ONOS users script + .env.example + README
#   .docs/4_full_code.zip   full source code of the repository
#
# The zips are made with "git archive", so they only contain files tracked by git:
# .env (passwords), cert.pem / key.pem, the SQLite database, target/ and __pycache__/ are left out.
set -e
cd "$(dirname "$0")"
OUT=.docs
mkdir -p "$OUT"

# 0. Warnings before packaging -------------------------------------------------
if ! git diff --quiet HEAD; then
    echo "WARNING: there are uncommitted changes. The zips are built from the last commit (HEAD)."
    echo "         Commit them first if they must be in the deliverables."
fi
if git ls-files | grep -E '(^|/)\.env$|\.pem$|\.db$|\.sqlite3?$'; then
    echo "ERROR: the files above (passwords / keys / database) are tracked by git. Remove them with"
    echo "       git rm --cached <file>, add them to .gitignore, commit, and run this script again."
    exit 1
fi

rm -f "$OUT"/2_java_code.oar "$OUT"/2_rest_api.zip "$OUT"/2_code.zip "$OUT"/4_full_code.zip

# 1. ONOS application (.oar) ---------------------------------------------------
echo "* Building the ONOS app..."
(cd student-project && mvn clean package -DskipTests -q)
cp student-project/target/student-project-1.0-SNAPSHOT.oar "$OUT/2_java_code.oar"

# 2. Web application -----------------------------------------------------------
echo "* Packaging the web application..."
git archive --format=zip -o "$OUT/2_rest_api.zip" HEAD web

# 3. Topologies and scripts (only the paths that exist in the repo) ------------
echo "* Packaging topologies and scripts..."
FILES=""
for f in topologies setup_onos_users.sh .env.example README.md; do
    if git ls-files --error-unmatch "$f" >/dev/null 2>&1; then FILES="$FILES $f"; fi
done
git archive --format=zip -o "$OUT/2_code.zip" HEAD $FILES

# 4. Full source code (without the .docs folder itself) ------------------------
echo "* Packaging the full source code..."
echo ".docs export-ignore" > /tmp/deliv_attrs
git -c core.attributesFile=/tmp/deliv_attrs archive --format=zip \
    --prefix=34359-SDN-Project/ -o "$OUT/4_full_code.zip" HEAD

# 5. Check that no real password ended up in the deliverables -------------------
if [ -f .env ]; then
    source .env
    for z in "$OUT"/2_rest_api.zip "$OUT"/2_code.zip "$OUT"/4_full_code.zip; do
        for p in "$ONOS_ADMIN_PASS" "$FLASK_ONOS_PASS"; do
            if [ -n "$p" ] && unzip -p "$z" | grep -qF -- "$p"; then
                echo "ERROR: a password from .env was found inside $z"; exit 1
            fi
        done
    done
    echo "* Password check: OK (no password from .env inside the zips)"
fi

echo
ls -lh "$OUT"
echo
echo "Done. Next steps:"
echo "  git add -f .docs && git commit -m 'Deliverables' && git push"
