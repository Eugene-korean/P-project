#!/usr/bin/env bash
# KV 벤치 관측 도구 설치 (M5-①). 관리자 권한 없이 사용자 폴더에만 설치한다.
#   ~/aiwork/monitoring/prometheus   Prometheus 바이너리
#   ~/aiwork/monitoring/grafana      Grafana 바이너리
#   ~/.config/systemd/user/kvb-*.service  사용자 서비스 (로그아웃해도 유지: linger 이미 켜져 있음)
# 모두 127.0.0.1에만 열린다. 다른 PC에서 보려면 SSH 터널을 쓴다 (README 참고).
#
#   bash monitoring/setup.sh            설치 + 서비스 등록·시작
#   bash monitoring/setup.sh --uninstall 서비스 중지·삭제 (데이터 폴더는 남김)
set -euo pipefail

PROM_VER="${PROM_VER:-3.15.1}"
GRAFANA_VER="${GRAFANA_VER:-13.3.0}"
GRAFANA_URL="${GRAFANA_URL:-https://dl.grafana.com/grafana/release/13.3.0/grafana_13.3.0_40412481033_linux_amd64.tar.gz}"

REPO="$(cd "$(dirname "$0")/.." && pwd)"
BASE="$HOME/aiwork/monitoring"
UNITS="$HOME/.config/systemd/user"
SERVICES=(kvb-exporter kvb-prometheus kvb-grafana)

if [[ "${1:-}" == "--uninstall" ]]; then
  systemctl --user disable --now "${SERVICES[@]}" 2>/dev/null || true
  for s in "${SERVICES[@]}"; do rm -f "$UNITS/$s.service"; done
  systemctl --user daemon-reload
  echo "서비스 삭제 완료. 데이터는 $BASE 에 남아 있음."
  exit 0
fi

[[ "$REPO" == "$HOME/aiwork/P-project" ]] || {
  echo "주의: 서비스 파일은 ~/aiwork/P-project 경로를 가정함 (현재 $REPO)"; }
for p in 9090 9101 3000; do
  if ss -ltn "sport = :$p" | grep -q LISTEN; then
    echo "포트 $p 를 이미 누가 쓰고 있음 (ss -ltnp 로 확인). 중단."; exit 1
  fi
done

mkdir -p "$BASE" "$BASE/prometheus-data" "$BASE/grafana-data" "$UNITS"
cd "$BASE"

# ---- Prometheus (체크섬 검증)
if [[ ! -x "$BASE/prometheus/prometheus" ]]; then
  f="prometheus-${PROM_VER}.linux-amd64.tar.gz"
  curl -fL -o "$f" "https://github.com/prometheus/prometheus/releases/download/v${PROM_VER}/$f"
  curl -fL -o sha256sums.txt "https://github.com/prometheus/prometheus/releases/download/v${PROM_VER}/sha256sums.txt"
  grep " $f\$" sha256sums.txt | sha256sum -c -
  rm -rf prometheus && mkdir prometheus
  tar -xzf "$f" -C prometheus --strip-components=1
  rm -f "$f" sha256sums.txt
fi
"$BASE/prometheus/promtool" check config "$REPO/monitoring/prometheus.yml"

# ---- Grafana
if [[ ! -x "$BASE/grafana/bin/grafana" ]]; then
  f="grafana-${GRAFANA_VER}.tar.gz"
  curl -fL -o "$f" "$GRAFANA_URL"
  rm -rf grafana && mkdir grafana
  tar -xzf "$f" -C grafana --strip-components=1
  rm -f "$f"
fi

# ---- 사용자 서비스 등록
for s in "${SERVICES[@]}"; do cp "$REPO/monitoring/systemd/$s.service" "$UNITS/"; done
systemctl --user daemon-reload
systemctl --user enable --now "${SERVICES[@]}"
sleep 5
systemctl --user --no-pager --lines=0 status "${SERVICES[@]}" | grep -E "●|Active:"

echo
echo "점검:"
curl -fs 127.0.0.1:9101/metrics | grep -m1 '^kvb_up' && echo "  exporter OK"
curl -fs 127.0.0.1:9090/-/ready && echo "  prometheus OK"
curl -fs 127.0.0.1:3000/api/health | grep -q '"database": *"ok"' && echo "  grafana OK"
echo
echo "Grafana 처음 로그인: admin / admin (바로 비밀번호 변경)"
echo "Mac에서 보기: ssh -N -L 3000:127.0.0.1:3000 ondevice-ai@<공용PC주소> 후 브라우저 http://localhost:3000"
