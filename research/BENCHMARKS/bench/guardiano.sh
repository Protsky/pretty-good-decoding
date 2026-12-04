#!/bin/sh
# Guardiano anti-blocco: somma le righe dei file di risultato dati come argomenti; se per LIMITE secondi (default 1200)
# nessun file cresce, stampa BLOCCO ed esce (chi lo ha lanciato viene avvisato). Esce con FATTO se non resta nessun processo
# python di esperimento (lancia.py) in esecuzione.
LIMITE=${LIMITE:-1200}; prev=-1; t0=$(date +%s)
while true; do
  n=0; for f in "$@"; do [ -f "$f" ] && n=$((n+$(wc -l < "$f"))); done
  now=$(date +%s)
  if [ "$n" != "$prev" ]; then prev=$n; t0=$now; fi
  if [ $((now-t0)) -ge $LIMITE ]; then echo "BLOCCO: nessun progresso da $LIMITE s (righe $n) alle $(date +%H:%M)"; exit 0; fi
  if ! tasklist //V //FO CSV 2>/dev/null | grep -q python; then echo "FATTO: righe $n"; exit 0; fi
  sleep 60
done
