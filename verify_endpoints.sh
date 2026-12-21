#!/usr/bin/env bash
# AGENTFORGE end-to-end REST API verification
# Hits all 15 REST API endpoints + dashboard GET /
BASE="http://localhost:5000"
OUT="C:/Users/NYAN SWAN SAUNG/AppData/Local/hermes/cache/scratch/agentforge/endpoint_results.txt"
: > "$OUT"

hdr() { echo -e "\n==================== $1 ====================" >> "$OUT"; }

# ---- GET endpoints ----
hdr "GET / (dashboard)"
curl -s -i "$BASE/" >> "$OUT" 2>&1

hdr "GET /api/health"
curl -s -i "$BASE/api/health" >> "$OUT" 2>&1

hdr "GET /api/projects"
curl -s -i "$BASE/api/projects" >> "$OUT" 2>&1

hdr "GET /api/agents"
curl -s -i "$BASE/api/agents" >> "$OUT" 2>&1

hdr "GET /api/tasks"
curl -s -i "$BASE/api/tasks" >> "$OUT" 2>&1

hdr "GET /api/tests"
curl -s -i "$BASE/api/tests" >> "$OUT" 2>&1

hdr "GET /api/reviews"
curl -s -i "$BASE/api/reviews" >> "$OUT" 2>&1

hdr "GET /api/builds"
curl -s -i "$BASE/api/builds" >> "$OUT" 2>&1

hdr "GET /api/stats"
curl -s -i "$BASE/api/stats" >> "$OUT" 2>&1

# ---- POST endpoints (capture IDs for downstream use) ----
hdr "POST /api/projects"
PROJ=$(curl -s -X POST "$BASE/api/projects" -H "Content-Type: application/json" -d '{"name":"E2E Project","description":"Endpoint verification project"}')
echo "$PROJ" >> "$OUT" 2>&1
PROJ_ID=$(python3 -c "import json,sys; print(json.loads('''$PROJ''')['id'])" 2>/dev/null || echo "")

hdr "POST /api/agents"
AGENT=$(curl -s -X POST "$BASE/api/agents" -H "Content-Type: application/json" -d '{"name":"Verify Agent","handle":"@verify","role":"Verifier","description":"Endpoint verification agent"}')
echo "$AGENT" >> "$OUT" 2>&1
AGENT_ID=$(python3 -c "import json,sys; print(json.loads('''$AGENT''')['id'])" 2>/dev/null || echo "")

hdr "POST /api/tasks"
TASK=$(curl -s -X POST "$BASE/api/tasks" -H "Content-Type: application/json" -d "{\"title\":\"Verify Task\",\"description\":\"Endpoint verification task\",\"status\":\"todo\",\"priority\":\"high\",\"assignee_handle\":\"@verify\"}")
echo "$TASK" >> "$OUT" 2>&1
TASK_ID=$(python3 -c "import json,sys; print(json.loads('''$TASK''')['id'])" 2>/dev/null || echo "")

hdr "POST /api/tests"
TEST=$(curl -s -X POST "$BASE/api/tests" -H "Content-Type: application/json" -d '{"test_suite":"unit","test_name":"test_verify_endpoint","status":"passed","duration_ms":10}')
echo "$TEST" >> "$OUT" 2>&1

hdr "POST /api/reviews"
REVIEW=$(curl -s -X POST "$BASE/api/reviews" -H "Content-Type: application/json" -d '{"severity":"medium","component":"api","title":"Endpoint check","description":"Verifying all 15 endpoints","recommended_correction":"None"}')
echo "$REVIEW" >> "$OUT" 2>&1

hdr "POST /api/builds"
BUILD=$(curl -s -X POST "$BASE/api/builds" -H "Content-Type: application/json" -d '{"version":"1.0.0","status":"success","duration_ms":1200,"artifacts":["app.py"]}')
echo "$BUILD" >> "$OUT" 2>&1

# ---- PATCH endpoint ----
hdr "PATCH /api/tasks/<id>"
if [ -n "$TASK_ID" ]; then
  curl -s -i -X PATCH "$BASE/api/tasks/$TASK_ID" -H "Content-Type: application/json" -d '{"status":"done","evidence":"All endpoints verified"}' >> "$OUT" 2>&1
else
  echo "SKIPPED: no TASK_ID" >> "$OUT" 2>&1
fi

echo -e "\n==================== SUMMARY (status codes) ====================" >> "$OUT"
for ep in "GET /" "GET /api/health" "GET /api/projects" "GET /api/agents" "GET /api/tasks" "GET /api/tests" "GET /api/reviews" "GET /api/builds" "GET /api/stats" "POST /api/projects" "POST /api/agents" "POST /api/tasks" "POST /api/tests" "POST /api/reviews" "POST /api/builds" "PATCH /api/tasks/<id>"; do
  code=$(grep -A1 "==================== $ep ====================" "$OUT" | awk 'NR==2{print}' | grep -oE 'HTTP/[0-9.]+ [0-9]+' | awk '{print $2}' | head -1)
  echo "$ep -> ${code:-n/c}" >> "$OUT"
done

echo "DONE. Results in $OUT"
PROJ_ID=$PROJ_ID AGENT_ID=$AGENT_ID TASK_ID=$TASK_ID
echo "CAPTURED_IDS proj=$PROJ_ID agent=$AGENT_ID task=$TASK_ID"
