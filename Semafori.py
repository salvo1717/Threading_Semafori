import threading
import time

SALDO_INIZIALE = 1000 # Saldo del conto condiviso
IMPORTO_PRELIEVO = 100 # Importo prelevato da ogni utente
NUM_UTENTI = 10 # Numero totale di prelievi/operazioni

# Variabile condivisa e GLOBALE
conto_corrente = SALDO_INIZIALE

lock_saldo = threading.Lock()


def prelievo_critico(id, modo):
    global conto_corrente

    # 1. LEGGI il saldo attuale
    saldo_locale = conto_corrente
    
    # Simula un'attesa
    time.sleep(0.001) 
    
    # 2. CALCOLA il nuovo saldo
    nuovo_saldo = saldo_locale - IMPORTO_PRELIEVO
    
    # 3. SCRIVI il nuovo saldo
    conto_corrente = nuovo_saldo
    
    print(f"[{modo}] Utente {id}: Saldo prima: {saldo_locale}, Saldo dopo: {conto_corrente}")

#senza sincornizzazione
def test_race_condition():
    global conto_corrente
    conto_corrente = SALDO_INIZIALE # Reset del saldo
    
    print(f"\n{'='*10} SCENARIO 1: SENZA LOCK (Condizione di Gara) {'='*10}")
    
    threads = []
    for i in range(NUM_UTENTI):
        t = threading.Thread(target=prelievo_critico, args=(i, "RACE"))
        threads.append(t)
        t.start()
        
    for t in threads:
        t.join()

    print(f"\nRisultato Atteso: {SALDO_INIZIALE - (NUM_UTENTI * IMPORTO_PRELIEVO)}")
    print(f"SALDO FINALE **ERRATO** (RACE): {conto_corrente}")
    return conto_corrente

#sincronizzato
def worker_con_lock(id):
    # Il "with" garantisce che solo un thread alla volta possa eseguire il blocco
    with lock_saldo:
        prelievo_critico(id, "SYNC")

def test_con_lock():
    global conto_corrente
    conto_corrente = SALDO_INIZIALE # Reset del saldo
    
    print(f"\n{'='*10} SCENARIO 2: CON LOCK (Sincronizzato) {'='*10}")
    
    threads = []
    for i in range(NUM_UTENTI):
        t = threading.Thread(target=worker_con_lock, args=(i,))
        threads.append(t)
        t.start()
        
    for t in threads:
        t.join()

    print(f"\nRisultato Atteso: {SALDO_INIZIALE - (NUM_UTENTI * IMPORTO_PRELIEVO)}")
    print(f"SALDO FINALE **CORRETTO** (LOCK): {conto_corrente}")
    return conto_corrente


saldo_gara = test_race_condition()
print("\n" + "="*50)
saldo_lock = test_con_lock()

risultato_atteso = SALDO_INIZIALE - (NUM_UTENTI * IMPORTO_PRELIEVO)
print(f"\nRISULTATO ATTESO: {risultato_atteso}")
print(f"Saldo senza Lock (FALLITO): {saldo_gara}")
print(f"Saldo con Lock (SUCCESSO): {saldo_lock}")